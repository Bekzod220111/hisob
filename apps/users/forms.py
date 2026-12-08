from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class RegisterForm(UserCreationForm):
    """UserCreationForm checks both passwords match and stores only a hash."""

    family_name = forms.CharField(max_length=100, label="Oila nomi")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "family_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        username = self.fields["username"]
        username.label = "Foydalanuvchi nomi"
        username.help_text = "Bo'sh joysiz, masalan: karimovlar"
        username.error_messages.update(
            invalid="Faqat harf, raqam va @ . + - _ belgilari mumkin.",
            unique="Bu nom band.",
        )
        self.fields["password1"].label = "Parol"
        self.fields["password1"].help_text = "Kamida 8 ta belgi, faqat raqam bo'lmasin."
        self.fields["password2"].label = "Parolni takrorlang"
        self.fields["password2"].help_text = ""
        self.order_fields(["username", "password1", "password2", "family_name"])


class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Foydalanuvchi nomi yoki parol noto'g'ri.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Foydalanuvchi nomi"
        self.fields["password"].label = "Parol"
