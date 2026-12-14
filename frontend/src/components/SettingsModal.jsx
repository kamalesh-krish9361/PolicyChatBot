import React, { useState, useEffect } from 'react';
import { X, Settings, BarChart3, Key, Sliders, Save, CheckCircle } from 'lucide-react';

export default function SettingsModal({ onClose }) {
  const [activeTab, setActiveTab] = useState('config'); // 'config' | 'stats'
  const [config, setConfig] = useState({
    model_name: 'gemini-1.5-flash',
    temperature: 0.1,
    top_k: 5,
    similarity_threshold: 0.04,
    chunk_size: 400,
    refusal_message: '',
    gemini_api_key: '',
    has_gemini_api_key: false
  });
  const [stats, setStats] = useState(null);
  const [savedSuccess, setSavedSuccess] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchConfig();
    fetchStats();
  }, []);

  const fetchConfig = async () => {
    try {
      const res = await fetch('/api/config');
      if (res.ok) {
        const data = await res.json();
        setConfig(prev => ({ ...prev, ...data }));
      }
    } catch (err) {
      console.error("Failed to load config:", err);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/stats');
      if (res.ok) {
        const data = await res.json();
        setStats(data);
      }
    } catch (err) {
      console.error("Failed to load stats:", err);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        model_name: config.model_name,
        temperature: parseFloat(config.temperature),
        top_k: parseInt(config.top_k, 10),
        similarity_threshold: parseFloat(config.similarity_threshold),
        chunk_size: parseInt(config.chunk_size, 10),
        refusal_message: config.refusal_message,
      };
      if (config.gemini_api_key && config.gemini_api_key.trim()) {
        payload.gemini_api_key = config.gemini_api_key.trim();
      }
      const res = await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        setSavedSuccess(true);
        setTimeout(() => setSavedSuccess(false), 2500);
        fetchConfig();
      }
    } catch (err) {
      console.error("Save error:", err);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card modal-large" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-wrap">
            <Settings size={20} className="icon-blue" />
            <h3>DocuAsk Admin & Configuration</h3>
          </div>
          <button className="btn-icon" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        <div className="tabs-header">
          <button
            className={`tab-btn ${activeTab === 'config' ? 'active' : ''}`}
            onClick={() => setActiveTab('config')}
          >
            <Sliders size={16} /> Model & RAG Settings
          </button>
          <button
            className={`tab-btn ${activeTab === 'stats' ? 'active' : ''}`}
            onClick={() => setActiveTab('stats')}
          >
            <BarChart3 size={16} /> Usage Analytics
          </button>
        </div>

        <div className="modal-body">
          {activeTab === 'config' ? (
            <form onSubmit={handleSave} className="settings-form">
              <div className="form-group">
                <label className="form-label">
                  Google Gemini API Key
                  <span className="badge-status">
                    {config.has_gemini_api_key ? '✓ Key Active' : 'Offline / Local Grounded Mode'}
                  </span>
                </label>
                <input
                  type="password"
                  className="input-field"
                  placeholder={config.has_gemini_api_key ? "API key is securely stored (enter new to update)" : "AIzaSy..."}
                  value={config.gemini_api_key}
                  onChange={e => setConfig({ ...config, gemini_api_key: e.target.value })}
                />
                <span className="form-help">
                  When configured, DocuAsk calls the Google Gemini API with the strict grounding prompt. Without a key, DocuAsk uses its built-in deterministic grounding RAG engine.
                </span>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label className="form-label">Gemini Model Identifier</label>
                  <select
                    className="input-field"
                    value={config.model_name}
                    onChange={e => setConfig({ ...config, model_name: e.target.value })}
                  >
                    <option value="gemini-1.5-flash">gemini-1.5-flash (Fast & Cost-Efficient)</option>
                    <option value="gemini-2.0-flash">gemini-2.0-flash (Next-Gen)</option>
                    <option value="gemini-1.5-pro">gemini-1.5-pro (High Reasoning)</option>
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Temperature: {config.temperature}</label>
                  <input
                    type="range"
                    min="0.0"
                    max="0.5"
                    step="0.05"
                    className="range-input"
                    value={config.temperature}
                    onChange={e => setConfig({ ...config, temperature: e.target.value })}
                  />
                  <span className="form-help">Low (0.0 - 0.3) prevents hallucinations (SRS 5.1).</span>
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label className="form-label">Top-K Retrieved Passages</label>
                  <input
                    type="number"
                    min="1"
                    max="10"
                    className="input-field"
                    value={config.top_k}
                    onChange={e => setConfig({ ...config, top_k: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Min Similarity Threshold</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0.01"
                    max="0.50"
                    className="input-field"
                    value={config.similarity_threshold}
                    onChange={e => setConfig({ ...config, similarity_threshold: e.target.value })}
                  />
                  <span className="form-help">Passages below this score trigger a refusal (FR-21).</span>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Standard Refusal Message (FR-30)</label>
                <textarea
                  className="input-field"
                  rows="3"
                  value={config.refusal_message}
                  onChange={e => setConfig({ ...config, refusal_message: e.target.value })}
                />
              </div>

              <div className="modal-footer">
                {savedSuccess && (
                  <span className="save-success-msg">
                    <CheckCircle size={16} /> Settings saved successfully!
                  </span>
                )}
                <button type="submit" className="btn btn-primary">
                  <Save size={16} /> Save Configuration
                </button>
              </div>
            </form>
          ) : (
            <div className="stats-view">
              {stats ? (
                <div className="stats-grid">
                  <div className="stat-card">
                    <div className="stat-num">{stats.total_queries}</div>
                    <div className="stat-label">Total Answered Queries</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-num">{stats.total_refusals}</div>
                    <div className="stat-label">Total Refusals</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-num">{stats.total_errors}</div>
                    <div className="stat-label">Processing Errors</div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-num">
                      👍 {stats.feedback?.thumbs_up || 0} / 👎 {stats.feedback?.thumbs_down || 0}
                    </div>
                    <div className="stat-label">User Feedback Ratings</div>
                  </div>
                </div>
              ) : (
                <p>Loading analytics...</p>
              )}

              {stats?.refusals_by_reason && (
                <div className="refusal-breakdown">
                  <h4 className="section-title">Refusals by Reason Code (FR-35)</h4>
                  <div className="code-breakdown-list">
                    {Object.entries(stats.refusals_by_reason).map(([code, count]) => (
                      <div key={code} className="breakdown-row">
                        <span className="code-pill">{code}</span>
                        <span className="count-badge">{count} times</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
