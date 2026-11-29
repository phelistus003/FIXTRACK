
from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from reports.models import IssueReport
from assignments.models import Assignment
from maintenance.models import Resolution


def get_issues_queryset(department=None):
    issues = IssueReport.objects.all()

    if department is not None:
        issues = issues.filter(asset__department=department)

    return issues


def get_dashboard_summary(department=None):
    issues = get_issues_queryset(department)

    return {
        "total_issues": issues.count(),
        "pending": issues.filter(
            status=IssueReport.Status.PENDING
        ).count(),
        "in_progress": issues.filter(
            status=IssueReport.Status.IN_PROGRESS
        ).count(),
        "resolved": issues.filter(
            status=IssueReport.Status.RESOLVED
        ).count(),
        "rejected": issues.filter(
            status=IssueReport.Status.REJECTED
        ).count(),
        "assigned": issues.filter(
            status=IssueReport.Status.ASSIGNED
        ).count(),
    }


def get_issues_by_status(department=None):
    return get_issues_queryset(department).values(
        "status"
    ).annotate(
        total=Count("id")
    ).order_by("status")


def get_issues_by_severity(department=None):
    return get_issues_queryset(department).values(
        "severity"
    ).annotate(
        total=Count("id")
    ).order_by("severity")


def get_reports_by_department(department=None):
    return get_issues_queryset(department).values(
        "asset__department__name"
    ).annotate(
        total=Count("id")
    ).order_by("-total")


def get_technician_workload(department=None):
    assignments = Assignment.objects.filter(is_current=True)

    if department is not None:
        assignments = assignments.filter(
            issue__asset__department=department
        )

    return assignments.values(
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


def get_average_resolution_time(department=None):
    resolutions = Resolution.objects.select_related("issue")

    if department is not None:
        resolutions = resolutions.filter(
            issue__asset__department=department
        )

    durations = [
        resolution.resolved_at - resolution.issue.created_at
        for resolution in resolutions
    ]

    if not durations:
        return None

    return sum(durations, timedelta()) / len(durations)


def get_overdue_issue_count(department=None):
    cutoff_time = timezone.now() - timedelta(days=7)

    open_statuses = [
        IssueReport.Status.PENDING,
        IssueReport.Status.APPROVED,
        IssueReport.Status.ASSIGNED,
        IssueReport.Status.IN_PROGRESS
    ]

    issues = get_issues_queryset(department)

    return issues.filter(
        status__in=open_statuses
    ).filter(
        Q(last_action_at__lte=cutoff_time) |
        Q(
            last_action_at__isnull=True,
            created_at__lte=cutoff_time
        )
    ).count()
