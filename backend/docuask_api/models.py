import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta

class Session(models.Model):
    session_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    last_active_at = models.DateTimeField(auto_now=True)
    expiry_at = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.expiry_at:
            self.expiry_at = timezone.now() + timedelta(hours=24)
        super().save(*args, **kwargs)

    def __str__(self):
        return str(self.session_id)


class Document(models.Model):
    STATUS_CHOICES = [
        ('Uploading', 'Uploading'),
        ('Extracting', 'Extracting'),
        ('Indexing', 'Indexing'),
        ('Ready', 'Ready'),
        ('Failed', 'Failed'),
    ]

    doc_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='documents')
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    size = models.BigIntegerField(default=0)
    page_count = models.IntegerField(default=1)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Uploading')
    file_path = models.CharField(max_length=500, blank=True, default='')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    error_message = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.file_name} ({self.status})"


class Chunk(models.Model):
    chunk_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doc = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    session_id = models.UUIDField(db_index=True)
    page = models.IntegerField(default=1)
    chunk_index = models.IntegerField(default=0)
    text = models.TextField()
    vector_json = models.TextField(blank=True, default='[]')

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.doc.file_name} (p.{self.page})"


class Message(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ]

    message_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    text = models.TextField()
    citations = models.JSONField(default=list, blank=True)
    refused = models.BooleanField(default=False)
    reason_code = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role}: {self.text[:40]}"


class Feedback(models.Model):
    feedback_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='feedbacks')
    rating = models.CharField(max_length=10) # 'up' or 'down'
    comment = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback {self.rating} on {self.message_id}"


class EventLog(models.Model):
    event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=100, blank=True, default='')
    event_type = models.CharField(max_length=50) # 'query', 'refusal', 'error', 'upload'
    reason_code = models.CharField(max_length=50, blank=True, null=True)
    latency_ms = models.IntegerField(default=0)
    tokens_in = models.IntegerField(default=0)
    tokens_out = models.IntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_type} - {self.reason_code or 'OK'} ({self.latency_ms}ms)"


class SystemConfig(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()

    def __str__(self):
        return f"{self.key}: {self.value}"
