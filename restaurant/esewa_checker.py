import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def check_esewa_connectivity():
    """
    Check if eSewa UAT environment is accessible
    Returns True if accessible, False otherwise
    """
    try:
        # Try to access eSewa UAT main page
        response = requests.get(
            'https://uat.esewa.com.np/epay/main',
            timeout=5,
            allow_redirects=True
        )
        
        # If we get any response (even error pages), eSewa is accessible
        if response.status_code in [200, 302, 400, 404, 500]:
            logger.info("eSewa UAT environment is accessible")
            return True
        else:
            logger.warning(f"eSewa UAT returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        logger.warning("eSewa UAT environment is not accessible - Connection Error")
        return False
    except requests.exceptions.Timeout:
        logger.warning("eSewa UAT environment is not accessible - Timeout")
        return False
    except requests.exceptions.RequestException as e:
        logger.warning(f"eSewa UAT environment check failed: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error checking eSewa connectivity: {str(e)}")
        return False


def get_payment_mode():
    """
    Determine which payment mode to use based on settings and connectivity
    Returns 'real' for real eSewa, 'mock' for mock payment
    """
    # Check settings first
    if getattr(settings, 'ESEWA_USE_MOCK_PAYMENT', True):
        return 'mock'
    
    # If auto-fallback is enabled, check connectivity
    if getattr(settings, 'ESEWA_AUTO_FALLBACK', True):
        if check_esewa_connectivity():
            return 'real'
        else:
            logger.info("Auto-falling back to mock payment due to eSewa unavailability")
            return 'mock'
    
    # Default to real eSewa if no fallback
    return 'real'


def should_use_mock_payment():
    """
    Simple helper to determine if mock payment should be used
    Returns True if mock payment should be used, False for real eSewa
    """
    return get_payment_mode() == 'mock'