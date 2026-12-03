from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.utils import timezone
import json
import logging

from .models import RoomOrder, RoomCategory, Food, RoomOrderItem

logger = logging.getLogger(__name__)


def mock_esewa_payment(request, order_id):
    """Mock eSewa payment for testing when real eSewa is down"""
    try:
        order = get_object_or_404(RoomOrder, id=order_id)
        
        if order.is_paid:
            messages.error(request, 'This order has already been paid.')
            return redirect('menu')
        
        total_amount = order.get_grand_total()
        
        context = {
            'order': order,
            'total_amount': total_amount,
            'mock_mode': True
        }
        
        return render(request, 'mock_esewa_payment.html', context)
        
    except Exception as e:
        logger.error(f"Error in mock eSewa payment: {str(e)}")
        messages.error(request, 'Failed to initiate payment. Please try again.')
        return redirect('menu')


@csrf_exempt
def mock_esewa_success(request):
    """Handle mock eSewa payment success"""
    try:
        order_id = request.GET.get('order_id') or request.POST.get('order_id')
        
        if not order_id:
            messages.error(request, 'Invalid payment response.')
            return redirect('menu')
        
        try:
            order = RoomOrder.objects.get(id=order_id)
        except RoomOrder.DoesNotExist:
            messages.error(request, 'Order not found.')
            return redirect('menu')
        
        # Simulate successful payment
        order.is_paid = True
        order.payment_time = timezone.now()
        order.payment_method = 'eSewa'
        order.esewa_payment_status = 'success'
        order.esewa_reference_id = f'MOCK-REF-{order_id}-{timezone.now().strftime("%Y%m%d%H%M%S")}'
        order.esewa_transaction_id = f'MOCK-TXN-{order_id}'
        order.status = 'confirmed'
        order.save()
        
        messages.success(request, f'Mock payment successful! Your order for Room {order.room_number} has been confirmed.')
        
        context = {
            'order': order,
            'product_id': f'MOCK-TXN-{order_id}',
            'reference_id': order.esewa_reference_id,
            'success': True,
            'mock_mode': True
        }
        return render(request, 'payment_result.html', context)
        
    except Exception as e:
        logger.error(f"Error processing mock eSewa success: {str(e)}")
        messages.error(request, 'An error occurred while processing your payment.')
        return redirect('menu')


@csrf_exempt
def create_mock_esewa_order(request):
    """Create order and initiate mock eSewa payment via AJAX"""
    try:
        # Check if room_no is in session (from QR code scan)
        room_no_session = request.session.get('room_no')
        if not room_no_session:
            return JsonResponse({
                "success": False, 
                "error": "Please scan the QR code in your room first."
            }, status=400)

        data = json.loads(request.body)
        room_no_data = data.get('room_no')
        items = data.get('items', [])
        
        # Validate room number matches session
        if not room_no_data or room_no_data != room_no_session:
            return JsonResponse({
                "success": False, 
                "error": "Invalid room number or session mismatch. Please rescan the QR code."
            }, status=400)

        if not items:
            return JsonResponse({
                "success": False, 
                "error": "Cart is empty"
            }, status=400)
        
        # Validate room number and get category
        room_category = None
        for category in RoomCategory.objects.all():
            if room_no_data in category.get_room_numbers_list():
                room_category = category
                break
        
        if not room_category:
            return JsonResponse({
                "success": False, 
                "error": "Invalid room number"
            }, status=400)
        
        # Create or get room order
        room_order = RoomOrder.objects.filter(
            room_number=room_no_data,
            category=room_category,
            is_active=True
        ).first()

        if not room_order:
            room_order = RoomOrder.objects.create(
                room_number=room_no_data,
                category=room_category,
                is_active=True,
                check_in=timezone.now()
            )
        
        # Add items to order
        for item in items:
            try:
                food = Food.objects.get(id=item['id'])
                order_item, created = RoomOrderItem.objects.get_or_create(
                    room_order=room_order,
                    food=food,
                    defaults={'quantity': item['quantity'], 'price': food.price}
                )
                if not created:
                    order_item.quantity += item['quantity']
                    order_item.save()
            except Food.DoesNotExist:
                return JsonResponse({
                    "success": False, 
                    "error": f"Food item {item['id']} not found"
                }, status=400)
        
        # Set up mock payment
        room_order.payment_method = 'eSewa'
        room_order.esewa_transaction_id = f'MOCK-TXN-{room_order.id}'
        room_order.esewa_payment_status = 'pending'
        room_order.save()
        
        total_amount = room_order.get_grand_total()
        
        return JsonResponse({
            "success": True,
            "message": "Order created successfully",
            "order_id": room_order.id,
            "payment_url": f"/mock-esewa-payment/{room_order.id}/",
            "total_amount": float(total_amount),
            "mock_mode": True
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            "success": False, 
            "error": "Invalid JSON data"
        }, status=400)
    except Exception as e:
        logger.error(f"Error creating mock eSewa order: {str(e)}")
        return JsonResponse({
            "success": False, 
            "error": str(e)
        }, status=400)