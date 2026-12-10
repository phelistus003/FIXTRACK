from django.core.exceptions import ValidationError

from .models import IssueReport
from assets.models import Asset
from django.utils import timezone
from accounts.models import User
from notifications.services import notify_reporter


def submit_issue(
    user,
    asset_id,
    title,
    description,
    severity,
    building="",
    room="",
    location_details=""
):
    try:
        asset = Asset.objects.get(pk=asset_id)
    except Asset.DoesNotExist:
        raise ValidationError("The selected asset does not exist.")

    if asset.status != Asset.Status.ACTIVE:
        raise ValidationError("You can only report issues for active assets.")

    if not title or not title.strip():
        raise ValidationError("Title is required.")
    title = title.strip()
    if not description or not description.strip():
         raise ValidationError("Description is required.")
    description = description.strip()

    if not description or not description.strip():
        raise ValidationError("Description is required.")

    if severity not in IssueReport.Severity.values:
        raise ValidationError("Invalid issue severity.")

    issue = IssueReport.objects.create(
    asset=asset,
    reporter=user,
    title=title,
    description=description,
    severity=severity,
    building=building.strip(),
    room=room.strip(),
    location_details=location_details.strip()
)

    return issue

def approve_issue(issue_id, supervisor):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if supervisor.role != User.Role.SUPERVISOR:
        raise ValidationError("Only supervisors can approve reports.")

    if issue.status != IssueReport.Status.PENDING:
        raise ValidationError("Only pending reports can be approved.")

    issue.status = IssueReport.Status.APPROVED
    issue.last_action_at = timezone.now()

    issue.save(update_fields=["status", "last_action_at", "updated_at"])
    notify_reporter(issue, "Your issue report has been approved.")

    return issue



def reject_issue(issue_id, supervisor):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if supervisor.role != User.Role.SUPERVISOR:
        raise ValidationError("Only supervisors can reject reports.")

    if issue.status != IssueReport.Status.PENDING:
        raise ValidationError("Only pending reports can be rejected.")

    issue.status = IssueReport.Status.REJECTED
    issue.last_action_at = timezone.now()

    issue.save(update_fields=["status", "last_action_at", "updated_at"])
    notify_reporter(issue, "Your issue report has been rejected.")

    return issue
