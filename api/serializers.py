
from rest_framework import serializers

from assets.models import Department, Category, Asset
from accounts.models import User
from reports.models import IssueReport
from assignments.models import Assignment
from maintenance.models import MaintenanceActivity, Resolution
from notifications.models import Notification
from reports.models import IssueImage


class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = "__all__"


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = "__all__"


class AssetSerializer(serializers.ModelSerializer):

    class Meta:
        model = Asset
        fields = "__all__"
        read_only_fields = ("created_at",)




class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "admission_number",
            "email",
            "first_name",
            "last_name",
            "role",
            "department",
        )
        read_only_fields = ("id", "role")


    
      
           
##class IssueReportSerializer(serializers.ModelSerializer):

    ##class Meta:
       ## model = IssueReport
        ##fields = (
            ##"id",
            ##"asset",
           # "reporter",
            #"title",
            #"description",
            #"severity",
            #"status",
           # "created_at",
           # "updated_at",
           # "last_action_at",
       # )
        #read_only_fields = (
            #"id",
            #"reporter",
            #"status",
            #"created_at",
            #"updated_at",
            #"last_action_at",
        #)


class AssignmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Assignment
        fields = "__all__"
        read_only_fields = ("assigned_at",)


class MaintenanceActivitySerializer(serializers.ModelSerializer):

    class Meta:

        model = MaintenanceActivity
        fields = "__all__"
        read_only_fields = ("technician", "created_at")


class ResolutionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Resolution
        fields = "__all__"
        read_only_fields = ("resolved_by", "resolved_at")


class NotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Notification
        fields = "__all__"
        read_only_fields = (
            "recipient",
            "issue",
            "message",
            "notification_type",
            "created_at",
        )


class IssueImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = IssueImage
        fields = [
            "id",
            "image",
            "uploaded_at",
        ]
        read_only_fields = ["id", "uploaded_at"]


class IssueReportSerializer(serializers.ModelSerializer):

    images = IssueImageSerializer(many=True, read_only=True)

    image_uploads = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        max_length=5
    )

    class Meta:
        model = IssueReport
        fields = (
            "id",
            "asset",
            "reporter",
            "title",
            "description",
            "severity",
            "status",
            "created_at",
            "updated_at",
            "last_action_at",
            "images",
            "image_uploads",
            "building",
            "room",
            "location_details",
        )

        read_only_fields = (
            "id",
            "reporter",
            "status",
            "created_at",
            "updated_at",
            "last_action_at",
        )

    def validate_image_uploads(self, images):
        for image in images:
            if image.size > 5 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Each image must be smaller than 5 MB."
                )

        return images