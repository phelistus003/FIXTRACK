#from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.core.exceptions import ValidationError

from accounts.models import User
from assets.models import Department, Category, Asset
from reports.models import IssueReport
from reports.services import submit_issue


class SubmitIssueTests(TestCase):

    def setUp(self):
        self.department = Department.objects.create(
            name="ICT"
            
        )

        self.category = Category.objects.create(
            name="Electronics"
        )

        self.reporter = User.objects.create_user(
            username="test_reporter",
            password="TestPass123!",
            role=User.Role.REPORTER,
            department=self.department
        )

        self.asset = Asset.objects.create(
            asset_number="TEST-001",
            name="Test Projector",
            category=self.category,
            department=self.department,
            status=Asset.Status.ACTIVE
        )

    def test_report_can_be_submitted(self):
        issue = submit_issue(
            user=self.reporter,
            asset_id=self.asset.id,
            title="Projector not working",
            description="The projector does not display anything.",
            severity=IssueReport.Severity.HIGH
        )

        self.assertEqual(issue.reporter, self.reporter)
        self.assertEqual(issue.asset, self.asset)
        self.assertEqual(issue.status, IssueReport.Status.PENDING)

    def test_inactive_asset_cannot_be_reported(self):
        self.asset.status = Asset.Status.RETIRED
        self.asset.save()

        with self.assertRaises(ValidationError):
            submit_issue(
                user=self.reporter,
                asset_id=self.asset.id,
                title="Projector problem",
                description="The projector is not working.",
                severity=IssueReport.Severity.HIGH
            )

    def test_blank_title_is_rejected(self):
        with self.assertRaises(ValidationError):
            submit_issue(
                user=self.reporter,
                asset_id=self.asset.id,
                title="",
                description="The projector is not working.",
                severity=IssueReport.Severity.HIGH
            )