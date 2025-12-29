from rest_framework import serializers
from core.models import Operation


class OperationSerializer(serializers.ModelSerializer):
    """Serializer for Operation model"""

    class Meta:
        model = Operation
        fields = [
            "id",
            "type",
            "amount",
            "carbon_score",
            "user_email",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_amount(self, value):
        """Validate amount is greater than 0"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than 0")
        return value


class OperationCreateSerializer(serializers.Serializer):
    """Serializer for creating operations with automatic carbon_score calculation"""

    type = serializers.CharField(max_length=100)
    amount = serializers.FloatField(min_value=0.01)
    user_email = serializers.EmailField(required=False, allow_blank=True)

    def validate_amount(self, value):
        """Validate amount is greater than 0"""
        if value <= 0.01:
            raise serializers.ValidationError("Amount must be greater than 0.01")
        return value
