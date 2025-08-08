from django.shortcuts import render
from . import views
from django.urls import path , include
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.routers import DefaultRouter

router =  DefaultRouter()
router.register('usersubscriber' , views.UserSubscriptionView  , basename='usersubscriber')

urlpatterns = [
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('login/' , views.LoginApi.as_view()) ,

    ## user customer
    path('customer-register/' , views.CustomerRegister.as_view()),
    path('product-create/' , views.ProductView.as_view()),

    ## product
    path('product-detail/<int:pk>/' , views.ProductDetailView.as_view()),
    path('product-detail/<int:pk>/' , views.ProductDetailView.as_view()),

    ## plan
    path('product-plan/' , views.PlanView.as_view()) ,
    path("product-plan/<int:pk>" , views.PlanDetailView.as_view() ) ,

    ## unsubscriber
    path('' , include(router.urls)) ,

    ## invoice
    path('invoices/' , views.InvoiceView.as_view()) ,
    path('user-invoice/' , views.UserInvoiceListView.as_view()) ,

]
