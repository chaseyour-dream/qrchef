#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings_production')
django.setup()

from django.contrib.auth.models import User

def create_superuser():
    username = os.environ.get('ADMIN_USERNAME', 'admin')
    email = os.environ.get('ADMIN_EMAIL', 'admin@example.com')
    password = os.environ.get('ADMIN_PASSWORD')
    if not password:
        print("ADMIN_PASSWORD is not set; skipping superuser creation.")
        return
    
    if User.objects.filter(username=username).exists():
        print(f"Superuser '{username}' already exists!")
        return
    
    user = User.objects.create_superuser(
        username=username,
        email=email,
        password=password
    )
    print(f"Superuser '{username}' created successfully!")
    print(f"Username: {username}")
    print(f"Email: {email}")
    print("\nYou can now login to the admin panel at /admin/")

def load_demo_data():
    """Fill an empty database with the sample menu, rooms and orders."""
    from restaurant.models import Food
    if Food.objects.exists():
        print("Demo data already present; skipping.")
        return
    import populate_test_data
    populate_test_data.main()


if __name__ == '__main__':
    create_superuser()
    if os.environ.get('LOAD_DEMO_DATA', 'true').lower() == 'true':
        load_demo_data()