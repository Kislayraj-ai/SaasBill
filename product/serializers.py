from rest_framework import serializers 
from django.contrib.auth import get_user_model
from .models import Product , UserSubscription , Plan , Invoice

User =  get_user_model()

class ProductSerialize(serializers.ModelSerializer):

    class Meta :
        model = Product
        fields = '__all__'

class PlanSerialize(serializers.ModelSerializer):
    product_detail = ProductSerialize(source='product', read_only=True)

    class Meta:
        model = Plan
        fields = ['id', 'product', 'name', 'price', 'billing_cycle', 'product_detail']

class UserSubscriptionSerializer(serializers.ModelSerializer):
    plan_detail = PlanSerialize(source='plan', read_only=True)

    class Meta:
        model = UserSubscription
        fields = ['id', 'user', 'plan', 'plan_detail', 'start_date', 'end_date', 'is_active']


class InvoiceSerialize(serializers.ModelSerializer):
    usersubsinvoice =  UserSubscriptionSerializer(read_only=True)

    class Meta :
        model = Invoice
        fields  = "__all__"

    