import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage, clearChatHistory, fetchInteractions } from '../store/interactionSlice';
import './ChatPanel.css';

const ChatPanel = () => {
  const dispatch = useDispatch();
  const { chatHistory, chatLoading, lastActionTaken } = useSelector((state) => state.interactions);
  const [input, setInput] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, chatLoading]);

  useEffect(() => {
    if (lastActionTaken === 'log_interaction') {
      dispatch(fetchInteractions());
    }
  }, [lastActionTaken, dispatch]);

  const handleSend = async () => {
    if (!input.trim() || chatLoading) return;
    const message = input.trim();
    setInput('');
    await dispatch(sendChatMessage({
      message,
      conversation_history: chatHistory,
    }));
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const suggestions = [
    "Met Dr. Smith today, discussed Product X efficacy",
    "Show history for Dr. Patel",
    "Suggest follow-up for my last meeting",
    "Analyze sentiment of my last interaction",
  ];

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <span className="chat-icon">🤖</span>
        <div>
          <div className="chat-title">AI Assistant</div>
          <div className="chat-subtitle">Log interaction via chat</div>
        </div>
        <button className="clear-btn" onClick={() => dispatch(clearChatHistory())}>Clear</button>
      </div>

      <div className="chat-messages">
        {chatHistory.length === 0 && (
          <div className="chat-welcome">
            <p>👋 Hi! I can help you log interactions. Try:</p>
            <div className="suggestions">
              {suggestions.map((s, i) => (
                <button key={i} className="suggestion-chip" onClick={() => setInput(s)}>{s}</button>
              ))}
            </div>
          </div>
        )}

        {chatHistory.map((msg, i) => (
          <div key={i} className={`message ${msg.role === 'user' ? 'user-message' : 'ai-message'}`}>
            <div className="message-bubble">
              <span className="message-role">{msg.role === 'user' ? '👤 You' : '🤖 AI'}</span>
              <p>{msg.content}</p>
            </div>
          </div>
        ))}

        {chatLoading && (
          <div className="message ai-message">
            <div className="message-bubble">
              <span className="message-role">🤖 AI</span>
              <div className="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        )}

        {lastActionTaken && (
          <div className="action-badge">✅ Action: {lastActionTaken.replace(/_/g, ' ')}</div>
        )}

        <div ref={bottomRef} />
      </div>

      <div className="chat-input-area">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe interaction... (e.g. Met Dr. Smith, discussed Product X)"
          className="chat-input"
          rows={2}
          disabled={chatLoading}
        />
        <button className="send-btn" onClick={handleSend} disabled={chatLoading || !input.trim()}>
          {chatLoading ? '⏳' : '📤 Log'}
        </button>
      </div>
    </div>
  );
};

export default ChatPanel;
