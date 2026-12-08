from django.test import TestCase
from django.urls import reverse

from .models import User

DATA = {
    "username": "oila",
    "password1": "Kuchli-parol-2026",
    "password2": "Kuchli-parol-2026",
    "family_name": "Karimovlar",
}


class AuthTests(TestCase):
    def register(self, **changes):
        return self.client.post(reverse("users:register"), {**DATA, **changes})

    def test_register_hashes_password(self):
        self.assertRedirects(self.register(), reverse("users:login"))
        user = User.objects.get()
        self.assertEqual(user.family_name, "Karimovlar")
        self.assertNotEqual(user.password, DATA["password1"])
        self.assertTrue(user.check_password(DATA["password1"]))

    def test_passwords_must_match(self):
        self.assertEqual(self.register(password2="boshqa-parol-1").status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_only_one_family_account(self):
        self.register()
        self.register(username="ikkinchi")
        self.assertEqual(User.objects.count(), 1)

    def test_admin_does_not_block_registration(self):
        User.objects.create_superuser("admin", password="Admin-parol-2026")
        self.register()
        self.assertTrue(User.family_account_exists())

    def test_login_and_logout(self):
        self.register()
        response = self.client.post(
            reverse("users:login"),
            {"username": "oila", "password": DATA["password1"]},
        )
        self.assertRedirects(response, reverse("finance:dashboard"))
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, reverse("users:login"))
        response = self.client.get(reverse("finance:dashboard"))
        self.assertEqual(response.status_code, 302)
