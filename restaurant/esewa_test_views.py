from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
import json
import logging

from .esewa_utils import test_esewa_connectivity, create_test_esewa_payment, ESewaPayment

logger = logging.getLogger(__name__)


def esewa_api_test_dashboard(request):
    """eSewa API Testing Dashboard"""
    
    # Test connectivity
    connectivity_result = test_esewa_connectivity()
    
    # Get current configuration
    config = {
        'merchant_id': settings.ESEWA_MERCHANT_ID,
        'payment_url': settings.ESEWA_PAYMENT_URL,
        'verify_url': settings.ESEWA_VERIFY_URL,
        'success_url': settings.ESEWA_SUCCESS_URL,
        'failure_url': settings.ESEWA_FAILURE_URL,
        'use_mock': getattr(settings, 'ESEWA_USE_MOCK_PAYMENT', False),
        'auto_fallback': getattr(settings, 'ESEWA_AUTO_FALLBACK', False)
    }
    
    # Create test payment data
    test_payment_data, test_transaction_id = create_test_esewa_payment(100)
    
    context = {
        'connectivity': connectivity_result,
        'config': config,
        'test_payment_data': test_payment_data,
        'test_transaction_id': test_transaction_id,
        'official_test_credentials': {
            'esewa_id': '9806800001/2/3/4/5',
            'password': 'Nepal@123',
            'mpin': '1122',
            'token': '123456'
        }
    }
    
    return render(request, 'esewa_api_test.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def test_esewa_signature(request):
    """Test eSewa signature generation"""
    try:
        data = json.loads(request.body)
        amount = float(data.get('amount', 100))
        
        esewa = ESewaPayment()
        
        # Test new format
        form_data, transaction_id = esewa.create_payment_form_data('TEST-001', amount)
        
        # Test signature generation
        test_message = f"total_amount={amount},transaction_uuid={transaction_id},product_code={esewa.merchant_id}"
        signature = esewa.generate_signature(test_message)
        
        return JsonResponse({
            'success': True,
            'form_data': form_data,
            'transaction_id': transaction_id,
            'signature': signature,
            'test_message': test_message,
            'method': 'new_format' if signature else 'legacy_fallback'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@csrf_exempt
@require_http_methods(["POST"])
def test_esewa_connectivity_ajax(request):
    """Test eSewa connectivity via AJAX"""
    try:
        result = test_esewa_connectivity()
        return JsonResponse(result)
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        })


def esewa_integration_guide(request):
    """eSewa Integration Testing Guide"""
    
    # Official documentation points
    integration_steps = [
        {
            'step': 1,
            'title': 'Test Connectivity',
            'description': 'Verify eSewa UAT environment is accessible',
            'action': 'Click "Test Connectivity" button',
            'expected': 'Status: success, eSewa is accessible'
        },
        {
            'step': 2,
            'title': 'Test Signature Generation',
            'description': 'Verify HMAC signature generation works',
            'action': 'Click "Test Signature" button',
            'expected': 'Valid base64 signature generated'
        },
        {
            'step': 3,
            'title': 'Create Test Payment',
            'description': 'Generate test payment form data',
            'action': 'Use test payment data provided',
            'expected': 'Form data with signature or legacy format'
        },
        {
            'step': 4,
            'title': 'Test Payment Flow',
            'description': 'Complete payment using test credentials',
            'action': 'Submit payment form to eSewa',
            'expected': 'Redirect to eSewa with test credentials'
        },
        {
            'step': 5,
            'title': 'Verify Payment',
            'description': 'Verify payment response from eSewa',
            'action': 'Check success/failure callback',
            'expected': 'Payment verification success'
        }
    ]
    
    # Common issues and solutions
    troubleshooting = [
        {
            'issue': 'eSewa UAT not accessible',
            'solution': 'Enable mock payment fallback in settings',
            'setting': 'ESEWA_USE_MOCK_PAYMENT = True'
        },
        {
            'issue': 'Signature generation fails',
            'solution': 'System will fallback to legacy format automatically',
            'setting': 'Check secret key format'
        },
        {
            'issue': 'Payment verification fails',
            'solution': 'Check merchant ID and transaction format',
            'setting': 'Verify ESEWA_MERCHANT_ID = "EPAYTEST"'
        },
        {
            'issue': 'Callback URLs not working',
            'solution': 'Update success/failure URLs in settings',
            'setting': 'Check ESEWA_SUCCESS_URL and ESEWA_FAILURE_URL'
        }
    ]
    
    context = {
        'integration_steps': integration_steps,
        'troubleshooting': troubleshooting,
        'current_config': {
            'merchant_id': settings.ESEWA_MERCHANT_ID,
            'payment_url': settings.ESEWA_PAYMENT_URL,
            'use_mock': getattr(settings, 'ESEWA_USE_MOCK_PAYMENT', False)
        }
    }
    
    return render(request, 'esewa_integration_guide.html', context)