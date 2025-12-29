from django.core.management.base import BaseCommand
from core.models import User, Operation
from core.services.operationservice import OperationService


class Command(BaseCommand):
    help = "Create initial test data for Carbon Snapshot Console"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before creating new data",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing data...")
            User.objects.all().delete()
            Operation.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("Data cleared successfully"))

        self.stdout.write("Creating test users...")

        # Create internal users
        internal_user1 = User.objects.create_user(
            username="admin",
            email="admin@carbonsnapshot.com",
            password="admin123",
            user_type="internal",
            first_name="Admin",
            last_name="User",
        )

        internal_user2 = User.objects.create_user(
            username="internal_user",
            email="internal@carbonsnapshot.com",
            password="internal123",
            user_type="internal",
            first_name="Internal",
            last_name="User",
        )

        # Create public users
        public_user1 = User.objects.create_user(
            username="public_user1",
            email="public1@example.com",
            password="public123",
            user_type="public",
            first_name="Public",
            last_name="User 1",
        )

        public_user2 = User.objects.create_user(
            username="public_user2",
            email="public2@example.com",
            password="public123",
            user_type="public",
            first_name="Public",
            last_name="User 2",
        )

        self.stdout.write(self.style.SUCCESS("Test users created successfully"))

        # Create sample operations
        self.stdout.write("Creating sample operations...")

        operation_service = OperationService()

        # Sample operations data
        operations_data = [
            {
                "operation_type": "driving",
                "amount": 100.0,
                "user_email": "public1@example.com",
            },
            {
                "operation_type": "flying",
                "amount": 500.0,
                "user_email": "public1@example.com",
            },
            {
                "operation_type": "electricity",
                "amount": 75.0,
                "user_email": "public2@example.com",
            },
            {
                "operation_type": "driving",
                "amount": 50.0,
                "user_email": "internal@carbonsnapshot.com",
            },
            {
                "operation_type": "unknown_activity",
                "amount": 200.0,
                "user_email": None,  # Operation without email (from internal user)
            },
        ]

        for data in operations_data:
            carbon_score = operation_service.calculate_carbon_score(
                data["operation_type"], data["amount"]
            )

            operation_service.create_operation(
                operation_type=data["operation_type"],
                amount=data["amount"],
                carbon_score=carbon_score,
                user_email=data["user_email"],
            )

        self.stdout.write(self.style.SUCCESS("Sample operations created successfully"))

        # Print summary
        self.stdout.write("\n" + "=" * 50)
        self.stdout.write(self.style.SUCCESS("SEED DATA CREATED SUCCESSFULLY"))
        self.stdout.write("=" * 50)
        self.stdout.write("\nUsers created:")
        self.stdout.write("  Internal users:")
        self.stdout.write("    - admin / admin123 (admin@carbonsnapshot.com)")
        self.stdout.write(
            "    - internal_user / internal123 (internal@carbonsnapshot.com)"
        )
        self.stdout.write("  Public users:")
        self.stdout.write("    - public_user1 / public123 (public1@example.com)")
        self.stdout.write("    - public_user2 / public123 (public2@example.com)")

        self.stdout.write(f"\nOperations created: {Operation.objects.count()}")
        self.stdout.write(
            f"Total carbon score: {sum(op.carbon_score for op in Operation.objects.all()):.2f} kg CO2"
        )

        self.stdout.write("\nAPI Testing:")
        self.stdout.write(
            "  Internal API: POST /auth/login/ with internal user credentials"
        )
        self.stdout.write(
            "  Public API:   POST /public/auth/login/ with public user credentials"
        )
        self.stdout.write("=" * 50)
