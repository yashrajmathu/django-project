from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string, get_template
from django.core.mail import send_mail, EmailMultiAlternatives
from xhtml2pdf import pisa
from decimal import Decimal
import json

from .models import Product, Order, Cart, Customer, OrderItem
from .forms import OrderForm
from django.contrib import messages
from .forms import ProductReviewForm




def product_list(request):
    products = Product.objects.all()
    return render(request, 'recommendations/product_list.html', {'products': products})

def submit_review(request):  # ✅ Place it here
    if request.method == 'POST':
        form = ProductReviewForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductReviewForm()
    return render(request, 'recommendations/review_form.html', {'form': form})


@csrf_exempt
def update_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = request.POST.get('quantity')

        if not product_id or not quantity:
            return JsonResponse({"error": "Missing product_id or quantity"}, status=400)

        try:
            product_id = int(product_id)
            quantity = int(quantity)
        except ValueError:
            return JsonResponse({"error": "Invalid product_id or quantity"}, status=400)

        cart = request.session.get('cart', [])
        product_found = False

        for item in cart:
            if item['id'] == product_id:
                item['quantity'] = max(1, quantity)
                product_found = True
                break

        if not product_found:
            return JsonResponse({"error": "Product not found in cart"}, status=404)

        request.session['cart'] = cart
        request.session.modified = True

        return redirect('cart_view')

    return JsonResponse({"error": "Invalid request method"}, status=405)


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', [])

    for item in cart:
        if item['id'] == product.id:
            item['quantity'] += 1
            break
    else:
        cart.append({
            'id': product.id,
            'price': float(product.price),
            'quantity': 1
        })

    request.session['cart'] = cart
    request.session.modified = True

    return redirect('cart_view')


def view_cart(request):
    cart = request.session.get('cart', [])
    total_price = sum(item.get('price', 0) * item.get('quantity', 1) for item in cart)
    return render(request, 'recommendations/cart.html', {'cart': cart, 'total_price': total_price})


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', [])
    cart = [item for item in cart if item['id'] != product_id]
    request.session['cart'] = cart
    return redirect('cart_view')


@login_required
def checkout(request):
    cart = request.session.get('cart', [])
    if not cart:
        return redirect('cart_view')

    total_price = sum(item['price'] * item['quantity'] for item in cart)
    shipping_address = "123 Main Street, Test City"

    order = Order.objects.create(
        user=request.user,
        shipping_address=shipping_address,
        total_price=total_price,
        payment_method='Cash on Delivery'
    )

    for item in cart:
        try:
            product = Product.objects.get(id=item['id'])
            quantity = item.get('quantity', 1)

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=item['price'],
                status='pending',
            )
        except Product.DoesNotExist:
            continue

    request.session['cart'] = []
    request.session.modified = True

    return redirect('order_success')


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    customer_orders = Order.objects.filter(user=order.user).exclude(id=order.id).order_by('-date')
    return render(request, 'recommendations/order_confirmation.html', {
        'order': order,
        'customer_orders': customer_orders
    })


@login_required
def order_history(request):
    customer = get_object_or_404(Customer, user=request.user)
    orders = Order.objects.filter(customer=customer).order_by('-created_at')
    return render(request, 'recommendations/order_history.html', {'orders': orders})


def generate_invoice(request, order_id):
    order = Order.objects.get(id=order_id)
    template = get_template('invoice_template.html')
    html = template.render({'order': order})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'filename="invoice_{order.id}.pdf"'
    pisa.CreatePDF(html, dest=response)
    return response


@login_required
def my_orders_view(request):
    try:
        customer = Customer.objects.get(user=request.user)
        orders = Order.objects.filter(user=request.user).order_by('-date')
    except Customer.DoesNotExist:
        orders = []

    return render(request, 'recommendations/my_orders.html', {'orders': orders})


def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    items = order.items.all()
    return render(request, 'recommendations/order_detail.html', {
        'order': order,
        'items': items,
    })


def order_success(request):
    return render(request, 'recommendations/order_success.html')


@login_required
def create_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = order.product.price * order.quantity
            order.status = 'pending'
            order.save()
            request.session['cart'] = []
            request.session.modified = True
            return redirect('order_success')
            
            
        else:
            print(form.errors) 
    else:
        form = OrderForm()

    products = Product.objects.all()  # 💥 add this line
    context = {
    'products': products,
}
    return render(request, 'recommendations/create_order.html', {'form': form, 'products': products})

@login_required
def place_order(request):
    cart = request.session.get('cart', [])
    if not cart:
        messages.error(request, "No products selected.")
        return redirect('cart_view')

    total_price = sum(item['price'] * item['quantity'] for item in cart)
    shipping_address = "123 Main Street, Test City"  # Or get from user profile

    order = Order.objects.create(
        user=request.user,
        shipping_address=shipping_address,
        total_price=total_price,
        payment_method='Cash on Delivery'
    )

    for item in cart:
        try:
            product = Product.objects.get(id=item['id'])
            quantity = item.get('quantity', 1)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=item['price'],
                status='pending',
            )
        except Product.DoesNotExist:
            continue

    request.session['cart'] = []
    request.session.modified = True

    messages.success(request, "Order placed successfully!")
    return redirect('order_success')
def submit_feedback(request):
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        
        print("Rating:", rating)
        print("Comment:", comment)

        messages.success(request, "Thank you for your feedback!")
    return redirect('order_success')  

def generate_bill(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'bill.html', {'order': order})

@csrf_exempt
def chatbot_response(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message', '')

        # Replace with AI logic or OpenAI API call
        reply = simple_bot_logic(user_message)

        return JsonResponse({'reply': reply})
    return JsonResponse({'reply': 'Invalid request method'}, status=405)

def simple_bot_logic(message):
    message = message.lower()
    if "price" in message:
        return "You can view product prices on each product page."
    elif "order" in message:
        return "To place an order, go to the product page and click 'Buy'."
    elif "cancel" in message:
        return "Please contact support to cancel an order."
    else:
        return "Sorry, I didn’t understand that. Try asking about orders, prices, or support."

def chatbot_page(request):  # ✅ Now it's at the top level
    return render(request, 'recommendations/chatbot.html')

def order_success(request):
    order = Order.objects.filter(user=request.user).last()

    return render(request, 'recommendations/order_success.html', {'order': order})

@csrf_exempt
def alexa_handler(request):
    if request.method == 'POST':
        data = json.loads(request.body)

        intent = data['request']['intent']['name']
        
        if intent == 'GetProductInfoIntent':
            product_name = data['request']['intent']['slots']['product']['value']
            try:
                product = Product.objects.get(name__icontains=product_name)
                response_text = f"{product.name} costs {product.price} rupees and we have {product.stock} in stock."
            except Product.DoesNotExist:
                response_text = f"Sorry, we could not find a product named {product_name}."

        elif intent == 'PlaceOrderIntent':
            product_name = data['request']['intent']['slots']['product']['value']
            quantity = int(data['request']['intent']['slots']['quantity']['value'])
            try:
                product = Product.objects.get(name__icontains=product_name)
                if product.stock >= quantity:
                    product.stock -= quantity
                    product.save()
                    response_text = f"Order placed for {quantity} {product.name}(s)."
                else:
                    response_text = f"Sorry, only {product.stock} {product.name}(s) available."
            except Product.DoesNotExist:
                response_text = f"Could not find {product_name} in our catalog."
        else:
            response_text = "I didn't understand that."

        return JsonResponse({
            "version": "1.0",
            "response": {
                "outputSpeech": {
                    "type": "PlainText",
                    "text": response_text,
                },
                "shouldEndSession": True
            }
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)
