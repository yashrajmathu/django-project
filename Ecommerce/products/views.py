from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Order
from decimal import Decimal

def checkout(request):
    """Handles the checkout process, calculates total price, and creates an order."""
    cart = request.session.get('cart', {})

    # ✅ Ensure total_price calculation includes correct quantity and unit price
    total_price = sum(Decimal(item["unit_price"]) * item.get("quantity", 1) for item in cart.values()) if cart else Decimal(0)

    if request.method == "POST":  
        # ✅ Ensure Order model has 'customer_name' and 'total_price' fields
        order = Order.objects.create(
            customer_name="Test User",  # Replace with actual user data
            total_price=total_price  # Already Decimal type
        )
        request.session["cart"] = {}  # ✅ Clear cart after order
        return redirect("order_confirmation", order_id=order.id)

    return render(request, "recommendations/checkout.html", {"total": total_price})


def update_cart(request):
    """Handles quantity updates in the cart and recalculates prices dynamically."""
    if request.method == "POST":
        item_id = str(request.POST.get("id"))  # Ensure ID is string
        new_quantity = int(request.POST.get("quantity", 1))  # Default to 1

        # ✅ Get the cart from session
        cart = request.session.get("cart", {})

        if item_id in cart:
            unit_price = Decimal(cart[item_id]["unit_price"])  # ✅ Ensure correct unit price

            cart[item_id]["quantity"] = new_quantity
            cart[item_id]["price"] = unit_price * new_quantity  # ✅ Multiply by correct unit price
            
            request.session["cart"] = cart  # ✅ Save updated cart

            # ✅ Recalculate total price correctly
            total_price = sum(Decimal(item["unit_price"]) * item["quantity"] for item in cart.values())

            return JsonResponse({
                "total_price": float(total_price),  # ✅ Convert Decimal to float
                "item_price": float(cart[item_id]["price"])  # ✅ Show correct item price
            })

    return JsonResponse({"error": "Invalid request"}, status=400)


def add_to_cart(request):
    """Adds an item to the cart session with correct structure."""
    if request.method == "POST":
        item_id = str(request.POST.get("id"))  # Ensure ID is string
        unit_price = Decimal(request.POST.get("price"))  # ✅ Price per unit
        quantity = int(request.POST.get("quantity", 1))  # ✅ Default to 1 if missing

        cart = request.session.get("cart", {})

        if item_id in cart:
            # ✅ If item already exists, update quantity
            cart[item_id]["quantity"] += quantity
            cart[item_id]["price"] = cart[item_id]["unit_price"] * cart[item_id]["quantity"]
        else:
            # ✅ If new item, add it
            cart[item_id] = {
                "unit_price": unit_price,
                "quantity": quantity,
                "price": unit_price * quantity
            }

        request.session["cart"] = cart  # ✅ Save updated cart
        return JsonResponse({"message": "Item added successfully", "cart": cart})

    return JsonResponse({"error": "Invalid request"}, status=400)
