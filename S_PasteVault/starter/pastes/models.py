"""Reference entities are supplied; candidate must enforce contract and transactions."""
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone

class Paste(models.Model):
    class Visibility(models.TextChoices):
        PUBLIC = 'PUBLIC', 'Public'
        UNLISTED = 'UNLISTED', 'Unlisted'
        PRIVATE = 'PRIVATE', 'Private'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pastes')
    title = models.CharField(max_length=120)
    content = models.TextField()
    visibility = models.CharField(max_length=8, choices=Visibility.choices, default=Visibility.PRIVATE)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=['created_at']), models.Index(fields=['author', 'created_at'])]
    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

class Comment(models.Model):
    paste = models.ForeignKey(Paste, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class AuditEvent(models.Model):
    """No FK to Paste: hard deletes must not erase the audit trail."""
    class Action(models.TextChoices):
        CREATED = 'CREATED', 'Created'
        UPDATED = 'UPDATED', 'Updated'
        DELETED = 'DELETED', 'Deleted'
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='paste_events')
    paste_uuid = models.UUIDField(db_index=True)
    action = models.CharField(max_length=7, choices=Action.choices)
    created_at = models.DateTimeField(auto_now_add=True)

class CommentCreationEvent(models.Model):
    """Minimal retained metadata to count comments even after content deletion."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='comment_events')
    created_at = models.DateTimeField(auto_now_add=True)
    comment_id_snapshot = models.BigIntegerField()
