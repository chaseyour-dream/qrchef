"""
Test Data Population Script for the QR Chef demo
This script creates realistic test data for demonstration and reporting purposes
"""

import os
import django
import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from restaurant.models import (
    Category, Food, RoomCategory, Room, RoomOrder, RoomOrderItem,
    DashboardStats, Profile
)

def create_food_categories_and_items():
    """Create food categories and menu items"""
    print("Creating food categories and items...")
    
    categories_data = {
        'Appetizers': [
            ('Spring Rolls', 350.00),
            ('Chicken Wings', 450.00),
            ('Garlic Bread', 250.00),
            ('Cheese Platter', 650.00),
        ],
        'Main Course': [
            ('Chicken Biryani', 550.00),
            ('Butter Chicken', 650.00),
            ('Vegetable Curry', 400.00),
            ('Grilled Fish', 750.00),
            ('Lamb Chops', 950.00),
        ],
        'Pizza': [
            ('Margherita Pizza', 650.00),
            ('Pepperoni Pizza', 750.00),
            ('BBQ Chicken Pizza', 850.00),
            ('Vegetarian Special', 700.00),
        ],
        'Beverages': [
            ('Coffee', 150.00),
            ('Tea', 100.00),
            ('Fresh Juice', 200.00),
            ('Soft Drink', 120.00),
            ('Mineral Water', 80.00),
        ],
        'Desserts': [
            ('Chocolate Cake', 350.00),
            ('Ice Cream', 250.00),
            ('Fruit Salad', 300.00),
            ('Cheesecake', 400.00),
        ],
        'Momo': [
            ('Chicken Momo (10 pcs)', 250.00),
            ('Veg Momo (10 pcs)', 200.00),
            ('Buff Momo (10 pcs)', 280.00),
            ('Fried Momo (10 pcs)', 300.00),
        ],
    }
    
    created_foods = []
    for category_name, items in categories_data.items():
        category, _ = Category.objects.get_or_create(name=category_name)
        for item_name, price in items:
            food, created = Food.objects.get_or_create(
                name=item_name,
                category=category,
                defaults={'price': Decimal(str(price))}
            )
            created_foods.append(food)
            if created:
                print(f"  ✓ Created: {item_name} - Rs. {price}")
    
    return created_foods


def create_room_categories():
    """Create room categories"""
    print("\nCreating room categories...")
    
    categories_data = [
        ('Deluxe Room', 3500.00, '101,102,103,104'),
        ('Standard Room', 2500.00, '201,202,203,204,205'),
        ('Suite Room', 5500.00, '301,302'),
        ('Family Room', 4500.00, '401,402,403'),
    ]
    
    created_categories = []
    for name, price, room_numbers in categories_data:
        category, created = RoomCategory.objects.get_or_create(
            name=name,
            defaults={
                'price_per_night': Decimal(str(price)),
                'room_numbers': room_numbers
            }
        )
        created_categories.append(category)
        if created:
            print(f"  ✓ Created: {name} - Rs. {price}/night")
    
    return created_categories


def create_rooms(room_categories):
    """Create room entries"""
    print("\nCreating rooms...")
    
    rooms_data = [
        ('Deluxe Room 101', 'Deluxe Room', '350 sq ft', '2 Adults', 'Queen Size', 'WiFi, AC, TV, Mini Bar'),
        ('Deluxe Room 102', 'Deluxe Room', '350 sq ft', '2 Adults', 'Queen Size', 'WiFi, AC, TV, Mini Bar'),
        ('Standard Room 201', 'Standard Room', '250 sq ft', '2 Adults', 'Double Bed', 'WiFi, AC, TV'),
        ('Standard Room 202', 'Standard Room', '250 sq ft', '2 Adults', 'Double Bed', 'WiFi, AC, TV'),
        ('Suite Room 301', 'Suite Room', '500 sq ft', '4 Adults', 'King Size', 'WiFi, AC, TV, Mini Bar, Jacuzzi'),
        ('Family Room 401', 'Family Room', '400 sq ft', '4 Adults', '2 Queen Beds', 'WiFi, AC, TV, Mini Fridge'),
    ]
    
    for room_name, cat_name, size, capacity, bed, services in rooms_data:
        category = next((c for c in room_categories if c.name == cat_name), None)
        if category:
            room, created = Room.objects.get_or_create(
                name=room_name,
                defaults={
                    'category': category,
                    'size': size,
                    'capacity': capacity,
                    'bed': bed,
                    'services': services,
                    'image': ''  # no photo; templates show a placeholder
                }
            )
            if created:
                print(f"  ✓ Created: {room_name}")


