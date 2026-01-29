from products.models import Product  # Use the correct app name

import recommendations.models

from django.shortcuts import render



def product_list(request, category_id=None):
    if category_id:
        products = Product.objects.filter(category_id=category_id)
    else:
        products = Product.objects.all()
    return render(request, 'product_list.html', {'products': products})
