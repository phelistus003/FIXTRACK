from django.utils import timezone
from datetime import timedelta
from django.db.models import Q

from accounts.models import User
from reports.models import IssueReport
from .models import Notification


def create_notification(recipient, message, notification_type, issue=None):

    return Notification.objects.create(
        recipient=recipient,
        issue=issue,
        message=message,
        notification_type=notification_type
    )


def notify_assignment(assignment):

    return create_notification(
        recipient=assignment.technician,
        issue=assignment.issue,
        notification_type=Notification.NotificationType.ASSIGNMENT,
        message=f"You have been assigned issue: {assignment.issue.title}."
    )


def notify_reporter(issue, message):

    return create_notification(
        recipient=issue.reporter,
        issue=issue,
        notification_type=Notification.NotificationType.STATUS_UPDATE,
        message=message
    )


def notify_resolution(issue):

    return create_notification(
        recipient=issue.reporter,
        issue=issue,
        notification_type=Notification.NotificationType.RESOLUTION,
        message=f"Your reported issue '{issue.title}' has been resolved."
    )


def notify_overdue_supervisors(issue):

    supervisors = User.objects.filter(
        role=User.Role.SUPERVISOR,
        department=issue.asset.department
    )

    created_notifications = 0

    for supervisor in supervisors:

        already_notified = Notification.objects.filter(
            recipient=supervisor,
            issue=issue,
            notification_type=Notification.NotificationType.OVERDUE
        ).exists()

        if already_notified:
            continue

        create_notification(
            recipient=supervisor,
            issue=issue,
            notification_type=Notification.NotificationType.OVERDUE,
            message=f"Issue '{issue.title}' has had no action for seven days."
        )

        created_notifications += 1

    return created_notifications

def check_overdue_issues():

    cutoff_time = timezone.now() - timedelta(days=7)

    open_statuses = [
        IssueReport.Status.PENDING,
        IssueReport.Status.APPROVED,
        IssueReport.Status.ASSIGNED,
        IssueReport.Status.IN_PROGRESS
    ]

    overdue_issues = IssueReport.objects.filter(
        status__in=open_statuses
    ).filter(
        Q(last_action_at__lte=cutoff_time) |
        Q(last_action_at__isnull=True, created_at__lte=cutoff_time)
    )

    total_notifications = 0

    for issue in overdue_issues:
        total_notifications += notify_overdue_supervisors(issue)

    return total_notifications