def create_test_users():
    """Create test users"""
    print("\nCreating test users...")
    
    users_data = [
        ('john_doe', 'john@example.com', 'John', 'Doe'),
        ('jane_smith', 'jane@example.com', 'Jane', 'Smith'),
        ('robert_wilson', 'robert@example.com', 'Robert', 'Wilson'),
    ]
    
    created_users = []
    for username, email, first_name, last_name in users_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"  ✓ Created user: {username}")
        created_users.append(user)
    
    return created_users


def create_room_orders(room_categories, foods):
    """Create realistic room orders with varying dates"""
    print("\nCreating room orders...")
    
    # Create orders for the past 3 months
    today = timezone.now()
    
    orders_data = [
        # Recent completed orders (this month)
        {
            'room_number': '101',
            'customer_name': 'Rajesh Kumar',
            'category': 'Deluxe Room',
            'check_in_days_ago': 5,
            'nights': 2,
            'status': 'completed',
            'payment_method': 'Cash',
            'is_paid': True,
            'food_orders': [
                ('Chicken Biryani', 2),
                ('Coffee', 4),
                ('Spring Rolls', 1),
            ]
        },
        {
            'room_number': '201',
            'customer_name': 'Priya Sharma',
            'category': 'Standard Room',
            'check_in_days_ago': 10,
            'nights': 3,
            'status': 'completed',
            'payment_method': 'Online Payment',
            'is_paid': True,
            'food_orders': [
                ('Vegetable Curry', 3),
                ('Tea', 6),
                ('Fruit Salad', 2),
            ]
        },
        {
            'room_number': '301',
            'customer_name': 'David Johnson',
            'category': 'Suite Room',
            'check_in_days_ago': 15,
            'nights': 4,
            'status': 'completed',
            'payment_method': 'eSewa',
            'is_paid': True,
            'food_orders': [
                ('Grilled Fish', 2),
                ('BBQ Chicken Pizza', 1),
                ('Fresh Juice', 4),
                ('Chocolate Cake', 2),
            ]
        },
        # Last month orders
        {
            'room_number': '102',
            'customer_name': 'Amit Thapa',
            'category': 'Deluxe Room',
            'check_in_days_ago': 35,
            'nights': 2,
            'status': 'completed',
            'payment_method': 'Cash',
            'is_paid': True,
            'food_orders': [
                ('Butter Chicken', 2),
                ('Chicken Momo (10 pcs)', 2),
                ('Soft Drink', 3),
            ]
        },
        {
            'room_number': '401',
            'customer_name': 'Sarah Williams',
            'category': 'Family Room',
            'check_in_days_ago': 40,
            'nights': 5,
            'status': 'completed',
            'payment_method': 'Online Payment',
            'is_paid': True,
            'food_orders': [
                ('Margherita Pizza', 3),
                ('Chicken Wings', 2),
                ('Ice Cream', 4),
                ('Mineral Water', 8),
            ]
        },
        # Two months ago
        {
            'room_number': '202',
            'customer_name': 'Krishna Bahadur',
            'category': 'Standard Room',
            'check_in_days_ago': 65,
            'nights': 1,
            'status': 'completed',
            'payment_method': 'Cash',
            'is_paid': True,
            'food_orders': [
                ('Chicken Biryani', 1),
                ('Coffee', 2),
            ]
        },
        {
            'room_number': '103',
            'customer_name': 'Lisa Anderson',
            'category': 'Deluxe Room',
            'check_in_days_ago': 70,
            'nights': 3,
            'status': 'completed',
            'payment_method': 'eSewa',
            'is_paid': True,
            'food_orders': [
                ('Lamb Chops', 2),
                ('Cheese Platter', 1),
                ('Fresh Juice', 3),
                ('Cheesecake', 2),
            ]
        },
        # Current active bookings
        {
            'room_number': '203',
            'customer_name': 'Michael Chen',
            'category': 'Standard Room',
            'check_in_days_ago': 1,
            'nights': 3,
            'status': 'confirmed',
            'payment_method': 'Online Payment',
            'is_paid': False,
            'food_orders': [
                ('Pepperoni Pizza', 1),
                ('Coffee', 2),
            ]
        },
        {
            'room_number': '104',
            'customer_name': 'Sita Devi',
            'category': 'Deluxe Room',
            'check_in_days_ago': 0,
            'nights': 2,
            'status': 'confirmed',
            'payment_method': None,
            'is_paid': False,
            'food_orders': [
                ('Veg Momo (10 pcs)', 2),
                ('Tea', 3),
            ]
        },
    ]
    
    created_orders = []
    for order_data in orders_data:
        # Find category
        category = next(
            (c for c in room_categories if c.name == order_data['category']), 
            None
        )
        
        if not category:
            continue
        
        # Calculate dates
        check_in = today - timedelta(days=order_data['check_in_days_ago'])
        
        if order_data['status'] == 'completed':
            check_out = check_in + timedelta(days=order_data['nights'])
            payment_time = check_out
        else:
            check_out = None
            payment_time = None
        
        # Create room order
        room_order = RoomOrder.objects.create(
            room_number=order_data['room_number'],
            customer_name=order_data['customer_name'],
            category=category,
            check_in=check_in,
            check_out=check_out,
            is_active=(order_data['status'] == 'confirmed'),
            is_paid=order_data['is_paid'],
            payment_time=payment_time,
            status=order_data['status'],
            payment_method=order_data['payment_method'],
        )
        
        print(f"  ✓ Created order: Room {order_data['room_number']} - {order_data['customer_name']} ({order_data['status']})")
        
        # Add food orders
        for food_name, quantity in order_data['food_orders']:
            food = next((f for f in foods if f.name == food_name), None)
            if food:
                RoomOrderItem.objects.create(
                    room_order=room_order,
                    food=food,
                    quantity=quantity,
                    price=food.price,
                    status=order_data['status']
                )
        
        created_orders.append(room_order)
    
    return created_orders


