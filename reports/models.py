from django.db import models


class IssueReport(models.Model):

    class Severity(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"
        CRITICAL = "CRITICAL", "Critical"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        ASSIGNED = "ASSIGNED", "Assigned"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        RESOLVED = "RESOLVED", "Resolved"
        REJECTED = "REJECTED", "Rejected"

    asset = models.ForeignKey(
        "assets.Asset",
        on_delete=models.PROTECT,
        related_name="reports"
    )

    reporter = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="submitted_reports"
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    building = models.CharField(
    max_length=150,
    blank=True
)

    room = models.CharField(
    max_length=100,
    blank=True
)

    location_details = models.TextField(
    blank=True
)

    severity = models.CharField(
        max_length=20,
        choices=Severity.choices,
        default=Severity.MEDIUM
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_action_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return self.title


class IssueImage(models.Model):
    issue = models.ForeignKey(
        IssueReport,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(upload_to="issue_images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.issue.title}"