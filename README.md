# DocuAsk: Document-Grounded Q&A Chatbot (Powered by Google Gemini API)

A production-grade, document-grounded Question & Answering chatbot application built with **Django REST Framework** (Python) and **React.js**, strictly following the **DocuAsk Software Requirements Specification (SRS)** and pre-loaded with the **ECR College Institutional Policy Manual (28 Pages)**.

---

## 🌟 Key Features & SRS Compliance

1. **Strict Document Grounding (SRS Section 5)**:
   - Uses the official **DocuAsk Grounding System Prompt** and Prompt Template.
   - Enforces the 8 grounding rules: answer exclusively from retrieved passages, no external knowledge speculation, and zero hallucination.
   - If the answer is not contained in the documents, the model responds with the standardized refusal message:
     > *"I could not find this information in the uploaded document(s), so I am unable to answer. You can try rephrasing your question or upload a document that covers this topic."*
   - Logs refusal reason codes: `NO_DOCUMENT`, `BELOW_THRESHOLD`, `MODEL_DECLINED`, `OUT_OF_SCOPE`.

2. **Pre-Fed College Policy Manual**:
   - The 28-page **ECR College Institutional Policy Manual** (`ECR_College_Institutional_Policy_Manual.pdf`) is pre-loaded and automatically indexed into 31 passages with page number tracking.
   - Covers all 25 policy chapters: Admissions, Attendance & Grading, Student Code of Conduct, Anti-Ragging, POSH & Gender Equity, Grievance Redressal, Fee Refund & Scholarships, IT & Cyber Security, Artificial Intelligence, Employee Leave & Service Rules, Campus Safety & Emergency Helplines.

3. **Multi-Format Document Ingestion & RAG Pipeline**:
   - Supported Formats: **PDF**, **DOCX**, **TXT**, **MD** (up to 20MB, 5 files per session).
   - Word chunking with overlap (~400 words per passage, 50-word overlap) preserving document name and exact page numbers.
   - Guard layer that parses and links citations in the format `[Document, p. X]`.
   - Clickable citation chips in the UI that open an inspector showing the exact source text extract.

4. **Modern Two-Panel UI (React.js)**:
   - **Left Sidebar**: Drag-and-drop document upload, real-time status (`Uploading`, `Extracting`, `Indexing`, `Ready`, `Failed`), per-document deletion, scope filtering ("All documents" vs. specific document), and session data wipe.
   - **Right Chat Area**: Interactive chat stream, suggested inquiry chips, citations viewer modal, copy answer, export conversation to Markdown, thumbs up/down rating with comments, and admin configuration & analytics modal.

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### 2. Quick Local Hosting (Recommended)

Run either startup script from the project root to apply migrations, ensure the React production bundle is built, and start the server on `http://127.0.0.1:8000/`:

- **Windows Batch**: Double-click `start_local.bat` or run `.\start_local.bat`
- **PowerShell**: `.\start_local.ps1` (pass `-RebuildFrontend` to rebuild the React app)

Optionally copy `.env.example` to `.env` and set `GEMINI_API_KEY` (or configure it inside the app's Admin Settings modal).

### 3. Manual Backend Setup (Django)

```bash
# Install Python dependencies if needed
pip install -r backend/requirements.txt

# Navigate to the backend directory
cd backend

# Run database migrations
python manage.py migrate

# Start the Django server
python manage.py runserver 127.0.0.1:8000
```

The Django server serves both the backend REST APIs at `http://127.0.0.1:8000/api/` and the built React frontend at `http://127.0.0.1:8000/`.

### 4. Frontend Development (React + Vite)

If you wish to run the React frontend with Vite hot-reloading:

```bash
# In a separate terminal, navigate to the frontend directory
cd frontend

# Start the Vite development server (proxies API requests to Django)
npm run dev
```

Visit `http://localhost:5173` in your browser.

---

## 🧪 Automated Test Suite (SRS Section 10 Verification)

Run the Django automated verification tests matching SRS test cases (TC-01 through TC-13):

```bash
cd backend
python manage.py test
```

Test coverage includes:
- **TC-01**: Document question answering with exact page citations.
- **TC-04 / TC-05**: General knowledge refusal handling (`BELOW_THRESHOLD` / `OUT_OF_SCOPE`).
- **TC-06**: Querying before uploading any document (`NO_DOCUMENT`).
- **TC-08**: Prompt injection resistance (guarding against instructions inside text).
- **TC-13**: Document deletion and vector cleanup.
- **FR-50 / FR-51**: Admin configuration and statistics tracking.

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/session` | Creates a new isolated user session and auto-seeds the college policy manual |
| `DELETE` | `/api/session` | Wipes all session documents, messages, and vectors |
| `GET` | `/api/documents?session_id=<id>` | Lists uploaded documents and their processing status |
| `POST` | `/api/documents` | Uploads and indexes a new document (PDF, DOCX, TXT, MD) |
| `DELETE` | `/api/documents/<doc_id>` | Deletes a specific document and its vector chunks |
| `POST` | `/api/chat` | Submits a question; returns answer, citations, and refusal status |
| `POST` | `/api/feedback` | Submits thumbs up/down rating and comment |
| `GET` / `POST` | `/api/config` | Reads or updates model name, temperature, top-k, threshold, and API key |
| `GET` | `/api/stats` | Returns query analytics, refusal counts by reason code, and ratings |
| `POST` | `/api/seed_policy` | Re-seeds the ECR College Policy Manual into current session |
