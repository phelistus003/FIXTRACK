from django.db import models


class Notification(models.Model):

    class NotificationType(models.TextChoices):
        ASSIGNMENT = "ASSIGNMENT", "Assignment"
        STATUS_UPDATE = "STATUS_UPDATE", "Status Update"
        OVERDUE = "OVERDUE", "Overdue"
        RESOLUTION = "RESOLUTION", "Resolution"

    recipient = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications"
    )

    issue = models.ForeignKey(
        "reports.IssueReport",
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True
    )

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.recipient.username} - {self.notification_type}"