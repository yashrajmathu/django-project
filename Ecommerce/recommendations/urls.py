from django.urls import path
from .views import product_list, update_cart, add_to_cart, view_cart, remove_from_cart, checkout, order_confirmation
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('products/', product_list, name='product_list'),
    path('cart/', view_cart, name='cart_view'),
    path('cart/update/', update_cart, name='update_cart'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('order/confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('orders/history/', views.order_history, name='order_history'),
    path('order/<int:order_id>/invoice/', views.generate_invoice, name='generate_invoice'),
    path('my-orders/', views.my_orders_view, name='my_orders'),
    path('order/<int:pk>/', views.order_detail_view, name='order_detail'),  # ✅ this one is needed
    path('order/success/', views.order_success, name='order_success'),
    path('create-order/', views.create_order, name='create_order'),
    path('place-order/', views.place_order, name='place_order'),
    path('accounts/password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('accounts/password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('accounts/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('accounts/reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    path('submit_review/', views.submit_review, name='submit_review'),
    path('feedback/submit/', views.submit_feedback, name='submit_feedback'),
    path('bill/<int:order_id>/', views.generate_bill, name='generate_bill'),
    path('chatbot/', views.chatbot_page, name='chatbot'),
    path('chatbot-response/', views.chatbot_response, name='chatbot_response'),





]




