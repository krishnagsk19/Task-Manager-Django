from datetime import timedelta
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from tasks.models import Task


class Command(BaseCommand):
    help = 'Send console email reminders for overdue or upcoming tasks (due today or tomorrow).'

    def handle(self, *args, **options):
        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)

        due_tasks = Task.objects.select_related('user').filter(
            due_date__isnull=False,
            due_date__lte=tomorrow,
        ).exclude(status='done')

        if not due_tasks.exists():
            self.stdout.write(self.style.WARNING('No overdue or upcoming tasks found.'))
            return

        sent_count = 0
        for task in due_tasks:
            recipient = task.user.email or f'{task.user.username}@example.com'

            if task.due_date < today:
                urgency = 'OVERDUE'
            elif task.due_date == today:
                urgency = 'DUE TODAY'
            else:
                urgency = 'DUE TOMORROW'

            subject = f'[{urgency}] Task Reminder: {task.title}'
            message = (
                f'Hi {task.user.username},\n\n'
                f'This is a reminder for your task "{task.title}".\n'
                f'Status: {task.get_status_display()}\n'
                f'Priority: {task.get_priority_display()}\n'
                f'Due Date: {task.due_date}\n\n'
                f'Please log in to TaskManager to update your progress.'
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient],
                fail_silently=False,
            )
            sent_count += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully sent {sent_count} reminder email(s) to console!'))