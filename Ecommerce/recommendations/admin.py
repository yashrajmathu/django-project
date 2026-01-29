# admin.py
from django.contrib import admin
from .models import Category, Product, Order, Customer




class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category')

class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone')

admin.site.register(Category)
admin.site.register(Product, ProductAdmin)
admin.site.register(Customer, CustomerAdmin)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'date', 'total_price', 'payment_method')

    list_filter = ('date',)  # removed 'status'
    list_editable = ()  # empty since 'status' is not valid
