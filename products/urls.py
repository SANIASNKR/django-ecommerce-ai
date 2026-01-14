from django.urls import path
from .views import (
    product_list,
    product_detail,
    add_to_cart,
    cart_view,
    increase_quantity,
    decrease_quantity,
    remove_from_cart,
    checkout,
    order_success
)

urlpatterns = [
    path('', product_list, name='home'),
    path('products/', product_list, name='product_list'),

    # ✅ Product Detail (ONLY ONE)
    path('products/<int:product_id>/', product_detail, name='product_detail'),

    # Cart
    path('add-to-cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart_view, name='cart'),
    path('cart/increase/<int:product_id>/', increase_quantity, name='increase_quantity'),
    path('cart/decrease/<int:product_id>/', decrease_quantity, name='decrease_quantity'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='remove_from_cart'),

    # Checkout
    path('checkout/', checkout, name='checkout'),
    path('order-success/<int:order_id>/', order_success, name='order_success'),
]
