import React, { useState } from 'react';
import { X, ThumbsUp, ThumbsDown, Send } from 'lucide-react';

export default function FeedbackModal({ messageId, rating, onClose, onSubmitSuccess }) {
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message_id: messageId,
          rating: rating,
          comment: comment.trim()
        })
      });
      if (res.ok) {
        onSubmitSuccess();
        onClose();
      }
    } catch (err) {
      console.error("Feedback submit error:", err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card modal-small" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-wrap">
            {rating === 'up' ? (
              <ThumbsUp size={18} className="icon-green" />
            ) : (
              <ThumbsDown size={18} className="icon-red" />
            )}
            <h3>Provide Feedback</h3>
          </div>
          <button className="btn-icon" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-body">
          <p className="feedback-subtitle">
            {rating === 'up'
              ? 'Great! What made this answer helpful?'
              : 'Sorry about that! How could this answer be improved?'}
          </p>

          <textarea
            className="input-field"
            rows="3"
            placeholder="Optional comment..."
            value={comment}
            onChange={e => setComment(e.target.value)}
          />

          <div className="modal-footer">
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              <Send size={14} /> Submit Feedback
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
