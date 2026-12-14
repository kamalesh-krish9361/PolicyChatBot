import React from 'react';
import { X, BookOpen, ExternalLink } from 'lucide-react';

export default function CitationModal({ citation, onClose }) {
  if (!citation) return null;

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-wrap">
            <BookOpen size={20} className="icon-blue" />
            <h3>Supporting Passage Citation</h3>
          </div>
          <button className="btn-icon" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        <div className="modal-body">
          <div className="citation-meta-box">
            <div className="meta-item">
              <span className="meta-label">Document:</span>
              <span className="meta-val font-semibold">{citation.document}</span>
            </div>
            <div className="meta-item">
              <span className="meta-label">Page:</span>
              <span className="badge badge-page">Page {citation.page}</span>
            </div>
            {citation.passage_id && (
              <div className="meta-item">
                <span className="meta-label">Passage ID:</span>
                <span className="meta-val code-text">{citation.passage_id.slice(0, 8)}...</span>
              </div>
            )}
          </div>

          <div className="passage-section">
            <h4 className="passage-heading">Grounding Text Extract:</h4>
            <div className="passage-content">
              {citation.text || "No exact raw passage snippet cached for this reference."}
            </div>
          </div>
        </div>

        <div className="modal-footer">
          <p className="note-text">
            Strict Grounding Rule: The bot's answer is exclusively derived from this verified excerpt.
          </p>
          <button className="btn btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
