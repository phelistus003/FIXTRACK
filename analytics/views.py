
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from accounts.models import User

from .services import (
    get_dashboard_summary,
    get_issues_by_status,
    get_issues_by_severity,
    get_reports_by_department,
    get_technician_workload,
    get_average_resolution_time,
    get_overdue_issue_count,
)


class AnalyticsDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        if user.role == User.Role.ADMINISTRATOR:
            department = None

        elif user.role == User.Role.SUPERVISOR:
            if not user.department:
                raise PermissionDenied(
                    "Your account is not assigned to a department."
                )

            department = user.department

        else:
            raise PermissionDenied(
                "You do not have permission to view analytics."
            )

        average_resolution_time = get_average_resolution_time(
            department
        )

        if average_resolution_time is not None:
            average_resolution_time = (
                average_resolution_time.total_seconds()
            )

        return Response({
            "summary": get_dashboard_summary(department),
            "issues_by_status": list(
                get_issues_by_status(department)
            ),
            "issues_by_severity": list(
                get_issues_by_severity(department)
            ),
            "reports_by_department": list(
                get_reports_by_department(department)
            ),
            "technician_workload": list(
                get_technician_workload(department)
            ),
            "average_resolution_time_seconds": average_resolution_time,
            "overdue_issues": get_overdue_issue_count(department),
        })
