from django.db import models
from django.conf import settings

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

class Plan(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(max_length=10, choices=[('monthly', 'Monthly'), ('yearly', 'Yearly')])



class UserSubscription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

class Invoice(models.Model):
    user_subscription =  models.OneToOneField(UserSubscription , on_delete=models.CASCADE , related_name='usersubsinvoice')
    amount =  models.DecimalField(max_digits=10 , decimal_places=2)
    status =  models.CharField(default='paid' , max_length=100)
    invoice_date =  models.DateTimeField(auto_now_add=True)