def update_dashboard_stats():
    """Update dashboard statistics"""
    print("\nUpdating dashboard statistics...")
    
    stats, created = DashboardStats.objects.get_or_create(id=1)
    stats.rooms = Room.objects.count()
    stats.happy_guests = RoomOrder.objects.filter(status='completed').count()
    stats.dishes_served = sum(
        item.quantity for item in RoomOrderItem.objects.filter(status='completed')
    )
    stats.staff_members = 15  # Example value
    stats.save()
    
    print(f"  ✓ Dashboard stats updated:")
    print(f"    - Rooms: {stats.rooms}")
    print(f"    - Happy Guests: {stats.happy_guests}")
    print(f"    - Dishes Served: {stats.dishes_served}")
    print(f"    - Staff Members: {stats.staff_members}")


def main():
    """Main function to populate all test data"""
    print("=" * 60)
    print("POPULATING TEST DATA FOR QR CHEF DEMO")
    print("=" * 60)
    
    try:
        # Create data in order
        foods = create_food_categories_and_items()
        room_categories = create_room_categories()
        create_rooms(room_categories)
        users = create_test_users()
        orders = create_room_orders(room_categories, foods)
        update_dashboard_stats()
        
        print("\n" + "=" * 60)
        print("TEST DATA POPULATION COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print(f"\nSummary:")
        print(f"  - Food items: {len(foods)}")
        print(f"  - Room categories: {len(room_categories)}")
        print(f"  - Rooms: {Room.objects.count()}")
        print(f"  - Users: {len(users)}")
        print(f"  - Room orders: {len(orders)}")
        print(f"  - Food orders: {RoomOrderItem.objects.count()}")
        print("\nYou can now view reports with this test data!")
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
