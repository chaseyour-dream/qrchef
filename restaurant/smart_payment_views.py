from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
import json
import logging

from .models import RoomOrder, RoomCategory, Food, RoomOrderItem
from .esewa_checker import should_use_mock_payment, get_payment_mode
from .esewa_views import create_esewa_order
from .mock_payment_views import create_mock_esewa_order

logger = logging.getLogger(__name__)


@csrf_exempt
def smart_esewa_order(request):
    """
    Smart eSewa order creation that automatically chooses between real and mock payment
    """
    try:
        # Determine payment mode
        payment_mode = get_payment_mode()
        
        logger.info(f"Smart payment mode determined: {payment_mode}")
        
        if payment_mode == 'mock':
            # Use mock payment
            return create_mock_esewa_order(request)
        else:
            # Try real eSewa first
            try:
                return create_esewa_order(request)
            except Exception as e:
                logger.warning(f"Real eSewa failed, falling back to mock: {str(e)}")
                # Fallback to mock payment
                return create_mock_esewa_order(request)
                
    except Exception as e:
        logger.error(f"Error in smart eSewa order: {str(e)}")
        return JsonResponse({
            "success": False, 
            "error": "Payment system error. Please try again or use cash payment."
        }, status=500)


def payment_status_view(request):
    """
    View to show current payment system status
    """
    payment_mode = get_payment_mode()
    
    context = {
        'payment_mode': payment_mode,
        'esewa_accessible': payment_mode == 'real',
        'using_mock': payment_mode == 'mock',
        'auto_fallback': getattr(settings, 'ESEWA_AUTO_FALLBACK', True)
    }
    
    return render(request, 'payment_status.html', context)