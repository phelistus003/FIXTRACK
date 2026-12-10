
from django.urls import path
from .views import ApproveIssueView, RejectIssueView

from .views import (
    DepartmentListView,
    CategoryListView,
    AssetListView,
    IssueReportListCreateView,
    AssignmentListView,
    MaintenanceActivityListView,
    ResolutionListView,
    NotificationListView,
    ApproveIssueView,
    RejectIssueView,
    AssignTechnicianView,
    ReassignTechnicianView,
    RecordMaintenanceActivityView,
    ResolveIssueView,
    UserProfileView,
    TechnicianListView,
    RegisterView,
    #StaffUserListCreateView,
)
from .views import (
    # your existing views...
    MarkNotificationReadView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("departments/", DepartmentListView.as_view(), name="departments"),
    path("categories/", CategoryListView.as_view(), name="categories"),
    path("assets/", AssetListView.as_view(), name="assets"),
    path("reports/", IssueReportListCreateView.as_view(), name="reports"),
    path("assignments/", AssignmentListView.as_view(), name="assignments"),
    path("maintenance/", MaintenanceActivityListView.as_view(), name="maintenance"),
    path("resolutions/", ResolutionListView.as_view(), name="resolutions"),
    path("notifications/", NotificationListView.as_view(), name="notifications"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path(
    "reports/<int:pk>/approve/",
    ApproveIssueView.as_view(),
    name="approve-issue"
),
    path(
    "reports/<int:pk>/reject/",
    RejectIssueView.as_view(),
    name="reject-issue"
),
    path(
    "reports/<int:pk>/assign/",
    AssignTechnicianView.as_view(),
    name="assign-technician"
),
    path(
    "reports/<int:pk>/reassign/",
    ReassignTechnicianView.as_view(),
    name="reassign-technician"
),

    path(
        "reports/<int:pk>/maintenance/",
        RecordMaintenanceActivityView.as_view(),
        name="record-maintenance",
    ),
    path(
        "reports/<int:pk>/resolve/",
        ResolveIssueView.as_view(),
        name="resolve-issue",
    ),

    path(
    "notifications/<int:pk>/read/",
    MarkNotificationReadView.as_view(),
    name="mark-notification-read",
),
path(
    "technicians/",
    TechnicianListView.as_view(),
    name="technicians"
),



]
