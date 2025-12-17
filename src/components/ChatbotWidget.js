import React, { useState, useEffect, useRef } from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

const ChatbotWidget = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const { siteConfig } = useDocusaurusContext();
  const API_BASE_URL = process.env.REACT_APP_CHATBOT_API_URL || 'http://localhost:8000/api/v1/chat';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage = {
      role: 'user',
      content: inputValue,
      timestamp: new Date().toISOString()
    };

    // Add user message to chat
    const newMessages = [...messages, userMessage];
    setMessages(newMessages);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue,
          history: newMessages.slice(-3), // Send last 3 messages as context
          max_tokens: 500,
          temperature: 0.7
        }),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const data = await response.json();

      const botMessage = {
        role: 'assistant',
        content: data.response,
        sources: data.sources || [],
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Failed to get response. Please try again.');

      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        error: true,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
    if (!isOpen && inputRef.current) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const startNewChat = () => {
    setMessages([]);
    setError(null);
  };

  return (
    <div className="chatbot-widget">
      {isOpen ? (
        <div className="chatbot-container">
          <div className="chatbot-header">
            <div className="chatbot-title">
              <span>🤖 Robotics Assistant</span>
              <button onClick={startNewChat} className="new-chat-btn" title="Start new chat">
                ✨
              </button>
            </div>
            <button onClick={toggleChat} className="close-btn">
              ×
            </button>
          </div>

          <div className="chatbot-messages">
            {messages.length === 0 ? (
              <div className="chatbot-welcome">
                <h4>Hello! I'm your Physical AI & Humanoid Robotics assistant.</h4>
                <p>Ask me anything about:</p>
                <ul>
                  <li>Kinematics and dynamics</li>
                  <li>Control systems</li>
                  <li>Sensors and actuators</li>
                  <li>Locomotion and balance</li>
                  <li>AI perception and planning</li>
                </ul>
                <p>Try asking: "Explain inverse kinematics" or "How do humanoid robots maintain balance?"</p>
              </div>
            ) : (
              messages.map((message, index) => (
                <div
                  key={index}
                  className={`chatbot-message ${message.role} ${message.error ? 'error' : ''}`}
                >
                  <div className="message-content">
                    {message.role === 'assistant' && message.sources && message.sources.length > 0 && (
                      <div className="sources">
                        <small>Sources: {message.sources.slice(0, 2).join(', ')}</small>
                      </div>
                    )}
                    <div dangerouslySetInnerHTML={{ __html: message.content.replace(/\n/g, '<br />') }} />
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className="chatbot-message assistant">
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="chatbot-input-area">
            {error && <div className="error-message">{error}</div>}
            <div className="input-container">
              <textarea
                ref={inputRef}
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask about humanoid robotics..."
                disabled={isLoading}
                rows={1}
                className="chatbot-input"
              />
              <button
                onClick={sendMessage}
                disabled={!inputValue.trim() || isLoading}
                className="send-button"
              >
                {isLoading ? '...' : '➤'}
              </button>
            </div>
          </div>
        </div>
      ) : (
        <button className="chatbot-toggle-button" onClick={toggleChat}>
          🤖
        </button>
      )}

      <style jsx>{`
        .chatbot-widget {
          position: fixed;
          bottom: 20px;
          right: 20px;
          z-index: 1000;
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        .chatbot-toggle-button {
          width: 60px;
          height: 60px;
          border-radius: 50%;
          border: none;
          background: #25c2a0;
          color: white;
          font-size: 24px;
          cursor: pointer;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          transition: all 0.2s ease;
        }

        .chatbot-toggle-button:hover {
          transform: scale(1.05);
          box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }

        .chatbot-container {
          width: 400px;
          height: 600px;
          max-width: 90vw;
          max-height: 80vh;
          display: flex;
          flex-direction: column;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
          background: white;
          border: 1px solid #e1e5e9;
        }

        .chatbot-header {
          background: #25c2a0;
          color: white;
          padding: 16px;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .chatbot-title {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 8px;
          flex: 1;
        }

        .new-chat-btn {
          background: rgba(255, 255, 255, 0.2);
          border: none;
          color: white;
          border-radius: 4px;
          padding: 2px 6px;
          cursor: pointer;
          font-size: 12px;
        }

        .new-chat-btn:hover {
          background: rgba(255, 255, 255, 0.3);
        }

        .close-btn {
          background: none;
          border: none;
          color: white;
          font-size: 24px;
          cursor: pointer;
          padding: 0;
          width: 30px;
          height: 30px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .close-btn:hover {
          background: rgba(255, 255, 255, 0.2);
          border-radius: 4px;
        }

        .chatbot-messages {
          flex: 1;
          overflow-y: auto;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 12px;
          background: #fafafa;
        }

        .chatbot-welcome {
          text-align: center;
          color: #666;
          padding: 20px 0;
        }

        .chatbot-welcome ul {
          text-align: left;
          display: inline-block;
          margin: 10px 0;
        }

        .chatbot-message {
          max-width: 85%;
          padding: 12px 16px;
          border-radius: 18px;
          font-size: 14px;
          line-height: 1.5;
        }

        .chatbot-message.user {
          align-self: flex-end;
          background: #25c2a0;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .chatbot-message.assistant {
          align-self: flex-start;
          background: white;
          color: #333;
          border: 1px solid #e1e5e9;
          border-bottom-left-radius: 4px;
        }

        .chatbot-message.error {
          background: #ffebee;
          color: #c62828;
          border-color: #ffcdd2;
        }

        .sources {
          margin-bottom: 8px;
          font-size: 11px;
          color: #666;
        }

        .typing-indicator {
          display: flex;
          align-items: center;
          gap: 4px;
        }

        .typing-indicator span {
          width: 8px;
          height: 8px;
          background: #999;
          border-radius: 50%;
          display: inline-block;
          animation: typing 1.4s infinite ease-in-out;
        }

        .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
        .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

        @keyframes typing {
          0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
          40% { transform: scale(1); opacity: 1; }
        }

        .chatbot-input-area {
          padding: 16px;
          background: white;
          border-top: 1px solid #e1e5e9;
        }

        .input-container {
          display: flex;
          gap: 8px;
        }

        .chatbot-input {
          flex: 1;
          padding: 12px 16px;
          border: 1px solid #ddd;
          border-radius: 20px;
          resize: none;
          max-height: 100px;
          font-family: inherit;
          font-size: 14px;
          outline: none;
        }

        .chatbot-input:focus {
          border-color: #25c2a0;
          box-shadow: 0 0 0 2px rgba(37, 194, 160, 0.2);
        }

        .send-button {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          border: none;
          background: #25c2a0;
          color: white;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          align-self: flex-end;
        }

        .send-button:disabled {
          background: #ccc;
          cursor: not-allowed;
        }

        .error-message {
          color: #c62828;
          font-size: 12px;
          margin-bottom: 8px;
          padding: 4px 8px;
          background: #ffebee;
          border-radius: 4px;
        }

        @media (max-width: 480px) {
          .chatbot-container {
            width: 100vw;
            height: 100vh;
            max-width: 100vw;
            max-height: 100vh;
            border-radius: 0;
          }
        }
      `}</style>
    </div>
  );
};

export default ChatbotWidget;