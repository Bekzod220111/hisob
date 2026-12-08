"""Django's password rules with Uzbek messages (its own translation is incomplete)."""
from django.contrib.auth import password_validation as pv
from django.core.exceptions import ValidationError


class UzbekMessage:
    message = ""

    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError as error:
            raise ValidationError(self.message, code=error.code)


class SimilarityValidator(UzbekMessage, pv.UserAttributeSimilarityValidator):
    message = "Parol foydalanuvchi nomiga juda o'xshash."


class LengthValidator(UzbekMessage, pv.MinimumLengthValidator):
    message = "Parol kamida 8 ta belgidan iborat bo'lsin."


class CommonValidator(UzbekMessage, pv.CommonPasswordValidator):
    message = "Bu parol juda oddiy, boshqasini tanlang."


class NumericValidator(UzbekMessage, pv.NumericPasswordValidator):
    message = "Parol faqat raqamlardan iborat bo'lmasin."
