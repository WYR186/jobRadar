"""
Celery Beat scheduler configuration — Phase 5.

Defines periodic task schedule.
Activate by running: celery -A apps.worker.main beat --loglevel=info
"""
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    # Scan for new scored jobs and send realtime notifications (every 30 min)
    "scan-and-notify-every-30min": {
        "task": "notifications.scan_and_notify",
        "schedule": 30 * 60,  # 30 minutes in seconds
        "args": (1,),  # look back 1 hour
    },
    # Daily digest at 8:00 AM UTC
    "daily-digest-8am": {
        "task": "notifications.generate_digest",
        "schedule": crontab(hour=8, minute=0),
        "args": (24,),  # last 24 hours
    },
    # Cleanup old notifications weekly
    "cleanup-notifications-weekly": {
        "task": "notifications.cleanup_old_notifications",
        "schedule": crontab(day_of_week=0, hour=2, minute=0),  # Sunday 2am
        "args": (30,),
    },
}
