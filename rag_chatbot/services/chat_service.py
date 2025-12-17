from typing import List, Dict
import openai
from config.settings import settings
from services.similarity_search import similarity_search
from models.chat_models import ChatRequest, ChatResponse, ChatMessage
from sqlalchemy.orm import Session
from models.db_models import ChatSession, ChatMessage as DBChatMessage
import logging

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self):
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY

    def generate_response(
        self,
        db: Session,
        chat_request: ChatRequest
    ) -> ChatResponse:
        """
        Generate a response using RAG (Retrieval-Augmented Generation)
        """
        try:
            # Perform similarity search to get relevant context
            search_result = similarity_search.search_and_rank(
                db=db,
                query=chat_request.message,
                top_k=5,
                min_score=0.3,
                max_context_tokens=2000
            )

            # Build the prompt with context
            context = search_result['context']
            query = chat_request.message

            # Build conversation history
            history_context = ""
            if chat_request.history:
                # Include recent messages from history
                recent_history = chat_request.history[-chat_request.context_window:]
                for msg in recent_history:
                    role = "User" if msg.role.lower() == "user" else "Assistant"
                    history_context += f"{role}: {msg.content}\n"

            # Create the full prompt for the LLM
            full_prompt = f"""
You are an expert assistant for the Physical AI & Humanoid Robotics book.
Your purpose is to answer questions about humanoid robotics, AI integration,
kinematics, dynamics, control systems, sensors, actuators, and related topics.

Use the following context to answer the question:
{context}

Previous conversation:
{history_context if history_context else 'No previous conversation.'}

User question: {query}

Please provide a helpful, accurate response based on the context provided.
If the context doesn't contain enough information to answer the question,
acknowledge this limitation and provide the best possible response based on general knowledge.
"""

            # Generate response using OpenAI API or a local model
            if settings.OPENAI_API_KEY:
                response = openai.ChatCompletion.create(
                    model=settings.LLM_MODEL,
                    messages=[{"role": "user", "content": full_prompt}],
                    max_tokens=chat_request.max_tokens,
                    temperature=chat_request.temperature
                )
                answer = response.choices[0].message.content
                tokens_used = response.usage.total_tokens
            else:
                # Fallback: Use a simple approach if no OpenAI API key is provided
                # In a real implementation, you might use a local model like transformers
                answer = f"Based on the context provided, here's information about: {query}\n\n{context[:500]}..."
                tokens_used = len(answer.split())

            # Create response object
            chat_response = ChatResponse(
                response=answer,
                sources=search_result['sources'],
                tokens_used=tokens_used
            )

            # Store the conversation in the database
            self._store_conversation(db, chat_request, chat_response)

            logger.info(f"Generated response for query: {query[:50]}...")

            return chat_response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def _store_conversation(
        self,
        db: Session,
        chat_request: ChatRequest,
        chat_response: ChatResponse
    ):
        """
        Store the conversation in the database
        """
        try:
            # Create or get chat session (for now, we'll create a new session for each request)
            # In a real app, you'd have session IDs passed from the client
            session = ChatSession()
            db.add(session)
            db.flush()  # Get the session ID

            # Store user message
            user_message = DBChatMessage(
                session_id=session.id,
                role="user",
                content=chat_request.message,
                sources=None  # Sources are for assistant responses
            )
            db.add(user_message)

            # Store assistant response
            assistant_message = DBChatMessage(
                session_id=session.id,
                role="assistant",
                content=chat_response.response,
                sources=chat_response.sources
            )
            db.add(assistant_message)

            db.commit()
            logger.debug(f"Stored conversation in session {session.id}")

        except Exception as e:
            logger.error(f"Error storing conversation: {e}")
            db.rollback()
            # Don't raise here as it shouldn't affect the main response

    def get_conversation_history(self, db: Session, session_id: str) -> List[Dict]:
        """
        Retrieve conversation history for a session
        """
        try:
            messages = db.query(DBChatMessage)\
                .filter(DBChatMessage.session_id == session_id)\
                .order_by(DBChatMessage.created_at)\
                .all()

            return [
                {
                    'role': msg.role,
                    'content': msg.content,
                    'timestamp': msg.created_at,
                    'sources': msg.sources
                }
                for msg in messages
            ]
        except Exception as e:
            logger.error(f"Error retrieving conversation history: {e}")
            raise


# Global instance
chat_service = ChatService()