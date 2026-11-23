from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from reports.models import IssueReport
from assignments.models import Assignment
from maintenance.models import Resolution


def get_dashboard_summary():

    total_issues = IssueReport.objects.count()

    pending = IssueReport.objects.filter(
        status=IssueReport.Status.PENDING
    ).count()

    in_progress = IssueReport.objects.filter(
        status=IssueReport.Status.IN_PROGRESS
    ).count()

    resolved = IssueReport.objects.filter(
        status=IssueReport.Status.RESOLVED
    ).count()

    rejected = IssueReport.objects.filter(
        status=IssueReport.Status.REJECTED
    ).count()

    assigned = IssueReport.objects.filter(
    status=IssueReport.Status.ASSIGNED
    ).count()   

    return {
        "total_issues": total_issues,
        "pending": pending,
        "in_progress": in_progress,
        "resolved": resolved,
        "rejected": rejected,
        "assigned": assigned,
        
    }


def get_issues_by_status():

    return IssueReport.objects.values("status").annotate(
        total=Count("id")
    ).order_by("status")


def get_issues_by_severity():

    return IssueReport.objects.values("severity").annotate(
        total=Count("id")
    ).order_by("severity")


def get_reports_by_department():

    return IssueReport.objects.values(
        "asset__department__name"
    ).annotate(
        total=Count("id")
    ).order_by("-total")


def get_technician_workload():

    return Assignment.objects.filter(
        is_current=True
    ).values(
        "technician__username"
    ).annotate(
        assigned_issues=Count(
            "issue",
            filter=Q(
                issue__status__in=[
                    IssueReport.Status.ASSIGNED,
                    IssueReport.Status.IN_PROGRESS
                ]
            )
        )
    ).order_by("-assigned_issues")


def get_average_resolution_time():

    resolutions = Resolution.objects.select_related("issue")

    durations = [
        resolution.resolved_at - resolution.issue.created_at
        for resolution in resolutions
    ]

    if not durations:
        return None

    return sum(durations, timedelta()) / len(durations)


def get_overdue_issue_count():

    cutoff_time = timezone.now() - timedelta(days=7)

    open_statuses = [
        IssueReport.Status.PENDING,
        IssueReport.Status.APPROVED,
        IssueReport.Status.ASSIGNED,
        IssueReport.Status.IN_PROGRESS
    ]

    return IssueReport.objects.filter(
        status__in=open_statuses
    ).filter(
        Q(last_action_at__lte=cutoff_time) |
        Q(last_action_at__isnull=True, created_at__lte=cutoff_time)
    ).count()