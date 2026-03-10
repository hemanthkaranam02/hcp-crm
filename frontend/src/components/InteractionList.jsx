import React from 'react';
import { useDispatch } from 'react-redux';
import { deleteInteraction } from '../store/interactionSlice';
import './InteractionList.css';

const InteractionList = ({ interactions, loading }) => {
  const dispatch = useDispatch();

  const sentimentEmoji = (s) => s === 'positive' ? '😊' : s === 'negative' ? '😞' : '😐';
  const typeColor = (t) => ({
    Meeting: '#4f46e5', Call: '#0891b2', Email: '#059669',
    Conference: '#d97706', Virtual: '#7c3aed'
  })[t] || '#6b7280';

  return (
    <div className="list-panel">
      <div className="list-header">
        <h3>📋 Recent Interactions</h3>
        <span className="list-count">{interactions.length} records</span>
      </div>

      {loading && <div className="list-loading">Loading...</div>}

      {!loading && interactions.length === 0 && (
        <div className="list-empty">No interactions logged yet. Use the form or chat to add one!</div>
      )}

      <div className="list-grid">
        {interactions.map((item) => (
          <div key={item.id} className="interaction-card">
            <div className="card-header">
              <div>
                <div className="card-hcp">{item.hcp_name}</div>
                <span className="card-type" style={{ background: typeColor(item.interaction_type) }}>
                  {item.interaction_type}
                </span>
              </div>
              <div className="card-right">
                <span className="card-sentiment">{sentimentEmoji(item.sentiment)}</span>
                <button className="delete-btn" onClick={() => dispatch(deleteInteraction(item.id))}>🗑️</button>
              </div>
            </div>
            <div className="card-date">📅 {new Date(item.interaction_date).toLocaleDateString()}</div>
            {item.topics_discussed && <div className="card-topics">💬 {item.topics_discussed.slice(0, 100)}...</div>}
            {item.outcomes && <div className="card-outcomes">🎯 {item.outcomes.slice(0, 80)}...</div>}
            {item.follow_up_actions && <div className="card-followup">➡️ {item.follow_up_actions.slice(0, 80)}</div>}
          </div>
        ))}
      </div>
    </div>
  );
};

export default InteractionList;
