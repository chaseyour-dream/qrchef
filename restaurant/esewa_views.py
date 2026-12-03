from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
import json
import logging

from .models import RoomOrder
from .esewa_utils import create_esewa_payment, verify_esewa_payment, ESewaPayment

logger = logging.getLogger(__name__)


def initiate_esewa_payment(request, order_id):
    """Initiate eSewa payment for an order"""
    try:
        order = get_object_or_404(RoomOrder, id=order_id)
        
        # Check if order is already paid
        if order.is_paid:
            messages.error(request, 'This order has already been paid.')
            return redirect('menu')
        
        # Get total amount
        total_amount = order.get_grand_total()
        
        if total_amount <= 0:
            messages.error(request, 'Invalid order amount.')
            return redirect('menu')
        
        # Create eSewa payment
        total_amount = order.get_grand_total()
        form_data, product_id = create_esewa_payment(
            order_id=order.id,
            amount=total_amount,
            product_name=f"Food Order - Room {order.room_number}"
        )
        
        # Update order with eSewa details
        order.payment_method = 'eSewa'
        order.esewa_transaction_id = product_id
        order.esewa_payment_status = 'pending'
        order.save()
        
        # Get eSewa payment URL
        esewa = ESewaPayment()
        payment_url = esewa.get_payment_url()
        
        context = {
            'form_data': form_data,
            'payment_url': payment_url,
            'order': order,
            'total_amount': total_amount
        }
        
        return render(request, 'esewa_payment.html', context)
        
    except Exception as e:
        logger.error(f"Error initiating eSewa payment: {str(e)}")
        messages.error(request, 'Failed to initiate payment. Please try again.')
        return redirect('menu')


@csrf_exempt
def esewa_success(request):
    """Handle successful eSewa payment"""
    try:
        # Get parameters from eSewa callback
        product_id = request.GET.get('oid') or request.POST.get('oid')
        reference_id = request.GET.get('refId') or request.POST.get('refId')
        amount = request.GET.get('amt') or request.POST.get('amt')
        
        if not all([product_id, reference_id, amount]):
            messages.error(request, 'Invalid payment response from eSewa.')
            return redirect('menu')
        
        # Extract order ID from product ID (format: ORDER-{order_id})
        try:
            order_id = product_id.split('-')[1]
            order = RoomOrder.objects.get(id=order_id)
        except (IndexError, RoomOrder.DoesNotExist):
            messages.error(request, 'Order not found.')
            return redirect('menu')
        
        # Verify payment with eSewa
        verification_result = verify_esewa_payment(
            product_id=product_id,
            reference_id=reference_id,
            amount=float(amount)
        )
        
        if verification_result['status'] == 'success':
            # Update order as paid
            order.is_paid = True
            order.payment_time = timezone.now()
            order.esewa_payment_status = 'success'
            order.esewa_reference_id = reference_id
            order.status = 'confirmed'
            order.save()
            
            messages.success(request, f'Payment successful! Your order for Room {order.room_number} has been confirmed.')
            
            context = {
                'order': order,
                'product_id': product_id,
                'reference_id': reference_id,
                'success': True
            }
            return render(request, 'payment_result.html', context)
            
        else:
            # Payment verification failed
            order.esewa_payment_status = 'failed'
            order.save()
            
            messages.error(request, f'Payment verification failed: {verification_result.get("message", "Unknown error")}')
            
            context = {
                'order': order,
                'error_message': verification_result.get('message', 'Payment verification failed'),
                'success': False
            }
            return render(request, 'payment_result.html', context)
            
    except Exception as e:
        logger.error(f"Error processing eSewa success callback: {str(e)}")
        messages.error(request, 'An error occurred while processing your payment.')
        return redirect('menu')


@csrf_exempt
def esewa_failure(request):
    """Handle failed eSewa payment"""
    try:
        # Get parameters from eSewa callback
        product_id = request.GET.get('oid') or request.POST.get('oid')
        
        if product_id:
            try:
                order_id = product_id.split('-')[1]
                order = RoomOrder.objects.get(id=order_id)
                order.esewa_payment_status = 'failed'
                order.save()
            except (IndexError, RoomOrder.DoesNotExist):
                pass
        
        messages.error(request, 'Payment was cancelled or failed. Please try again.')
        
        context = {
            'success': False,
            'error_message': 'Payment was cancelled or failed'
        }
        return render(request, 'payment_result.html', context)
        
    except Exception as e:
        logger.error(f"Error processing eSewa failure callback: {str(e)}")
        messages.error(request, 'Payment failed.')
        return redirect('menu')


@require_http_methods(["POST"])
@csrf_exempt
def create_esewa_order(request):
    """Create order and initiate eSewa payment via AJAX"""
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
        
        # Import here to avoid circular imports
        from .models import RoomCategory, Food, RoomOrderItem
        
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
        
        # Create eSewa payment
        total_amount = room_order.get_grand_total()
        form_data, product_id = create_esewa_payment(
            order_id=room_order.id,
            amount=total_amount,
            product_name=f"Food Order - Room {room_order.room_number}"
        )
        
        # Update order with eSewa details
        room_order.payment_method = 'eSewa'
        room_order.esewa_transaction_id = product_id
        room_order.esewa_payment_status = 'pending'
        room_order.save()
        
        # Get eSewa payment URL
        esewa = ESewaPayment()
        payment_url = esewa.get_payment_url()
        
        return JsonResponse({
            "success": True,
            "message": "Order created successfully",
            "order_id": room_order.id,
            "payment_url": payment_url,
            "form_data": form_data,
            "total_amount": float(total_amount)
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            "success": False, 
            "error": "Invalid JSON data"
        }, status=400)
    except Exception as e:
        logger.error(f"Error creating eSewa order: {str(e)}")
        return JsonResponse({
            "success": False, 
            "error": str(e)
        }, status=400)