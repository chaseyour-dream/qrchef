import hashlib
import hmac
import base64
import requests
from django.conf import settings
from django.urls import reverse
import uuid
import time


class ESewaPayment:
    def __init__(self):
        self.merchant_id = settings.ESEWA_MERCHANT_ID
        self.secret_key = settings.ESEWA_SECRET_KEY
        self.payment_url = settings.ESEWA_PAYMENT_URL
        self.verify_url = settings.ESEWA_VERIFY_URL
        self.success_url = settings.ESEWA_SUCCESS_URL
        self.failure_url = settings.ESEWA_FAILURE_URL

    def generate_signature(self, message):
        """Generate HMAC signature for eSewa payment (new API format)"""
        try:
            # Convert secret key and message to bytes
            key = self.secret_key.encode('utf-8')
            message = message.encode('utf-8')
            
            # Generate HMAC-SHA256 signature
            signature = hmac.new(key, message, hashlib.sha256).digest()
            
            # Encode to base64
            return base64.b64encode(signature).decode('utf-8')
        except Exception as e:
            print(f"Error generating signature: {e}")
            return None

    def create_payment_form_data(self, order_id, amount, product_name="Food Order"):
        """Create form data for eSewa payment using new signature-based method"""
        
        # Generate unique transaction UUID
        transaction_uuid = f"{int(time.time())}-{order_id}"
        
        # Calculate amounts (following official docs format)
        amount = float(amount)
        tax_amount = 0.0
        product_service_charge = 0.0
        product_delivery_charge = 0.0
        total_amount = amount + tax_amount + product_service_charge + product_delivery_charge
        
        # Create signed field names (order matters!)
        signed_field_names = "total_amount,transaction_uuid,product_code"
        
        # Create message for signature
        message = f"total_amount={total_amount},transaction_uuid={transaction_uuid},product_code={self.merchant_id}"
        
        # Generate signature
        signature = self.generate_signature(message)
        
        if not signature:
            # Fallback to old method if signature generation fails
            return self.create_legacy_payment_form_data(order_id, amount, product_name)
        
        # New eSewa API format (based on official docs)
        form_data = {
            'amount': str(amount),
            'tax_amount': str(tax_amount),
            'product_service_charge': str(product_service_charge),
            'product_delivery_charge': str(product_delivery_charge),
            'product_code': self.merchant_id,
            'total_amount': str(total_amount),
            'transaction_uuid': transaction_uuid,
            'success_url': self.success_url,
            'failure_url': self.failure_url,
            'signed_field_names': signed_field_names,
            'signature': signature
        }
        
        return form_data, transaction_uuid

    def create_legacy_payment_form_data(self, order_id, amount, product_name="Food Order"):
        """Create form data for eSewa payment using legacy method (fallback)"""
        
        # Legacy eSewa format (your current working method)
        form_data = {
            'tAmt': str(amount),  # Total amount
            'amt': str(amount),   # Amount (same as total for simple case)
            'txAmt': '0',         # Tax amount
            'psc': '0',           # Service charge
            'pdc': '0',           # Delivery charge
            'scd': self.merchant_id,  # Service code (merchant ID)
            'pid': f'ORDER-{order_id}',  # Product ID
            'su': self.success_url,      # Success URL
            'fu': self.failure_url,      # Failure URL
        }
        
        return form_data, f'ORDER-{order_id}'

    def verify_payment(self, product_id, reference_id, amount):
        """Verify payment with eSewa - enhanced for new API"""
        try:
            # Try new API format first
            if self.is_new_format_transaction(product_id):
                return self.verify_new_format_payment(product_id, reference_id, amount)
            else:
                return self.verify_legacy_payment(product_id, reference_id, amount)
                
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Unexpected error during verification: {str(e)}'
            }

    def is_new_format_transaction(self, product_id):
        """Check if transaction uses new format (timestamp-based UUID)"""
        return '-' in product_id and not product_id.startswith('ORDER-')

    def verify_new_format_payment(self, transaction_uuid, reference_id, amount):
        """Verify payment using new eSewa API format"""
        try:
            # For new format, we use transaction status check
            # This would be the actual API call in production
            verification_data = {
                'product_code': self.merchant_id,
                'transaction_uuid': transaction_uuid,
                'total_amount': str(amount)
            }
            
            # Make verification request to eSewa
            response = requests.post(self.verify_url, data=verification_data, timeout=30)
            
            if response.status_code == 200:
                response_text = response.text.strip()
                
                # eSewa returns "Success" for successful verification
                if 'Success' in response_text or response_text == 'Success':
                    return {
                        'status': 'success',
                        'message': 'Payment verified successfully',
                        'transaction_uuid': transaction_uuid,
                        'reference_id': reference_id
                    }
                else:
                    return {
                        'status': 'failed',
                        'message': 'Payment verification failed',
                        'response': response_text
                    }
            else:
                return {
                    'status': 'error',
                    'message': f'Verification request failed with status {response.status_code}',
                    'response': response.text
                }
                
        except requests.RequestException as e:
            return {
                'status': 'error',
                'message': f'Network error during verification: {str(e)}'
            }

    def verify_legacy_payment(self, product_id, reference_id, amount):
        """Verify payment using legacy eSewa API format"""
        try:
            # Legacy verification method (your current working method)
            verification_data = {
                'amt': str(amount),
                'rid': reference_id,
                'pid': product_id,
                'scd': self.merchant_id
            }
            
            # Make verification request to eSewa
            response = requests.post(self.verify_url, data=verification_data, timeout=30)
            
            if response.status_code == 200:
                response_text = response.text.strip()
                
                # eSewa returns "Success" for successful verification
                if 'Success' in response_text or response_text == 'Success':
                    return {
                        'status': 'success',
                        'message': 'Payment verified successfully',
                        'product_id': product_id,
                        'reference_id': reference_id
                    }
                else:
                    return {
                        'status': 'failed',
                        'message': 'Payment verification failed',
                        'response': response_text
                    }
            else:
                return {
                    'status': 'error',
                    'message': f'Verification request failed with status {response.status_code}',
                    'response': response.text
                }
                
        except requests.RequestException as e:
            return {
                'status': 'error',
                'message': f'Network error during verification: {str(e)}'
            }

    def get_payment_url(self):
        """Get eSewa payment gateway URL"""
        return self.payment_url

    def test_connectivity(self):
        """Test eSewa connectivity and API availability"""
        try:
            # Test basic connectivity to eSewa
            response = requests.get(self.payment_url, timeout=10)
            
            if response.status_code == 200:
                return {
                    'status': 'success',
                    'message': 'eSewa is accessible',
                    'url': self.payment_url,
                    'response_code': response.status_code
                }
            else:
                return {
                    'status': 'warning',
                    'message': f'eSewa responded with status {response.status_code}',
                    'url': self.payment_url,
                    'response_code': response.status_code
                }
                
        except requests.RequestException as e:
            return {
                'status': 'error',
                'message': f'Cannot connect to eSewa: {str(e)}',
                'url': self.payment_url
            }

    def create_test_payment(self, test_amount=100):
        """Create a test payment for API testing"""
        test_order_id = f"TEST-{int(time.time())}"
        return self.create_payment_form_data(test_order_id, test_amount, "Test Payment")


# Utility function to create eSewa payment
def create_esewa_payment(order_id, amount, product_name="Food Order"):
    """Create eSewa payment and return form data"""
    esewa = ESewaPayment()
    return esewa.create_payment_form_data(order_id, amount, product_name)


# Utility function to verify eSewa payment
def verify_esewa_payment(product_id, reference_id, amount):
    """Verify eSewa payment"""
    esewa = ESewaPayment()
    return esewa.verify_payment(product_id, reference_id, amount)


# Utility function to test eSewa connectivity
def test_esewa_connectivity():
    """Test eSewa API connectivity"""
    esewa = ESewaPayment()
    return esewa.test_connectivity()


# Utility function to create test payment
def create_test_esewa_payment(amount=100):
    """Create test eSewa payment for API testing"""
    esewa = ESewaPayment()
    return esewa.create_test_payment(amount)