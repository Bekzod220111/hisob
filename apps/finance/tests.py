from django.urls import reverse
from rest_framework.test import APITestCase

from apps.users.models import User

from .models import Transaction


class FinanceApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_user("oila"))
        self.url = reverse("transaction-list")

    def add(self, kind, amount, date):
        return self.client.post(
            self.url,
            {"transaction_type": kind, "amount": amount, "date": date},
        )

    def summary(self, month):
        return self.client.get(reverse("summary"), {"month": month})

    def test_create_edit_delete(self):
        created = self.add("INCOME", "500000", "2026-12-01")
        self.assertEqual(created.status_code, 201)
        detail = reverse("transaction-detail", args=[created.data["id"]])
        edited = self.client.patch(detail, {"amount": "700000"})
        self.assertEqual(edited.data["amount"], "700000.00")
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertFalse(Transaction.objects.exists())

    def test_invalid_input_is_rejected(self):
        for kind, amount in [("INCOME", "0"), ("EXPENSE", "-5"), ("GIFT", "10"),
                             ("INCOME", "abc"), ("INCOME", "1.234")]:
            with self.subTest(kind=kind, amount=amount):
                self.assertEqual(self.add(kind, amount, "2026-12-01").status_code, 400)
        self.assertFalse(Transaction.objects.exists())

    def test_balance_carries_over(self):
        self.add("INCOME", "1500000", "2026-12-05")
        self.add("EXPENSE", "500000", "2026-12-31")
        january = self.summary("2027-01").data
        self.assertEqual(january["month_income"], "0.00")
        self.assertEqual(january["month_expense"], "0.00")
        self.assertEqual(january["current_balance"], "1000000.00")

        self.add("EXPENSE", "200000", "2027-01-01")
        december = self.summary("2026-12").data
        self.assertEqual(december["month_income"], "1500000.00")
        self.assertEqual(december["month_expense"], "500000.00")
        self.assertEqual(december["current_balance"], "800000.00")

    def test_list_month_filter(self):
        self.add("INCOME", "100", "2026-12-05")
        self.add("INCOME", "100", "2027-01-05")
        self.assertEqual(self.client.get(self.url, {"month": "2026-12"}).data["count"], 1)

    def test_bad_month(self):
        for value in ["2026-13", "abc", "2026"]:
            self.assertEqual(self.summary(value).status_code, 400)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.summary("2026-12").status_code, 403)


class ExportTests(APITestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("oila"))
        Transaction.objects.create(transaction_type="INCOME", amount="1500000.50",
                                   description="Oylik", date="2026-12-05")
        Transaction.objects.create(transaction_type="EXPENSE", amount="200",
                                   description="=1+1", date="2027-01-02")

    def test_month_export(self):
        response = self.client.get(reverse("finance:export"), {"month": "2026-12"})
        text = response.content.decode("utf-8-sig")
        self.assertIn("Sana;Turi;Summa;Izoh", text)
        self.assertIn("05.12.2026;Kirim;1500000,50;Oylik", text)
        self.assertNotIn("2027", text)

    def test_all_and_formula_is_neutralised(self):
        text = self.client.get(reverse("finance:export")).content.decode("utf-8-sig")
        self.assertIn("02.01.2027;Chiqim;200,00;'=1+1", text)

    def test_bad_month_and_login(self):
        self.assertEqual(self.client.get(reverse("finance:export"), {"month": "x"}).status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("finance:export")).status_code, 302)
