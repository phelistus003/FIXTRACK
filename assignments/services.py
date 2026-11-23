from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from reports.models import IssueReport
from .models import Assignment
from notifications.services import notify_assignment



@transaction.atomic
def assign_technician(issue_id, technician, supervisor):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if supervisor.role != User.Role.SUPERVISOR:
        raise ValidationError("Only supervisors can assign technicians.")

    if technician.role != User.Role.TECHNICIAN:
        raise ValidationError("The selected user is not a technician.")

    if issue.status != IssueReport.Status.APPROVED:
        raise ValidationError("Only approved reports can be assigned.")

    assignment = Assignment.objects.create(
        issue=issue,
        technician=technician,
        assigned_by=supervisor
    )
    notify_assignment(assignment)

    issue.status = IssueReport.Status.ASSIGNED
    issue.last_action_at = timezone.now()
    issue.save(update_fields=["status", "last_action_at", "updated_at"])

    return assignment



@transaction.atomic
def reassign_technician(issue_id, new_technician, supervisor):

    try:
        issue = IssueReport.objects.get(pk=issue_id)
    except IssueReport.DoesNotExist:
        raise ValidationError("Issue report does not exist.")

    if supervisor.role != User.Role.SUPERVISOR:
        raise ValidationError("Only supervisors can reassign technicians.")

    if new_technician.role != User.Role.TECHNICIAN:
        raise ValidationError("The selected user is not a technician.")

    if issue.status not in [
        IssueReport.Status.ASSIGNED,
        IssueReport.Status.IN_PROGRESS
    ]:
        raise ValidationError("Only assigned or in-progress issues can be reassigned.")

    current_assignment = Assignment.objects.filter(
        issue=issue,
        is_current=True
    ).first()

    if current_assignment is None:
        raise ValidationError("This issue has no current technician assignment.")

    if current_assignment.technician == new_technician:
        raise ValidationError("This technician is already assigned.")

    current_assignment.is_current = False
    current_assignment.save(update_fields=["is_current"])

    new_assignment = Assignment.objects.create(
        issue=issue,
        technician=new_technician,
        assigned_by=supervisor
    )

    issue.last_action_at = timezone.now()
    issue.save(update_fields=["last_action_at", "updated_at"])

    notify_assignment(new_assignment)

    return new_assignment
