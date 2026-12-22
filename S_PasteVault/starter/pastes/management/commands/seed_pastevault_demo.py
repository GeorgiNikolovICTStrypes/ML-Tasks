"""Local fixture generator, not part of the candidate's production code."""
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from pastes.models import Paste, Comment

class Command(BaseCommand):
    help = 'Create three local demo accounts and their sample pastes (never run in production).'
    def handle(self, *args, **kwargs):
        users = {}
        for username in ('alice', 'bob', 'carol'):
            user, created = get_user_model().objects.get_or_create(username=username,
                defaults={'email': f'{username}@example.test'})
            if created:
                user.set_password('ExamDemoPassword123!')
                user.save(update_fields=['password'])
            users[username] = user
        samples = [
            ('alice', 'Public API notes', 'Visible to everyone', 'PUBLIC'),
            ('alice', 'Unlisted deployment memo', 'Visible by UUID', 'UNLISTED'),
            ('bob', 'Private security report', 'Only Bob should see this', 'PRIVATE'),
        ]
        for name, title, content, visibility in samples:
            Paste.objects.get_or_create(author=users[name], title=title,
                defaults={'content': content, 'visibility': visibility,
                          'expires_at': timezone.now() + timedelta(days=7)})
        self.stdout.write(self.style.SUCCESS('Seed complete: alice, bob, carol. Demo password: ExamDemoPassword123!'))
