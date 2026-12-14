import React, { useState, useEffect, useRef } from 'react';
import {
  FileText,
  Upload,
  Trash2,
  Send,
  Sparkles,
  Shield,
  HelpCircle,
  Copy,
  Check,
  ThumbsUp,
  ThumbsDown,
  Download,
  RotateCcw,
  BookOpen,
  Settings,
  AlertTriangle,
  Info,
  CheckCircle2,
  XCircle,
  Loader2
} from 'lucide-react';
import CitationModal from './components/CitationModal';
import SettingsModal from './components/SettingsModal';
import FeedbackModal from './components/FeedbackModal';
import './App.css';

const SAMPLE_QUESTIONS = [
  "What is the minimum attendance required for examinations?",
  "What is the national anti-ragging helpline number?",
  "What is the fee refund policy if a student withdraws within 15 days?",
  "What are the rules regarding artificial intelligence tools?",
  "How many days of casual leave (CL) are employees entitled to per year?"
];

export default function App() {
  const [sessionId, setSessionId] = useState(() => localStorage.getItem('docuask_session_id') || '');
  const [documents, setDocuments] = useState([]);
  const [selectedDocId, setSelectedDocId] = useState('');
  const [messages, setMessages] = useState([]);
  const [inputQuestion, setInputQuestion] = useState('');
  const [loadingAnswer, setLoadingAnswer] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  
  // Modals & Popups
  const [activeCitation, setActiveCitation] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  const [feedbackTarget, setFeedbackTarget] = useState(null); // { messageId, rating }
  const [copiedId, setCopiedId] = useState(null);

  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Initialize or fetch session
  useEffect(() => {
    initSession();
  }, []);

  const initSession = async () => {
    let currentId = sessionId;
    if (currentId) {
      try {
        const checkRes = await fetch(`/api/session?session_id=${currentId}`);
        if (!checkRes.ok) {
          currentId = '';
          setSessionId('');
          localStorage.removeItem('docuask_session_id');
        }
      } catch (err) {
        console.error("Failed to verify session:", err);
      }
    }
    if (!currentId) {
      try {
        const res = await fetch('/api/session', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ seed_policy: true })
        });
        if (res.ok) {
          const data = await res.json();
          currentId = data.session_id;
          setSessionId(currentId);
          localStorage.setItem('docuask_session_id', currentId);
        }
      } catch (err) {
        console.error("Failed to create session:", err);
      }
    }
    if (currentId) {
      fetchDocuments(currentId);
    }
  };

  const fetchDocuments = async (sid = sessionId) => {
    if (!sid) return;
    try {
      const res = await fetch(`/api/documents?session_id=${sid}`);
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (err) {
      console.error("Failed to load documents:", err);
    }
  };

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loadingAnswer]);

  // Upload handler (FR-02, FR-03, FR-04, FR-08)
  const handleFileUpload = async (files) => {
    if (!files || files.length === 0) return;
    setUploading(true);
    setUploadError('');

    const file = files[0];
    const allowed = ['.pdf', '.docx', '.txt', '.md'];
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!allowed.includes(ext)) {
      setUploadError(`Unsupported format "${ext}". Supported formats: PDF, DOCX, TXT, MD.`);
      setUploading(false);
      return;
    }

    if (file.size > 20 * 1024 * 1024) {
      setUploadError('File size exceeds the 20MB limit (FR-02).');
      setUploading(false);
      return;
    }

    const formData = new FormData();
    formData.append('file', file);
    if (sessionId) {
      formData.append('session_id', sessionId);
    }

    try {
      const res = await fetch('/api/documents', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) {
        setUploadError(data.error || 'Failed to upload document.');
      } else {
        const activeSid = data.session_id || sessionId;
        if (activeSid && activeSid !== sessionId) {
          setSessionId(activeSid);
          localStorage.setItem('docuask_session_id', activeSid);
        }
        await fetchDocuments(activeSid);
      }
    } catch (err) {
      setUploadError('Upload failed: Backend server unreachable. Please verify Django is running on port 8000.');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  // Delete Document (FR-05)
  const handleDeleteDoc = async (docId, e) => {
    e.stopPropagation();
    if (!confirm('Are you sure you want to remove this document and its indexed vectors?')) return;
    try {
      const res = await fetch(`/api/documents/${docId}`, { method: 'DELETE' });
      if (res.ok) {
        if (selectedDocId === docId) setSelectedDocId('');
        fetchDocuments();
      }
    } catch (err) {
      console.error("Delete doc error:", err);
    }
  };

  // Re-seed ECR Policy Manual
  const handleSeedCollegePolicy = async () => {
    try {
      setUploading(true);
      const res = await fetch('/api/seed_policy', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId })
      });
      if (res.ok) {
        fetchDocuments();
      }
    } catch (err) {
      console.error("Seed policy error:", err);
    } finally {
      setUploading(false);
    }
  };

  // Clear Chat (FR-41)
  const handleClearChat = () => {
    setMessages([]);
  };

  // Delete All Data (FR-41)
  const handleDeleteAllData = async () => {
    if (!confirm('This will delete all uploaded documents, conversation history, and vectors for this session. Continue?')) return;
    try {
      await fetch('/api/session', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId })
      });
      localStorage.removeItem('docuask_session_id');
      setSessionId('');
      setDocuments([]);
      setMessages([]);
      setSelectedDocId('');
      initSession();
    } catch (err) {
      console.error("Delete session error:", err);
    }
  };

  // Ask question (FR-01, FR-20, FR-22, FR-23)
  const handleSendMessage = async (customQ) => {
    const q = (customQ || inputQuestion).trim();
    if (!q || loadingAnswer) return;

    if (q.length > 2000) {
      alert("Question exceeds the 2,000-character limit.");
      return;
    }

    const userMsg = {
      id: Date.now(),
      role: 'user',
      text: q,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMsg]);
    setInputQuestion('');
    setLoadingAnswer(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          question: q,
          document_id: selectedDocId || null
        })
      });

      const data = await res.json();
      if (res.ok) {
        const botMsg = {
          id: data.message_id || Date.now() + 1,
          role: 'assistant',
          text: data.answer,
          citations: data.citations || [],
          refused: data.refused,
          reasonCode: data.reason_code,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages(prev => [...prev, botMsg]);
      } else {
        const errorMsg = {
          id: Date.now() + 1,
          role: 'assistant',
          text: data.error || "An error occurred while communicating with the document engine.",
          isError: true,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        setMessages(prev => [...prev, errorMsg]);
      }
    } catch (err) {
      const errorMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        text: "Failed to connect to the backend server. Please verify the Django backend is running.",
        isError: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoadingAnswer(false);
    }
  };

  // Copy answer to clipboard (FR-43)
  const handleCopyAnswer = (id, text) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  // Export conversation (FR-43)
  const handleExportChat = () => {
    if (messages.length === 0) return;
    let exportText = `# DocuAsk Conversation Export\nSession: ${sessionId}\nDate: ${new Date().toLocaleString()}\n\n`;
    messages.forEach(m => {
      exportText += `### [${m.timestamp}] ${m.role === 'user' ? 'USER' : 'DOCUASK'}\n${m.text}\n\n`;
      if (m.citations && m.citations.length > 0) {
        exportText += `Citations:\n`;
        m.citations.forEach(c => {
          exportText += `- ${c.document} (Page ${c.page})\n`;
        });
        exportText += '\n';
      }
    });

    const blob = new Blob([exportText], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `DocuAsk_Chat_${Date.now()}.md`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="app-container">
      {/* LEFT SIDEBAR: Document Management */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="brand-wrap">
            <div className="brand-icon-box">
              <Shield size={22} className="brand-icon" />
            </div>
            <div>
              <h1 className="brand-title">DocuAsk</h1>
              <p className="brand-subtitle">Document-Grounded Q&A</p>
            </div>
          </div>
          <button
            className="btn-icon"
            onClick={() => setShowSettings(true)}
            title="Admin Configuration & Analytics"
          >
            <Settings size={18} />
          </button>
        </div>

        {/* Document Scope Selector (FR-07) */}
        <div className="scope-box">
          <label className="scope-label">Query Target:</label>
          <select
            className="scope-select"
            value={selectedDocId}
            onChange={e => setSelectedDocId(e.target.value)}
          >
            <option value="">All Documents in Session ({documents.filter(d => d.status === 'Ready').length})</option>
            {documents.filter(d => d.status === 'Ready').map(d => (
              <option key={d.doc_id} value={d.doc_id}>
                {d.file_name} ({d.page_count} p.)
              </option>
            ))}
          </select>
        </div>

        {/* Hidden File Input outside container to prevent event bubbling */}
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: 'none' }}
          accept=".pdf,.docx,.txt,.md"
          onChange={e => {
            if (e.target.files && e.target.files.length > 0) {
              handleFileUpload(e.target.files);
            }
          }}
        />

        {/* Upload Zone (FR-02, FR-08) */}
        <div
          className={`upload-dropzone ${isDragging ? 'drag-over' : ''}`}
          onDragOver={e => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={e => {
            e.preventDefault();
            setIsDragging(false);
            handleFileUpload(e.dataTransfer.files);
          }}
          onClick={() => fileInputRef.current?.click()}
        >
          <Upload size={22} className="upload-icon" />
          <p className="upload-main-text">Click to browse or drop file</p>
          <span className="upload-sub-text">PDF, DOCX, TXT, MD (Max 20MB)</span>
        </div>

        {uploading && (
          <div className="status-banner banner-info">
            <Loader2 size={16} className="spin-icon" />
            <span>Extracting and indexing passages...</span>
          </div>
        )}

        {uploadError && (
          <div className="status-banner banner-error">
            <AlertTriangle size={16} />
            <span>{uploadError}</span>
          </div>
        )}

        {/* Document List */}
        <div className="document-list-section">
          <div className="doc-section-header">
            <span className="section-label">Uploaded Documents</span>
            <span className="doc-count">{documents.length}/5</span>
          </div>

          <div className="doc-items-wrap">
            {documents.length === 0 ? (
              <div className="empty-docs-box">
                <FileText size={28} className="empty-icon" />
                <p>No documents loaded yet.</p>
                <button
                  className="btn btn-outline-sm"
                  onClick={handleSeedCollegePolicy}
                >
                  <BookOpen size={14} /> Load College Policy PDF
                </button>
              </div>
            ) : (
              documents.map(doc => (
                <div
                  key={doc.doc_id}
                  className={`doc-card ${selectedDocId === doc.doc_id ? 'selected' : ''}`}
                  onClick={() => setSelectedDocId(selectedDocId === doc.doc_id ? '' : doc.doc_id)}
                >
                  <div className="doc-card-info">
                    <FileText size={18} className="doc-file-icon" />
                    <div className="doc-details">
                      <p className="doc-name" title={doc.file_name}>{doc.file_name}</p>
                      <div className="doc-badges">
                        <span className="badge-tag">{doc.page_count} pages</span>
                        <span className={`status-badge status-${doc.status.toLowerCase()}`}>
                          {doc.status}
                        </span>
                      </div>
                    </div>
                  </div>
                  <button
                    className="btn-icon-subtle"
                    title="Remove document"
                    onClick={(e) => handleDeleteDoc(doc.doc_id, e)}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Sidebar Footer Actions */}
        <div className="sidebar-footer">
          <button className="btn btn-secondary-sm" onClick={handleClearChat} title="Clear conversation history">
            <RotateCcw size={14} /> Clear Chat
          </button>
          <button className="btn btn-danger-sm" onClick={handleDeleteAllData} title="Delete all session data (FR-41)">
            <Trash2 size={14} /> Delete All Data
          </button>
        </div>
      </aside>

      {/* RIGHT MAIN: Chat Interface */}
      <main className="main-chat">
        {/* Top Chat Bar */}
        <header className="chat-navbar">
          <div className="nav-left">
            <div className="nav-title-box">
              <h2 className="chat-title">
                {selectedDocId
                  ? `Target: ${documents.find(d => d.doc_id === selectedDocId)?.file_name}`
                  : "ECR College Institutional Policy Assistant"}
              </h2>
              <div className="nav-meta-pills">
                <span className="meta-pill">
                  <Shield size={12} /> Strict Grounding Mode
                </span>
                <span className="meta-pill">
                  <BookOpen size={12} /> {documents.filter(d => d.status === 'Ready').length} Document(s) Active
                </span>
              </div>
            </div>
          </div>

          <div className="nav-actions">
            <button
              className="btn btn-outline"
              onClick={handleExportChat}
              disabled={messages.length === 0}
              title="Export Conversation (FR-43)"
            >
              <Download size={15} /> Export Chat
            </button>
          </div>
        </header>

        {/* Messages Feed */}
        <section className="messages-area">
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-hero-card">
                <div className="hero-icon-box">
                  <BookOpen size={36} className="hero-icon" />
                </div>
                <h3 className="hero-heading">Document-Grounded Q&A</h3>
                <p className="hero-desc">
                  Ask questions about the <strong>ECR College Institutional Policy Manual</strong> or any uploaded document.
                  Answers are guaranteed to be drawn <em>strictly</em> from retrieved passages, with exact page citations and zero hallucination.
                </p>

                <div className="sample-prompts-section">
                  <span className="sample-title">Suggested Inquiries:</span>
                  <div className="prompts-grid">
                    {SAMPLE_QUESTIONS.map((q, idx) => (
                      <button
                        key={idx}
                        className="prompt-chip"
                        onClick={() => handleSendMessage(q)}
                      >
                        <HelpCircle size={14} className="chip-icon" />
                        <span>{q}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="chat-flow">
              {messages.map(msg => (
                <div
                  key={msg.id}
                  className={`message-row ${msg.role === 'user' ? 'user-row' : 'bot-row'}`}
                >
                  <div className={`message-bubble ${msg.role === 'user' ? 'user-bubble' : 'bot-bubble'} ${msg.refused ? 'refusal-bubble' : ''}`}>
                    {/* Refusal Notice Header (SRS 7.1) */}
                    {msg.refused && (
                      <div className="refusal-alert-header">
                        <Info size={16} />
                        <span>Out-of-Scope / Not Found in Documents ({msg.reasonCode || 'REFUSAL'})</span>
                      </div>
                    )}

                    {/* Message Body */}
                    <div className="message-content">
                      {msg.text.split('\n\n').map((para, i) => (
                        <p key={i} className="content-paragraph">{para}</p>
                      ))}
                    </div>

                    {/* Citations Chips (FR-25, FR-26) */}
                    {msg.citations && msg.citations.length > 0 && (
                      <div className="citations-row">
                        <span className="citation-label">Verified Sources:</span>
                        <div className="citation-chips-container">
                          {msg.citations.map((cit, ci) => (
                            <button
                              key={ci}
                              className="citation-chip"
                              onClick={() => setActiveCitation(cit)}
                              title="Click to view supporting passage extract"
                            >
                              <BookOpen size={13} />
                              <span>{cit.document} • p. {cit.page}</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Assistant Message Actions */}
                    {msg.role === 'assistant' && (
                      <div className="message-actions-bar">
                        <span className="msg-time">{msg.timestamp}</span>
                        <div className="actions-right">
                          <button
                            className="action-btn"
                            onClick={() => handleCopyAnswer(msg.id, msg.text)}
                            title="Copy answer"
                          >
                            {copiedId === msg.id ? <Check size={14} className="icon-green" /> : <Copy size={14} />}
                          </button>
                          <button
                            className="action-btn"
                            onClick={() => setFeedbackTarget({ messageId: msg.id, rating: 'up' })}
                            title="Helpful answer"
                          >
                            <ThumbsUp size={14} />
                          </button>
                          <button
                            className="action-btn"
                            onClick={() => setFeedbackTarget({ messageId: msg.id, rating: 'down' })}
                            title="Unhelpful / Inaccurate"
                          >
                            <ThumbsDown size={14} />
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loadingAnswer && (
                <div className="message-row bot-row">
                  <div className="message-bubble bot-bubble loading-bubble">
                    <div className="dot-typing">
                      <div className="dot"></div>
                      <div className="dot"></div>
                      <div className="dot"></div>
                    </div>
                    <span className="loading-label">Searching passages & generating grounded response...</span>
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>
          )}
        </section>

        {/* Input Bar (FR-01, FR-06) */}
        <footer className="chat-input-container">
          <form
            className="input-form"
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
          >
            <div className="input-box-wrapper">
              <textarea
                className="chat-textarea"
                rows="1"
                placeholder={
                  selectedDocId
                    ? `Ask anything about ${documents.find(d => d.doc_id === selectedDocId)?.file_name}...`
                    : "Ask questions strictly answered by the uploaded policy manual..."
                }
                value={inputQuestion}
                maxLength={2000}
                onChange={e => setInputQuestion(e.target.value)}
                onKeyDown={e => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage();
                  }
                }}
              />
              <div className="input-bottom-row">
                <span className={`char-counter ${inputQuestion.length > 1800 ? 'counter-warn' : ''}`}>
                  {inputQuestion.length}/2,000 chars
                </span>
                <button
                  type="submit"
                  className="send-btn"
                  disabled={!inputQuestion.trim() || loadingAnswer}
                  aria-label="Submit question"
                >
                  <Send size={16} />
                </button>
              </div>
            </div>
          </form>
        </footer>
      </main>

      {/* Supporting Passage Citation Modal (FR-26) */}
      {activeCitation && (
        <CitationModal
          citation={activeCitation}
          onClose={() => setActiveCitation(null)}
        />
      )}

      {/* Admin Settings & Statistics Modal (FR-50, FR-51) */}
      {showSettings && (
        <SettingsModal
          onClose={() => {
            setShowSettings(false);
            fetchDocuments();
          }}
        />
      )}

      {/* Thumbs Feedback Rating Modal (FR-44) */}
      {feedbackTarget && (
        <FeedbackModal
          messageId={feedbackTarget.messageId}
          rating={feedbackTarget.rating}
          onClose={() => setFeedbackTarget(null)}
          onSubmitSuccess={() => alert('Feedback recorded! Thank you.')}
        />
      )}
    </div>
  );
}
