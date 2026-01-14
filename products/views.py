import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Category, Order, OrderItem


# -------------------------
# PRODUCT LIST
# -------------------------
def product_list(request):
    category_id = request.GET.get('category')

    products = Product.objects.all()
    categories = Category.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, "products/product_list.html", {
        'products': products,
        'categories': categories
    })


# -------------------------
# PRODUCT DETAIL + AI RECOMMENDATION
# -------------------------
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # User handling for AI
    if request.user.is_authenticated:
        user_id = request.user.id
    else:
        user_id = 1  # fallback user for AI testing

    recommended_products = []

    try:
        print("Calling AI API...")
        response = requests.get(
            settings.AI_RECOMMENDATION_URL,
            params={
                'user_id': user_id,
                'product_id': product_id
            },
            headers={
                'X-API-KEY': settings.AI_API_KEY
            },
            timeout=3
        )

        print("AI status:", response.status_code)
        print("AI response:", response.text)

        if response.status_code == 200:
            data = response.json()
            recommended_ids = data.get('recommended_products', [])

            recommended_products = Product.objects.filter(
                id__in=recommended_ids
            ).exclude(id=product_id)

            print("DB products found:", recommended_products.count())

    except Exception as e:
        print("AI API error:", e)

    return render(request, 'products/product_detail.html', {
        'product': product,
        'recommended_products': recommended_products
    })


# -------------------------
# ADD TO CART
# -------------------------
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session['cart'] = cart
    return redirect('product_list')


# -------------------------
# CART VIEW (SAFE VERSION)
# -------------------------
def cart_view(request):
    cart = request.session.get('cart', {})

    # ✅ SAFETY FIX: allow only numeric product IDs
    valid_ids = [int(k) for k in cart.keys() if str(k).isdigit()]
    products = Product.objects.filter(id__in=valid_ids)

    cart_items = []
    total = 0

    for product in products:
        quantity = cart.get(str(product.id), -1)
        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

    return render(request, 'products/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# -------------------------
# INCREASE QUANTITY
# -------------------------
def increase_quantity(request, product_id):
    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1

    request.session['cart'] = cart
    return redirect('cart')


# -------------------------
# DECREASE QUANTITY
# -------------------------
def decrease_quantity(request, product_id):
    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] -= 1
        if cart[product_id] <= 0:
            del cart[product_id]

    request.session['cart'] = cart
    return redirect('cart')


# -------------------------
# REMOVE FROM CART
# -------------------------
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart
    return redirect('cart')


# -------------------------
# CHECKOUT
# -------------------------
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('product_list')

    valid_ids = [int(k) for k in cart.keys() if str(k).isdigit()]
    products = Product.objects.filter(id__in=valid_ids)

    total = 0

    if request.method == "POST":
        order = Order.objects.create(total_price=0)

        for product in products:
            quantity = cart.get(str(product.id), 0)
            subtotal = product.price * quantity
            total += subtotal

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

        order.total_price = total
        order.save()

        # Clear cart after successful order
        request.session['cart'] = {}
        return redirect('order_success', order_id=order.id)

    cart_items = []
    for product in products:
        quantity = cart.get(str(product.id), 0)
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': product.price * quantity
        })

    return render(request, 'products/checkout.html', {
        'cart_items': cart_items,
        'total': sum(item['subtotal'] for item in cart_items)
    })


# -------------------------
# ORDER SUCCESS
# -------------------------
def order_success(request, order_id):
    return render(request, 'products/order_success.html', {
        'order_id': order_id
    })
