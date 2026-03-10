import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions, createInteraction } from '../store/interactionSlice';
import ChatPanel from './ChatPanel';
import InteractionList from './InteractionList';
import './LogInteractionScreen.css';

const LogInteractionScreen = () => {
  const dispatch = useDispatch();
  const { list, loading, lastActionTaken } = useSelector((state) => state.interactions);
  const [autoFilled, setAutoFilled] = useState(false);

  const [form, setForm] = useState({
    hcp_name: '',
    interaction_type: 'Meeting',
    interaction_date: new Date().toISOString().split('T')[0],
    interaction_time: new Date().toTimeString().slice(0, 5),
    attendees: '',
    topics_discussed: '',
    materials_shared: [],
    samples_distributed: [],
    sentiment: 'neutral',
    outcomes: '',
    follow_up_actions: '',
  });

  const [materialInput, setMaterialInput] = useState('');
  const [sampleInput, setSampleInput] = useState('');
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  useEffect(() => {
    if (lastActionTaken === 'log_interaction') {
      dispatch(fetchInteractions()).then((action) => {
        if (action.payload && action.payload.length > 0) {
          const latest = action.payload[0];
          setForm({
            hcp_name: latest.hcp_name || '',
            interaction_type: latest.interaction_type || 'Meeting',
            interaction_date: latest.interaction_date
              ? new Date(latest.interaction_date).toISOString().split('T')[0]
              : new Date().toISOString().split('T')[0],
            interaction_time: latest.interaction_time || new Date().toTimeString().slice(0, 5),
            attendees: latest.attendees || '',
            topics_discussed: latest.topics_discussed || '',
            materials_shared: latest.materials_shared || [],
            samples_distributed: latest.samples_distributed || [],
            sentiment: latest.sentiment || 'neutral',
            outcomes: latest.outcomes || '',
            follow_up_actions: latest.follow_up_actions || '',
          });
          setAutoFilled(true);
          setTimeout(() => setAutoFilled(false), 3000);
        }
      });
    }
  }, [lastActionTaken, dispatch]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const addMaterial = () => {
    if (materialInput.trim()) {
      setForm({ ...form, materials_shared: [...form.materials_shared, materialInput.trim()] });
      setMaterialInput('');
    }
  };

  const addSample = () => {
    if (sampleInput.trim()) {
      setForm({ ...form, samples_distributed: [...form.samples_distributed, sampleInput.trim()] });
      setSampleInput('');
    }
  };

  const handleSubmit = async () => {
    if (!form.hcp_name) {
      alert('Please fill in HCP Name');
      return;
    }
    try {
      await dispatch(createInteraction({
        ...form,
        interaction_date: new Date(form.interaction_date).toISOString(),
      }));
      setSubmitted(true);
      setTimeout(() => {
        setSubmitted(false);
        dispatch(fetchInteractions());
      }, 2000);
    } catch (err) {
      alert('Error: ' + err.message);
    }
  };

  return (
    <div className="screen-wrapper">
      <div className="header">
        <div className="header-left">
          <span className="header-logo">💊</span>
          <span className="header-title">HCP CRM</span>
        </div>
        <div className="header-right">
          <span className="header-user">Field Representative</span>
        </div>
      </div>

      {autoFilled && (
        <div className="autofill-banner">
          ✨ Form auto-filled from AI chat! Review and submit.
        </div>
      )}

      <div className="main-content">
        <div className="form-panel">
          <div className="form-header">
            <h2>Log HCP Interaction</h2>
          </div>
          <div className="form-section">
            <h3>Interaction Details</h3>
            <div className="form-row">
              <div className="form-group">
                <label>HCP Name</label>
                <input name="hcp_name" value={form.hcp_name} onChange={handleChange} placeholder="Search or select HCP..." className="form-input" />
              </div>
              <div className="form-group">
                <label>Interaction Type</label>
                <select name="interaction_type" value={form.interaction_type} onChange={handleChange} className="form-input">
                  <option>Meeting</option>
                  <option>Call</option>
                  <option>Email</option>
                  <option>Conference</option>
                  <option>Virtual</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Date</label>
                <input type="date" name="interaction_date" value={form.interaction_date} onChange={handleChange} className="form-input" />
              </div>
              <div className="form-group">
                <label>Time</label>
                <input type="time" name="interaction_time" value={form.interaction_time} onChange={handleChange} className="form-input" />
              </div>
            </div>
            <div className="form-group">
              <label>Attendees</label>
              <input name="attendees" value={form.attendees} onChange={handleChange} placeholder="Enter names or search..." className="form-input" />
            </div>
            <div className="form-group">
              <label>Topics Discussed</label>
              <textarea name="topics_discussed" value={form.topics_discussed} onChange={handleChange} placeholder="Enter key discussion points..." className="form-textarea" rows={3} />
            </div>
            <div className="form-group">
              <label>Materials Shared</label>
              <div className="tag-input-row">
                <input value={materialInput} onChange={e => setMaterialInput(e.target.value)} placeholder="Add material..." className="form-input" onKeyDown={e => e.key === 'Enter' && addMaterial()} />
                <button className="btn-add" onClick={addMaterial}>+ Add</button>
              </div>
              <div className="tags">
                {form.materials_shared.map((m, i) => <span key={i} className="tag">{m}</span>)}
              </div>
            </div>
            <div className="form-group">
              <label>Samples Distributed</label>
              <div className="tag-input-row">
                <input value={sampleInput} onChange={e => setSampleInput(e.target.value)} placeholder="Add sample..." className="form-input" onKeyDown={e => e.key === 'Enter' && addSample()} />
                <button className="btn-add" onClick={addSample}>+ Add</button>
              </div>
              <div className="tags">
                {form.samples_distributed.map((s, i) => <span key={i} className="tag tag-sample">{s}</span>)}
              </div>
            </div>
            <div className="form-group">
              <label>Observed HCP Sentiment</label>
              <div className="sentiment-row">
                {['positive', 'neutral', 'negative'].map(s => (
                  <label key={s} className={`sentiment-option ${form.sentiment === s ? 'active-' + s : ''}`}>
                    <input type="radio" name="sentiment" value={s} checked={form.sentiment === s} onChange={handleChange} />
                    {s === 'positive' ? '😊' : s === 'neutral' ? '😐' : '😞'} {s.charAt(0).toUpperCase() + s.slice(1)}
                  </label>
                ))}
              </div>
            </div>
            <div className="form-group">
              <label>Outcomes</label>
              <textarea name="outcomes" value={form.outcomes} onChange={handleChange} placeholder="Key outcomes or agreements..." className="form-textarea" rows={2} />
            </div>
            <div className="form-group">
              <label>Follow-up Actions</label>
              <textarea name="follow_up_actions" value={form.follow_up_actions} onChange={handleChange} placeholder="Enter next steps or tasks..." className="form-textarea" rows={2} />
            </div>
            <button className={`btn-submit ${submitted ? 'btn-success' : ''}`} onClick={handleSubmit}>
              {submitted ? '✅ Logged Successfully!' : '📋 Log Interaction'}
            </button>
          </div>
        </div>
        <ChatPanel />
      </div>
      <InteractionList interactions={list} loading={loading} />
    </div>
  );
};

export default LogInteractionScreen;