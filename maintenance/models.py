from django.db import models


class MaintenanceActivity(models.Model):

    issue = models.ForeignKey(
        "reports.IssueReport",
        on_delete=models.PROTECT,
        related_name="maintenance_activities"
    )

    technician = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="maintenance_activities"
    )

    action_taken = models.TextField()

    evidence = models.FileField(
        upload_to="maintenance/evidence/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.issue.title} - {self.technician.username}"


class Resolution(models.Model):

    issue = models.OneToOneField(
        "reports.IssueReport",
        on_delete=models.PROTECT,
        related_name="resolution"
    )

    resolved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="resolutions"
    )

    summary = models.TextField()

    resolved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resolution - {self.issue.title}"