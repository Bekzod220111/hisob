from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render

from .forms import LoginForm, RegisterForm
from .models import User


def register(request):
    if request.user.is_authenticated:
        return redirect("finance:dashboard")
    if User.family_account_exists():
        messages.info(request, "Oila hisobi allaqachon yaratilgan. Kirish qiling.")
        return redirect("users:login")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            # Someone else registered at the same moment.
            messages.error(request, "Hisob yaratilmadi. Kirib ko'ring.")
        else:
            messages.success(request, "Hisob yaratildi. Endi kirishingiz mumkin.")
        return redirect("users:login")

    return render(request, "users/register.html", {"form": form})


class FamilyLoginView(LoginView):
    authentication_form = LoginForm
    template_name = "users/login.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["can_register"] = not User.family_account_exists()
        return context
