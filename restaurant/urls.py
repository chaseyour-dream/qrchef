from django.urls import path
from django.shortcuts import render
from .views import index, signup_page, login_page, menu_view, add_to_cart, view_cart, remove_from_cart, confirm_order, aboutus, room,update_cart,get_cart, analytics_view, generate_sales_report_pdf, password_reset_request, password_reset_otp_verify, password_reset_confirm, signup_otp_verify
from django.conf import settings
from django.conf.urls.static import static
from . import views
from django.contrib.auth import views as auth_views
from .esewa_views import initiate_esewa_payment, esewa_success, esewa_failure, create_esewa_order
from .mock_payment_views import mock_esewa_payment, mock_esewa_success, create_mock_esewa_order
from .smart_payment_views import smart_esewa_order, payment_status_view
from .esewa_test_views import esewa_api_test_dashboard, esewa_integration_guide, test_esewa_signature, test_esewa_connectivity_ajax



# Define your URL patterns first
urlpatterns = [
    path('', index, name='index'),
    path('signup/', signup_page, name='signup'),
    path('login/', login_page, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('menu/', menu_view, name='menu'),
    path('cart/add/<int:food_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', view_cart, name='view_cart'),
    path('remove-cart-item/', remove_from_cart, name='remove_cart_item'),
    path('confirm-order/', confirm_order, name='confirm_order'),
    path('aboutus/', aboutus, name='aboutus'),
    path('room/', room, name='room'),
    path('update-cart/',update_cart, name='update_cart'),
    path('get_cart/',get_cart, name='get_cart'),
    path('api/website-visits/', views.website_visits, name='website_visits'),
    path('api/get-category-by-room-number/', views.get_category_by_room_number, name='get_category_by_room_number'),
    path('menu/access/<str:token>/', views.room_access, name='room_access'),
    # Password Reset URLs
    path('password_reset/', password_reset_request, name='password_reset'),
    path('password_reset/verify/', password_reset_otp_verify, name='password_reset_otp_verify'),
    path('password_reset/confirm/', password_reset_confirm, name='password_reset_confirm'),
    # Signup OTP Verification URL
    path('signup/verify-otp/', signup_otp_verify, name='signup_otp_verify'),
    
    # eSewa Payment URLs
    path('payment/esewa/initiate/<int:order_id>/', initiate_esewa_payment, name='initiate_esewa_payment'),
    path('payment/esewa/success/', esewa_success, name='esewa_success'),
    path('payment/esewa/failure/', esewa_failure, name='esewa_failure'),
    path('create-esewa-order/', create_esewa_order, name='create_esewa_order'),
    path('esewa-test/', lambda request: render(request, 'esewa_test.html'), name='esewa_test'),
    
    # eSewa API Testing URLs
    path('esewa-api-test/', esewa_api_test_dashboard, name='esewa_api_test_dashboard'),
    path('esewa-integration-guide/', esewa_integration_guide, name='esewa_integration_guide'),
    path('test-esewa-signature/', test_esewa_signature, name='test_esewa_signature'),
    path('test-esewa-connectivity-ajax/', test_esewa_connectivity_ajax, name='test_esewa_connectivity_ajax'),
    
    # Smart eSewa Payment (Auto-detects real vs mock)
    path('smart-esewa-order/', smart_esewa_order, name='smart_esewa_order'),
    path('payment-status/', payment_status_view, name='payment_status'),
    
    # Mock eSewa Payment URLs (for testing when real eSewa is down)
    path('mock-esewa-payment/<int:order_id>/', mock_esewa_payment, name='mock_esewa_payment'),
    path('mock-esewa-success/', mock_esewa_success, name='mock_esewa_success'),
    path('create-mock-esewa-order/', create_mock_esewa_order, name='create_mock_esewa_order'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
