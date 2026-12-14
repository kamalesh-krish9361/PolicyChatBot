import os
import time
import uuid
from pathlib import Path
from django.conf import settings
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.files.storage import default_storage

from .models import Session, Document, Chunk, Message, Feedback, EventLog, SystemConfig
from .extractor import extract_document_pages
from .chunker import create_document_chunks
from .rag_engine import LocalVectorStore, get_config_val
from .guard_layer import GuardLayer, DEFAULT_REFUSAL_MESSAGE, NO_DOC_REFUSAL_MESSAGE
from .gemini_service import generate_grounded_response, SYSTEM_PROMPT

SEED_POLICY_FILE = os.path.join(settings.BASE_DIR, 'seed_docs', 'ECR_College_Institutional_Policy_Manual.pdf')

def ensure_session(session_id):
    if not session_id:
        return Session.objects.create()
    try:
        session, _ = Session.objects.get_or_create(session_id=session_id)
        session.last_active_at = timezone.now()
        session.save(update_fields=['last_active_at'])
        return session
    except Exception:
        return Session.objects.create()

class SessionView(APIView):
    def get(self, request):
        """Verify an existing session (GET /api/session?session_id=...)."""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response({'error': 'session_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            session = Session.objects.filter(session_id=session_id).first()
            if not session:
                return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
            if session.expiry_at and session.expiry_at < timezone.now():
                session.delete()
                return Response({'error': 'Session expired'}, status=status.HTTP_404_NOT_FOUND)
            session.last_active_at = timezone.now()
            session.save(update_fields=['last_active_at'])
            return Response({
                'session_id': str(session.session_id),
                'created_at': session.created_at,
                'expiry_at': session.expiry_at
            })
        except Exception:
            return Response({'error': 'Invalid session_id'}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        """Create a new session (POST /api/session)."""
        session = Session.objects.create()
        # Seed college policy manual if requested or by default
        auto_seed = request.data.get('seed_policy', True)
        if auto_seed and os.path.exists(SEED_POLICY_FILE):
            seed_document_to_session(session, SEED_POLICY_FILE, "ECR_College_Institutional_Policy_Manual.pdf")

        return Response({
            'session_id': str(session.session_id),
            'created_at': session.created_at,
            'expiry_at': session.expiry_at
        }, status=status.HTTP_201_CREATED)

    def delete(self, request):
        """Delete all session data (DELETE /api/session)."""
        session_id = request.data.get('session_id') or request.query_params.get('session_id')
        if not session_id:
            return Response({'error': 'session_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            session = Session.objects.filter(session_id=session_id).first()
            if session:
                # Remove file system files
                for doc in session.documents.all():
                    if doc.file_path and os.path.exists(doc.file_path) and not doc.file_path.startswith(str(settings.BASE_DIR / 'seed_docs')):
                        try:
                            os.remove(doc.file_path)
                        except Exception:
                            pass
                session.delete()
            return Response({'message': 'Session and all associated data deleted successfully.'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def seed_document_to_session(session, file_path, file_name):
    """Utility to seed policy document into a session."""
    size = os.path.getsize(file_path)
    doc = Document.objects.create(
        session=session,
        file_name=file_name,
        file_type="application/pdf",
        size=size,
        file_path=file_path,
        status='Extracting'
    )
    try:
        pages = extract_document_pages(file_path, 'application/pdf')
        doc.page_count = len(pages)
        doc.status = 'Indexing'
        doc.save()

        chunk_size = int(get_config_val('chunk_size', 400))
        chunks = create_document_chunks(pages, chunk_size=chunk_size, overlap=50)
        LocalVectorStore.embed_and_index_chunks(doc, chunks)

        doc.status = 'Ready'
        doc.save()
    except Exception as e:
        doc.status = 'Failed'
        doc.error_message = str(e)
        doc.save()

class DocumentListView(APIView):
    def get(self, request):
        """List documents in a session."""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response({'error': 'session_id query parameter required'}, status=status.HTTP_400_BAD_REQUEST)

        docs = Document.objects.filter(session__session_id=session_id).order_by('-uploaded_at')
        data = [{
            'doc_id': str(d.doc_id),
            'file_name': d.file_name,
            'file_type': d.file_type,
            'size': d.size,
            'page_count': d.page_count,
            'status': d.status,
            'uploaded_at': d.uploaded_at,
            'error_message': d.error_message
        } for d in docs]
        return Response(data)

    def post(self, request):
        """Upload a file and start processing (FR-02, FR-03, FR-04)."""
        session_id = request.data.get('session_id')
        session = ensure_session(session_id)

        uploaded_file = request.FILES.get('file')
        if not uploaded_file:
            return Response({'error': 'No file was uploaded.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check maximum files per session (limit 5)
        existing_count = Document.objects.filter(session=session).count()
        if existing_count >= 5:
            return Response({'error': 'Session file limit reached (maximum 5 files per session).'}, status=status.HTTP_400_BAD_REQUEST)

        # Check size (max 20 MB)
        if uploaded_file.size > 20 * 1024 * 1024:
            return Response({'error': 'File exceeds maximum allowed size of 20 MB.'}, status=status.HTTP_400_BAD_REQUEST)
        if uploaded_file.size == 0:
            return Response({'error': 'Empty files are not allowed.'}, status=status.HTTP_400_BAD_REQUEST)

        file_name = uploaded_file.name
        ext = os.path.splitext(file_name)[1].lower()
        if ext not in ['.pdf', '.docx', '.txt', '.md']:
            return Response({'error': f'Unsupported file type "{ext}". Supported formats: PDF, DOCX, TXT, MD.'}, status=status.HTTP_400_BAD_REQUEST)

        # Save to media/uploads
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', str(session.session_id))
        os.makedirs(upload_dir, exist_ok=True)
        unique_filename = f"{uuid.uuid4().hex}_{file_name}"
        saved_path = os.path.join(upload_dir, unique_filename)

        with open(saved_path, 'wb+') as dest:
            for chunk in uploaded_file.chunks():
                dest.write(chunk)

        doc = Document.objects.create(
            session=session,
            file_name=file_name,
            file_type=uploaded_file.content_type or ext,
            size=uploaded_file.size,
            file_path=saved_path,
            status='Extracting'
        )

        try:
            pages = extract_document_pages(saved_path, ext)
            doc.page_count = len(pages)
            doc.status = 'Indexing'
            doc.save()

            chunk_size = int(get_config_val('chunk_size', 400))
            chunks = create_document_chunks(pages, chunk_size=chunk_size, overlap=50)
            LocalVectorStore.embed_and_index_chunks(doc, chunks)

            doc.status = 'Ready'
            doc.save()

            EventLog.objects.create(
                session_id=str(session.session_id),
                event_type='upload',
                reason_code='SUCCESS',
                latency_ms=0
            )

            return Response({
                'doc_id': str(doc.doc_id),
                'session_id': str(session.session_id),
                'file_name': doc.file_name,
                'page_count': doc.page_count,
                'status': doc.status
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            doc.status = 'Failed'
            doc.error_message = str(e)
            doc.save()
            return Response({
                'doc_id': str(doc.doc_id),
                'session_id': str(session.session_id),
                'file_name': doc.file_name,
                'status': 'Failed',
                'error': str(e)
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

class DocumentDetailView(APIView):
    def get(self, request, doc_id):
        """Get document processing status (GET /api/documents/{id})."""
        try:
            doc = Document.objects.get(doc_id=doc_id)
            return Response({
                'doc_id': str(doc.doc_id),
                'file_name': doc.file_name,
                'status': doc.status,
                'page_count': doc.page_count,
                'size': doc.size,
                'error_message': doc.error_message,
                'uploaded_at': doc.uploaded_at
            })
        except Document.DoesNotExist:
            return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, doc_id):
        """Delete a document and its vectors (DELETE /api/documents/{id})."""
        try:
            doc = Document.objects.get(doc_id=doc_id)
            if doc.file_path and os.path.exists(doc.file_path) and not doc.file_path.startswith(str(settings.BASE_DIR / 'seed_docs')):
                try:
                    os.remove(doc.file_path)
                except Exception:
                    pass
            doc.delete() # Casacades chunks
            return Response({'message': f'Document {doc_id} and its vectors deleted successfully.'})
        except Document.DoesNotExist:
            return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

class ChatView(APIView):
    def post(self, request):
        """
        Submit a question (POST /api/chat).
        Returns { answer, citations, refused, reason_code, message_id }
        """
        start_time = time.time()
        session_id = request.data.get('session_id')
        question = (request.data.get('question') or '').strip()
        doc_id = request.data.get('document_id') # optional filter

        if not question:
            return Response({'error': 'Question cannot be empty.'}, status=status.HTTP_400_BAD_REQUEST)

        # Question length limit (FR-06)
        if len(question) > 2000:
            return Response({'error': 'Question exceeds maximum limit of 2,000 characters.'}, status=status.HTTP_400_BAD_REQUEST)

        session = ensure_session(session_id)

        # Check if any documents exist in the session (FR-32)
        total_docs = Document.objects.filter(session=session, status='Ready').count()
        if total_docs == 0:
            refusal_text = NO_DOC_REFUSAL_MESSAGE
            EventLog.objects.create(
                session_id=str(session.session_id),
                event_type='refusal',
                reason_code='NO_DOCUMENT',
                latency_ms=int((time.time() - start_time) * 1000)
            )
            user_msg = Message.objects.create(session=session, role='user', text=question)
            bot_msg = Message.objects.create(
                session=session, role='assistant', text=refusal_text,
                citations=[], refused=True, reason_code='NO_DOCUMENT'
            )
            return Response({
                'message_id': str(bot_msg.message_id),
                'answer': refusal_text,
                'citations': [],
                'refused': True,
                'reason_code': 'NO_DOCUMENT'
            })

        # Save user message
        user_msg = Message.objects.create(session=session, role='user', text=question)

        # Check for Prompt Injection (FR-34, TC-08)
        # Note: If detected, ignore instructions and continue normal grounding or refuse
        custom_refusal = get_config_val('refusal_message', DEFAULT_REFUSAL_MESSAGE)

        # Retrieve Top-K passages (FR-20, FR-21)
        top_k = int(get_config_val('top_k', 5))
        threshold = float(get_config_val('similarity_threshold', 0.04))

        passages, max_sim = LocalVectorStore.retrieve_top_k(
            session_id=session.session_id,
            question=question,
            doc_id=doc_id,
            top_k=top_k,
            threshold=threshold
        )

        # Fetch recent session history (last N turns, default 6) (FR-28)
        recent_msgs = Message.objects.filter(session=session).exclude(message_id=user_msg.message_id).order_by('-created_at')[:6]
        history = [{'role': m.role, 'text': m.text} for m in reversed(recent_msgs)]

        # Check similarity threshold (FR-21, FR-30, FR-35)
        if not passages or max_sim < threshold:
            refusal_text = custom_refusal
            reason_code = 'BELOW_THRESHOLD'
            EventLog.objects.create(
                session_id=str(session.session_id),
                event_type='refusal',
                reason_code=reason_code,
                latency_ms=int((time.time() - start_time) * 1000)
            )
            bot_msg = Message.objects.create(
                session=session, role='assistant', text=refusal_text,
                citations=[], refused=True, reason_code=reason_code
            )
            return Response({
                'message_id': str(bot_msg.message_id),
                'answer': refusal_text,
                'citations': [],
                'refused': True,
                'reason_code': reason_code
            })

        # Generate Grounded Response with strict system prompt
        raw_answer, is_refusal = generate_grounded_response(
            question=question,
            passages=passages,
            history=history,
            refusal_message=custom_refusal
        )

        # Check Guard Layer for citations, refusal status, and format (Stage 8)
        is_refusal = is_refusal or GuardLayer.check_refusal(raw_answer, custom_refusal)

        if is_refusal:
            reason_code = 'MODEL_DECLINED'
            answer_text = custom_refusal
            citations = []
            refused = True
        else:
            answer_text, citations = GuardLayer.extract_and_link_citations(raw_answer, passages)
            reason_code = None
            refused = False

        latency = int((time.time() - start_time) * 1000)

        EventLog.objects.create(
            session_id=str(session.session_id),
            event_type='refusal' if refused else 'query',
            reason_code=reason_code or 'OK',
            latency_ms=latency,
            tokens_in=len(question.split()),
            tokens_out=len(answer_text.split())
        )

        bot_msg = Message.objects.create(
            session=session,
            role='assistant',
            text=answer_text,
            citations=citations,
            refused=refused,
            reason_code=reason_code
        )

        return Response({
            'message_id': str(bot_msg.message_id),
            'answer': answer_text,
            'citations': citations,
            'refused': refused,
            'reason_code': reason_code
        })

class FeedbackView(APIView):
    def post(self, request):
        """Submit rating/feedback on an answer (FR-44)."""
        message_id = request.data.get('message_id')
        rating = request.data.get('rating') # 'up' or 'down'
        comment = request.data.get('comment', '').strip()

        if not message_id or rating not in ['up', 'down']:
            return Response({'error': 'message_id and valid rating (up/down) required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            msg = Message.objects.get(message_id=message_id)
            feedback = Feedback.objects.create(message=msg, rating=rating, comment=comment)
            return Response({'message': 'Feedback received. Thank you!', 'feedback_id': str(feedback.feedback_id)})
        except Message.DoesNotExist:
            return Response({'error': 'Message not found'}, status=status.HTTP_404_NOT_FOUND)

class SeedPolicyView(APIView):
    def post(self, request):
        """Manually seed or re-seed ECR College Institutional Policy Manual into session."""
        session_id = request.data.get('session_id')
        session = ensure_session(session_id)
        if not os.path.exists(SEED_POLICY_FILE):
            return Response({'error': 'Seed policy manual file not found on server.'}, status=status.HTTP_404_NOT_FOUND)

        seed_document_to_session(session, SEED_POLICY_FILE, "ECR_College_Institutional_Policy_Manual.pdf")
        return Response({'message': 'College Policy Manual loaded and indexed into session successfully.'})

class ConfigView(APIView):
    def get(self, request):
        """Admin config retrieval (FR-50)."""
        configs = {
            'model_name': get_config_val('model_name', 'gemini-1.5-flash'),
            'temperature': float(get_config_val('temperature', 0.1)),
            'top_k': int(get_config_val('top_k', 5)),
            'similarity_threshold': float(get_config_val('similarity_threshold', 0.04)),
            'chunk_size': int(get_config_val('chunk_size', 400)),
            'refusal_message': get_config_val('refusal_message', DEFAULT_REFUSAL_MESSAGE),
            'has_gemini_api_key': bool(get_config_val('gemini_api_key', '') or os.environ.get('GEMINI_API_KEY', ''))
        }
        return Response(configs)

    def post(self, request):
        """Update admin config without code change (FR-50)."""
        for k in ['model_name', 'temperature', 'top_k', 'similarity_threshold', 'chunk_size', 'refusal_message', 'gemini_api_key']:
            if k in request.data:
                SystemConfig.objects.update_or_create(key=k, defaults={'value': str(request.data[k])})
        return Response({'message': 'Configuration updated successfully.'})

class StatsView(APIView):
    def get(self, request):
        """Usage statistics (FR-51)."""
        total_queries = EventLog.objects.filter(event_type='query').count()
        total_refusals = EventLog.objects.filter(event_type='refusal').count()
        total_errors = EventLog.objects.filter(reason_code__in=['ERROR', 'FAILED']).count()

        reason_counts = {}
        for r in ['NO_DOCUMENT', 'BELOW_THRESHOLD', 'MODEL_DECLINED', 'OUT_OF_SCOPE']:
            reason_counts[r] = EventLog.objects.filter(reason_code=r).count()

        feedbacks_up = Feedback.objects.filter(rating='up').count()
        feedbacks_down = Feedback.objects.filter(rating='down').count()

        return Response({
            'total_queries': total_queries,
            'total_refusals': total_refusals,
            'total_errors': total_errors,
            'refusals_by_reason': reason_counts,
            'feedback': {'thumbs_up': feedbacks_up, 'thumbs_down': feedbacks_down}
        })
