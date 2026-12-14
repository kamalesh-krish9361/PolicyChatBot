<<<<<<< HEAD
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
=======
# 📚 DocuAsk – AI-Powered Document-Grounded Q&A Chatbot

**Ask questions. Get answers directly from your documents.**

DocuAsk is an AI-powered document question-answering application built using **Django REST Framework, React.js, and Google Gemini API**.

It allows users to upload documents, ask questions about their contents, and receive context-based answers with document references and page-level citations.

The application uses a Retrieval-Augmented Generation (RAG) pipeline to retrieve relevant document passages before generating answers. It is designed to minimize hallucinations by restricting responses to the information available in uploaded documents.

---

## ✨ Features

### 🤖 AI-Powered Question Answering
- Powered by Google Gemini API.
- Ask natural-language questions about uploaded documents.
- Generate context-aware answers based on retrieved document passages.
- Strict document-grounding rules to reduce unsupported answers.

### 📄 Multi-Format Document Upload
- Supports PDF, DOCX, TXT, and Markdown files.
- Upload up to 5 documents per session.
- Maximum supported file size: 20 MB.
- Automatic document extraction, processing, and indexing.

### 🔍 Retrieval-Augmented Generation (RAG)
- Retrieves relevant passages from uploaded documents.
- Uses approximately 400-word chunks with 50-word overlap.
- Preserves document names and page information.
- Generates answers using retrieved contextual information.

### 📌 Source Citations
- Page-level document citations.
- Citation format: `[Document, p. X]`.
- Clickable citation chips.
- Source-text inspection for verifying answers.

### 🛡️ Grounded AI Responses
DocuAsk follows strict document-grounding rules.

When the requested information cannot be found in the uploaded documents, the application returns:

> I could not find this information in the uploaded document(s), so I am unable to answer. You can try rephrasing your question or upload a document that covers this topic.

It also tracks refusal reason codes:

- `NO_DOCUMENT`
- `BELOW_THRESHOLD`
- `MODEL_DECLINED`
- `OUT_OF_SCOPE`

### 💻 Modern User Interface
- Two-panel chat interface.
- Drag-and-drop document upload.
- Real-time document processing status.
- Document selection and filtering.
- Individual document deletion.
- Interactive chat experience.
- Suggested questions.
- Copy answers.
- Export conversations to Markdown.
- User feedback and ratings.
- Admin configuration and analytics interface.

### 🏫 Preloaded College Policy Manual
The application includes the **ECR College Institutional Policy Manual (28 Pages)**.

It is automatically indexed into 31 passages with page tracking.

Topics include:
- Admissions.
- Attendance and Grading.
- Student Code of Conduct.
- Anti-Ragging Policies.
- POSH and Gender Equity.
- Grievance Redressal.
- Fee Refunds and Scholarships.
- IT and Cyber Security.
- Artificial Intelligence.
- Employee Leave and Service Rules.
- Campus Safety and Emergency Helplines.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Frontend Build Tool | Vite |
| Backend | Python |
| Backend Framework | Django |
| REST API | Django REST Framework |
| AI Integration | Google Gemini API |
| Architecture | Retrieval-Augmented Generation (RAG) |
| Database | Django-configured database |
| Version Control | Git and GitHub |

---

## 📂 Project Structure

```text
DocuAsk/
│
├── backend/
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── .env.example
├── .gitignore
├── README.md
│
├── start_local.bat
└── start_local.ps1
```

*Note: This is a simplified overview. Your actual project may contain additional files and directories.*

---

## ⚙️ Prerequisites

Install the following before running the project:

- Python 3.10 or later.
- Node.js 18 or later.
- npm.
- Git.
- Google Gemini API key.

---

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/DocuAsk.git
```

Navigate into the project:

```bash
cd DocuAsk
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env`.

Add your Gemini API key and configure the required environment variables.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,*
DJANGO_SECRET_KEY=your_secret_key
```

**Important:** Never upload your actual `.env` file or API keys to GitHub.

### 3. Start the Application (Windows)

The project includes two convenient startup scripts.

**Option A – Batch Script**

Double-click:

```text
start_local.bat
```

Or run:

```bash
.\start_local.bat
```

**Option B – PowerShell Script**

```powershell
.\start_local.ps1
```

To force a frontend rebuild:

```powershell
.\start_local.ps1 -RebuildFrontend
```

These scripts build the React frontend when needed, apply Django database migrations, and start the Django development server.

### 4. Access the Application

Open your browser:

```text
http://127.0.0.1:8000/
```

The backend REST API is available at:

```text
http://127.0.0.1:8000/api/
```

---

## 🔧 Manual Development Setup

### Backend Setup

Install Python dependencies:

```bash
pip install -r backend/requirements.txt
```

Navigate to the backend directory:

```bash
cd backend
```

Apply database migrations:

```bash
python manage.py migrate
```

Start the Django server:

```bash
python manage.py runserver 127.0.0.1:8000
```

### Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

---

## 📡 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/session` | Creates a new session |
| DELETE | `/api/session` | Clears session data |
| GET | `/api/documents` | Lists uploaded documents |
| POST | `/api/documents` | Uploads and indexes documents |
| DELETE | `/api/documents/<doc_id>` | Deletes a document |
| POST | `/api/chat` | Submits questions |
| POST | `/api/feedback` | Submits user feedback |
| GET / POST | `/api/config` | Reads or updates configuration |
| GET | `/api/stats` | Retrieves analytics |
| POST | `/api/seed_policy` | Seeds the college policy manual |

---

## 🧪 Running Tests

The project includes automated Django tests for important application requirements.



```bash
cd backend
python manage.py test
```

<<<<<<< HEAD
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
=======
The documented test coverage includes:

- TC-01: Document question answering with exact page citations.
- TC-04 / TC-05: General knowledge refusal handling.
- TC-06: Querying without uploaded documents.
- TC-08: Prompt injection resistance.
- TC-13: Document deletion and vector cleanup.
- FR-50 / FR-51: Admin configuration and statistics tracking.

---

## 🔐 Security Considerations

- Keep API keys and credentials in environment variables.
- Never commit `.env` files containing real secrets.
- Use a secure Django secret key.
- Disable Django debug mode in production.
- Configure `ALLOWED_HOSTS` for the actual deployment domain.
- Use HTTPS for production deployments.
- Review file upload validation and access controls.
- Configure production database and storage settings before deployment.

**Deployment note:** The included startup scripts use Django's development server. They are intended for local development, not production hosting. A production deployment needs an appropriate production server and deployment configuration.

---

## 🎯 Project Objective

The primary objective of DocuAsk is to make document-based information retrieval easier, faster, and more reliable through AI.

Instead of manually searching lengthy documents, users can simply ask questions and receive answers grounded in the uploaded content, along with citations that help verify the information.

---

## 👨‍💻 Project Information

**Project Name:** DocuAsk

**Category:** Artificial Intelligence / Document Question Answering

**Architecture:** Full-Stack Web Application

**AI Approach:** Retrieval-Augmented Generation (RAG)

**AI Provider:** Google Gemini API

**Frontend:** React.js

**Backend:** Django REST Framework

---

## 📜 License

Choose and add an appropriate open-source license before distributing this project. Until then, no license is granted by this README.

---

⭐ If you find this project interesting, consider starring the repository and sharing it with others!
>>>>>>> 002ae43151a7d48b239b01f80abf44f99e4ca62d
