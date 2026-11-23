from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from reports.models import IssueReport
from assignments.models import Assignment
from .models import MaintenanceActivity, Resolution
from notifications.services import notify_resolution



@transaction.atomic
def record_maintenance_activity(issue_id, technician, action_taken):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if technician.role != User.Role.TECHNICIAN:
        raise ValidationError("Only technicians can record maintenance activities.")

    assignment = Assignment.objects.filter(
        issue=issue,
        technician=technician,
        is_current=True
    ).first()

    if assignment is None:
        raise ValidationError("You are not assigned to this issue.")

    if issue.status not in [
        IssueReport.Status.ASSIGNED,
        IssueReport.Status.IN_PROGRESS
    ]:
        raise ValidationError("This issue cannot receive maintenance activity.")

    if not action_taken or not action_taken.strip():
        raise ValidationError("Action taken is required.")

    activity = MaintenanceActivity.objects.create(
        issue=issue,
        technician=technician,
        action_taken=action_taken.strip()
    )

    issue.status = IssueReport.Status.IN_PROGRESS
    issue.last_action_at = timezone.now()
    update_asset_status(issue.asset)

    issue.save(update_fields=["status", "last_action_at", "updated_at"])

    return activity


@transaction.atomic
def resolve_issue(issue_id, technician, summary):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if technician.role != User.Role.TECHNICIAN:
        raise ValidationError("Only technicians can resolve issues.")

    assignment = Assignment.objects.filter(
        issue=issue,
        technician=technician,
        is_current=True
    ).first()

    if assignment is None:
        raise ValidationError("You are not assigned to this issue.")

    if issue.status != IssueReport.Status.IN_PROGRESS:
        raise ValidationError("Only issues in progress can be resolved.")

    if not summary or not summary.strip():
        raise ValidationError("Resolution summary is required.")

    resolution = Resolution.objects.create(
        issue=issue,
        resolved_by=technician,
        summary=summary.strip()
    )

    issue.status = IssueReport.Status.RESOLVED
    issue.asset.status = issue.asset.Status.ACTIVE
   # issue.asset.save(update_fields=["status"])
    #issue.last_action_at = timezone.now()
    update_asset_status(issue.asset)

    issue.save(update_fields=["status", "last_action_at", "updated_at"])
    notify_resolution(issue)

    return resolution

def update_asset_status(asset):

    active_maintenance = IssueReport.objects.filter(
        asset=asset,
        status=IssueReport.Status.IN_PROGRESS
    ).exists()

    if active_maintenance:
        asset.status = asset.Status.UNDER_MAINTENANCE
    else:
        asset.status = asset.Status.ACTIVE

    asset.save(update_fields=["status"])

