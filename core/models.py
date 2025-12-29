import uuid
from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Extended User model to distinguish between internal and public users"""

    USER_TYPES = [
        ("internal", "Internal User"),
        ("public", "Public User"),
    ]

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPES,
        default="public",
        help_text="Type of user: internal (backoffice) or public (external API)",
    )

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def is_internal_user(self) -> bool:
        """Check if user is an internal user"""
        return self.user_type == "internal"

    def is_public_user(self) -> bool:
        """Check if user is a public user"""
        return self.user_type == "public"


class Operation(models.Model):
    operation_id = models.CharField(
        max_length=50,
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the operation",
    )
    type = models.CharField(
        max_length=100, help_text="Type of carbon-generating activity"
    )
    amount = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Amount of the activity (must be greater than 0)",
    )
    carbon_score = models.FloatField(help_text="Calculated carbon footprint score")
    user_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Email of the user (optional for backoffice, required for public API)",
    )
    created_at = models.DateTimeField(
        auto_now_add=True, help_text="Timestamp when the operation was created"
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Operation"
        verbose_name_plural = "Operations"

    def __str__(self):
        return f"{self.operation_id} - {self.type} ({self.amount})"

    def save(self, *args, **kwargs):
        # Ensure operation_id is always a string
        if not isinstance(self.operation_id, str):
            self.operation_id = str(self.operation_id)
        super().save(*args, **kwargs)
