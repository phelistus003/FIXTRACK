from django.shortcuts import render

# Create your views here.

from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from assets.models import Department, Category, Asset
from rest_framework.permissions import IsAuthenticated
from reports.models import IssueReport
from .serializers import IssueReportSerializer, UserSerializer

from assignments.models import Assignment
from .serializers import AssignmentSerializer
from maintenance.models import MaintenanceActivity, Resolution
from notifications.models import Notification
#from notifications.models import Notification,
from .serializers import NotificationSerializer
from reports.services import approve_issue, reject_issue
from api.serializers import IssueReportSerializer

from accounts.models import User
from assignments.models import Assignment
from assignments.services import assign_technician, reassign_technician
from api.serializers import AssignmentSerializer
from django.core.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from accounts.serializers import RegisterSerializer
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
#from .serializers import IssueReportSerializer, UserSerializer




from maintenance.services import (
    record_maintenance_activity,
    resolve_issue,
)

from .serializers import (
    MaintenanceActivitySerializer,
    ResolutionSerializer,
)

from .serializers import (
    DepartmentSerializer,
    CategorySerializer,
    AssetSerializer,
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class DepartmentListView(generics.ListAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class AssetListView(generics.ListAPIView):
    queryset = Asset.objects.select_related(
        "category",
        "department",
    ).all()

    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class IssueReportListCreateView(generics.ListCreateAPIView):

    serializer_class = IssueReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == user.Role.ADMINISTRATOR:
            return IssueReport.objects.select_related(
                "asset",
                "reporter",
                "asset__department",
            ).all()

        if user.role == user.Role.SUPERVISOR:
            return IssueReport.objects.filter(
                asset__department=user.department
            ).select_related("asset", "reporter")

        if user.role == user.Role.TECHNICIAN:
            return IssueReport.objects.filter(
                assignments__technician=user,
                assignments__is_current=True,
            ).select_related("asset", "reporter").distinct()

        return IssueReport.objects.filter(
            reporter=user
        ).select_related("asset", "reporter")

    def perform_create(self, serializer):
        from reports.services import submit_issue
        from reports.models import IssueImage

        images = serializer.validated_data.get("image_uploads", [])

        issue = submit_issue(
            user=self.request.user,
            asset_id=serializer.validated_data["asset"].id,
            title=serializer.validated_data["title"],
            description=serializer.validated_data["description"],
            severity=serializer.validated_data["severity"],
            building=serializer.validated_data.get("building", ""),
            room=serializer.validated_data.get("room", ""),
            location_details=serializer.validated_data.get("location_details", ""),
            )
        for image in images:

            IssueImage.objects.create(
            issue=issue,
            image=image
        )

        self.created_issue = issue
        serializer.instance = issue


class AssignmentListView(generics.ListAPIView):

    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == user.Role.ADMINISTRATOR:
            return Assignment.objects.all()

        if user.role == user.Role.SUPERVISOR:
            return Assignment.objects.filter(
                issue__asset__department=user.department
            )

        return Assignment.objects.filter(
            technician=user
        )


class MaintenanceActivityListView(generics.ListAPIView):

    serializer_class = MaintenanceActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == user.Role.ADMINISTRATOR:
            return MaintenanceActivity.objects.all()

        if user.role == user.Role.SUPERVISOR:
            return MaintenanceActivity.objects.filter(
                issue__asset__department=user.department
            )

        return MaintenanceActivity.objects.filter(
            technician=user
        )


class ResolutionListView(generics.ListAPIView):

    serializer_class = ResolutionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == user.Role.ADMINISTRATOR:
            return Resolution.objects.all()

        if user.role == user.Role.SUPERVISOR:
            return Resolution.objects.filter(
                issue__asset__department=user.department
            )

        if user.role == user.Role.TECHNICIAN:
            return Resolution.objects.filter(
                resolved_by=user
            )

        return Resolution.objects.filter(
            issue__reporter=user
        )


class NotificationListView(generics.ListAPIView):

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related("issue")


class ApproveIssueView(APIView):

    def post(self, request, pk):

        issue = get_object_or_404(IssueReport, pk=pk)

        if request.user.role != "SUPERVISOR":
            raise PermissionDenied("Only supervisors can approve reports.")

        if issue.asset.department_id != request.user.department_id:
            raise PermissionDenied(
                "You cannot approve reports from another department."
            )

        try:
            issue = approve_issue(
                issue_id=issue.id,
                supervisor=request.user
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            IssueReportSerializer(issue).data,
            status=status.HTTP_200_OK
        )

class RejectIssueView(APIView):

    def post(self, request, pk):

        issue = get_object_or_404(IssueReport, pk=pk)

        if request.user.role != "SUPERVISOR":
            raise PermissionDenied("Only supervisors can reject reports.")

        if issue.asset.department_id != request.user.department_id:
            raise PermissionDenied(
                "You cannot reject reports from another department."
            )

        try:
            issue = reject_issue(
                issue_id=issue.id,
                supervisor=request.user
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            IssueReportSerializer(issue).data,
            status=status.HTTP_200_OK
        )

class AssignTechnicianView(APIView):

    def post(self, request, pk):

        issue = get_object_or_404(IssueReport, pk=pk)

        if request.user.role != User.Role.SUPERVISOR:
            raise PermissionDenied("Only supervisors can assign technicians.")

        if issue.asset.department_id != request.user.department_id:
            raise PermissionDenied(
                "You cannot assign reports from another department."
            )

        technician_id = request.data.get("technician")

        if not technician_id:
            return Response(
                {"error": "Technician ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        technician = get_object_or_404(User, pk=technician_id)

        try:
            assignment = assign_technician(
                issue_id=issue.id,
                technician=technician,
                supervisor=request.user
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            AssignmentSerializer(assignment).data,
            status=status.HTTP_201_CREATED
        )
class ReassignTechnicianView(APIView):

    def post(self, request, pk):

        issue = get_object_or_404(IssueReport, pk=pk)

        if request.user.role != User.Role.SUPERVISOR:
            raise PermissionDenied(
                "Only supervisors can reassign technicians."
            )

        if issue.asset.department_id != request.user.department_id:
            raise PermissionDenied(
                "You cannot reassign reports from another department."
            )

        technician_id = request.data.get("technician")

        if not technician_id:
            return Response(
                {"error": "Technician ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_technician = get_object_or_404(User, pk=technician_id)

        try:
            assignment = reassign_technician(
                issue_id=issue.id,
                new_technician=new_technician,
                supervisor=request.user
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            AssignmentSerializer(assignment).data,
            status=status.HTTP_200_OK
        )

class RecordMaintenanceActivityView(APIView):

    def post(self, request, pk):

        if request.user.role != User.Role.TECHNICIAN:
            raise PermissionDenied(
                "Only technicians can record maintenance activities."
            )

        action_taken = request.data.get("action_taken")

        try:
            activity = record_maintenance_activity(
                issue_id=pk,
                technician=request.user,
                action_taken=action_taken,
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            MaintenanceActivitySerializer(activity).data,
            status=status.HTTP_201_CREATED,
        )

class ResolveIssueView(APIView):

    def post(self, request, pk):

        if request.user.role != User.Role.TECHNICIAN:
            raise PermissionDenied(
                "Only technicians can resolve issues."
            )

        summary = request.data.get("summary")

        try:
            resolution = resolve_issue(
                issue_id=pk,
                technician=request.user,
                summary=summary,
            )
        except ValidationError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            ResolutionSerializer(resolution).data,
            status=status.HTTP_201_CREATED,
        )


class MarkNotificationReadView(APIView):

    def post(self, request, pk):

        notification = get_object_or_404(
            Notification,
            pk=pk,
            recipient=request.user
        )

        notification.is_read = True
        notification.save(update_fields=["is_read"])

        return Response(
            NotificationSerializer(notification).data,
            status=status.HTTP_200_OK
        )

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class TechnicianListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == User.Role.ADMINISTRATOR:
            return User.objects.filter(
                role=User.Role.TECHNICIAN
            )

        if user.role == User.Role.SUPERVISOR:
            return User.objects.filter(
                role=User.Role.TECHNICIAN,
                department=user.department
            )

        return User.objects.none()

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


