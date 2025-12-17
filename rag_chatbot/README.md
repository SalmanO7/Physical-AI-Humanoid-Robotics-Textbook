# Physical AI & Humanoid Robotics RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot for the Physical AI & Humanoid Robotics book, built with FastAPI, Neon Postgres, and Qdrant Cloud.

## Architecture

The RAG chatbot consists of:
- **FastAPI Backend**: Handles API requests and orchestrates the RAG process
- **Neon Postgres**: Stores document metadata and chat history
- **Qdrant Vector Database**: Stores document embeddings for similarity search
- **Embedding Model**: Converts text to vector representations using Sentence Transformers
- **LLM Integration**: Generates responses based on retrieved context (OpenAI GPT or local model)

## Prerequisites

- Python 3.8+
- PostgreSQL-compatible database (Neon recommended)
- Qdrant Cloud account or local Qdrant instance
- (Optional) OpenAI API key for better responses

## Setup

### 1. Install Dependencies

```bash
cd rag_chatbot
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the example environment file and update with your credentials:

```bash
cp .env.example .env
```

Update `.env` with your:
- Neon Postgres connection string
- Qdrant Cloud URL and API key
- OpenAI API key (optional)

### 3. Initialize the System

Run the setup script to create database tables, initialize vector store, and index book content:

```bash
python setup.py
```

### 4. Start the Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000` with documentation at `http://localhost:8000/docs`.

## API Endpoints

### Chat Endpoints
- `POST /api/v1/chat/query` - Main chat endpoint for queries
- `GET /api/v1/chat/stats` - Get system statistics

### Document Endpoints
- `GET /api/v1/documents/` - List indexed documents
- `GET /api/v1/documents/{id}` - Get specific document details
- `POST /api/v1/documents/index` - Index a new document
- `DELETE /api/v1/documents/{id}` - Delete a document

## Frontend Integration

The chatbot widget is integrated into the Docusaurus site via the Root component. It appears as a floating button on all pages that can be expanded to chat with the RAG system.

## Testing

Run the test suite to verify functionality:

```bash
python test_chatbot.py
```

## Environment Variables

- `NEON_DB_URL`: Neon Postgres connection string
- `QDRANT_URL`: Qdrant Cloud URL
- `QDRANT_API_KEY`: Qdrant API key
- `QDRANT_COLLECTION_NAME`: Name of the collection to store embeddings
- `OPENAI_API_KEY`: OpenAI API key (optional)
- `LLM_MODEL`: LLM model to use (default: gpt-3.5-turbo)
- `EMBEDDING_MODEL`: Embedding model to use (default: all-MiniLM-L6-v2)
- `PORT`: Port to run the server on (default: 8000)

## Development

The system automatically indexes content from the Docusaurus `docs/` directory during setup. New content added to the book will be available to the chatbot after re-indexing.

## Troubleshooting

1. **Database Connection Issues**: Verify your Neon Postgres connection string and credentials
2. **Qdrant Connection Issues**: Check your Qdrant URL and API key
3. **No Results from Chat**: Ensure documents have been properly indexed by checking the `/api/v1/chat/stats` endpoint
4. **Embedding Issues**: Verify that the embedding model is properly loaded (this happens on first use)

## Security

- The API includes CORS middleware allowing all origins (should be restricted in production)
- Use environment variables for all sensitive credentials
- Consider implementing authentication for production deployments