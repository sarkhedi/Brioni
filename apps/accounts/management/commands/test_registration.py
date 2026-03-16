from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.accounts.forms import RegisterForm


class Command(BaseCommand):
    help = 'Test the registration form functionality'

    def handle(self, *args, **kwargs):
        self.stdout.write("=" * 60)
        self.stdout.write("Testing Registration Form")
        self.stdout.write("=" * 60)

        # Test 1: Valid registration data
        self.stdout.write("\n1. Testing valid registration data...")
        test_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'johndoe_test@example.com',
            'password1': 'TestPass123!@#',
            'password2': 'TestPass123!@#',
        }

        form = RegisterForm(data=test_data)
        if form.is_valid():
            self.stdout.write(self.style.SUCCESS("✓ Form is valid"))
            self.stdout.write(f"  - First Name: {form.cleaned_data['first_name']}")
            self.stdout.write(f"  - Last Name: {form.cleaned_data['last_name']}")
            self.stdout.write(f"  - Email: {form.cleaned_data['email']}")
        else:
            self.stdout.write(self.style.ERROR("✗ Form has errors:"))
            for field, errors in form.errors.items():
                self.stdout.write(f"  - {field}: {', '.join(errors)}")

        # Test 2: Password mismatch
        self.stdout.write("\n2. Testing password mismatch...")
        test_data_mismatch = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'email': 'janesmith_test@example.com',
            'password1': 'TestPass123!',
            'password2': 'DifferentPass123!',
        }

        form2 = RegisterForm(data=test_data_mismatch)
        if not form2.is_valid():
            self.stdout.write(self.style.SUCCESS("✓ Form correctly rejected mismatched passwords"))
            if 'password2' in form2.errors:
                self.stdout.write(f"  - Error: {form2.errors['password2'][0]}")
        else:
            self.stdout.write(self.style.ERROR("✗ Form should have rejected mismatched passwords"))

        # Test 3: Duplicate email
        self.stdout.write("\n3. Testing duplicate email detection...")
        # First, check if a test user already exists
        if User.objects.filter(email='duplicate_test@example.com').exists():
            self.stdout.write("  - Test user already exists, cleaning up...")
            User.objects.filter(email='duplicate_test@example.com').delete()

        # Create a user
        User.objects.create_user(
            username='duplicate_test@example.com',
            email='duplicate_test@example.com',
            password='TestPass123!'
        )

        test_data_duplicate = {
            'first_name': 'Duplicate',
            'last_name': 'User',
            'email': 'duplicate_test@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
        }

        form3 = RegisterForm(data=test_data_duplicate)
        if not form3.is_valid():
            self.stdout.write(self.style.SUCCESS("✓ Form correctly rejected duplicate email"))
            if 'email' in form3.errors:
                self.stdout.write(f"  - Error: {form3.errors['email'][0]}")
        else:
            self.stdout.write(self.style.ERROR("✗ Form should have rejected duplicate email"))

        # Cleanup
        User.objects.filter(email='duplicate_test@example.com').delete()

        self.stdout.write("\n" + "=" * 60)
        self.stdout.write(self.style.SUCCESS("Registration Form Tests Complete"))
        self.stdout.write("=" * 60)
