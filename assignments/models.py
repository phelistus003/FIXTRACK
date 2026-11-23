from django.db import models


class Assignment(models.Model):

    issue = models.ForeignKey(
        "reports.IssueReport",
        on_delete=models.PROTECT,
        related_name="assignments"
    )

    technician = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="technician_assignments"
    )

    assigned_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.PROTECT,
        related_name="created_assignments"
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    is_current = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.issue.title} - {self.technician.username}"


    class Meta:
        constraints = [
        models.UniqueConstraint(
            fields=["issue"],
            condition=models.Q(is_current=True),
            name="unique_current_assignment_per_issue"
        )
    ]