from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from django.contrib.auth.models import User
from django.test import TestCase

from .agent import extract_total, recommend, review
from .models import Claim, Decision


class ExpenseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        exec((Path(__file__).parent.parent / "seed.py").read_text(), {})
        cls.small, cls.large = Claim.objects.order_by("pk")
        cls.mia = User.objects.get(username="mia")
        cls.fin = User.objects.get(username="fin")

    def act(self, user, claim, action, expected=302):
        self.client.force_login(user)
        url = f"/admin/claims/claim/{claim.pk}/transition/{action}/"
        response = self.client.post(url, {"confirm": "yes"})
        self.assertEqual(response.status_code, expected)
        claim.refresh_from_db()

    def test_cutoff(self):
        self.small.amount = 100
        self.small.save()
        self.act(self.mia, self.small, "approve")
        self.assertEqual(self.small.status, "approved")
        self.act(self.mia, self.small, "approve", 403)
        self.assertEqual(Decision.objects.count(), 1)

    def test_two_people(self):
        self.act(self.fin, self.large, "refer", 403)
        self.act(self.mia, self.large, "approve", 403)
        self.act(self.mia, self.large, "refer")
        self.assertEqual(self.large.status, "finance")
        self.mia.groups.add(*self.fin.groups.all())
        self.act(self.mia, self.large, "pay", 403)
        self.act(self.fin, self.large, "pay")
        self.assertEqual(self.large.status, "approved")
        self.assertEqual(
            list(Decision.objects.order_by("pk").values_list("outcome", flat=True)),
            ["finance", "approved"],
        )

    def test_reject(self):
        self.act(self.mia, self.small, "reject")
        self.act(self.mia, self.large, "refer")
        self.act(self.fin, self.large, "reject")
        self.assertEqual(self.small.status, self.large.status)
        self.assertEqual(self.large.status, "rejected")

    def test_self_review(self):
        self.small.employee = self.mia
        self.small.save()
        self.act(self.mia, self.small, "approve", 403)

    def test_advice(self):
        self.assertIn("No usable", recommend(48, "approve"))
        self.assertIn("agree", recommend(48, "48.00"))
        self.assertEqual(review(self.large, lambda _: "108.00"), 1)
        self.large.refresh_from_db()
        self.assertIn("Check the amount", self.large.advice)
        self.assertEqual(self.large.status, "submitted")
        self.assertFalse(Decision.objects.exists())
        stale = Claim.objects.get(pk=self.large.pk)
        self.act(self.mia, self.large, "reject")
        self.assertEqual(review(stale, lambda _: "180.00"), 0)

    @patch("claims.agent.urlopen")
    def test_local_response(self, mock):
        mock.return_value = BytesIO(b'{"response":"{\\"total\\":\\"48.00\\"}"}')
        self.assertEqual(extract_total("Taxi", "local"), "48.00")
