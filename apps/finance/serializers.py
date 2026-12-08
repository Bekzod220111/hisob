from rest_framework import serializers

from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    # Amount and type rules come from the model (validators and choices).
    class Meta:
        model = Transaction
        fields = [
            "id",
            "transaction_type",
            "amount",
            "description",
            "date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
