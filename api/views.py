from django.shortcuts import render
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from users.serializers import LoginSerializer , UserSerializer
from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import generics , viewsets
from django.conf import settings
from rest_framework.permissions  import IsAuthenticated , AllowAny

from product.serializers import ProductSerialize , PlanSerialize , UserSubscriptionSerializer , InvoiceSerialize
from product.models import Product , UserSubscription , Plan, Invoice

from datetime import date , timedelta
from .email import send_order_email

# Create your views here .
## set user gloablly 
User =  get_user_model()

## decorator for check the superadmin
def is_superadmin(func):
    def wrapper(self, request, *args, **kwargs):
        if not request.user or not request.user.is_superuser:
            return Response(
                {"error": "Only superusers can access this view."},
                status=status.HTTP_403_FORBIDDEN
            )
        return func(self, request, *args, **kwargs)
    return wrapper



class LoginApi(APIView) :

    def post(self,request):
        try:
            data  = request.data
            serializer =  LoginSerializer(data=data)

            if serializer.is_valid() :
                username =  serializer.data['username']
                password =  serializer.data['password']

                user =  authenticate(username=username , password=password)

                if user  is None:
                    return Response({
                        'status' : status.HTTP_400_BAD_REQUEST ,
                        'data' : serializer.data
                    })
                
                refresh =  RefreshToken.for_user(user)
                return Response({
                        'status' : status.HTTP_200_OK ,
                        'data' : serializer.data ,
                        'refresh' : str(refresh) ,
                        'access' : str(refresh.access_token),
                })

        except :
            return Response({
                        'status' : status.HTTP_500_INTERNAL_SERVER_ERROR ,
                        'data' : serializer.errors ,
                        
            })
            

## for customer registration

class CustomerRegister(generics.ListCreateAPIView) :
    queryset = User.objects.all()
    serializer_class =  UserSerializer
    permission_classes = [AllowAny]

    @is_superadmin
    def list(self, request, *args, **kwargs):
        return super().list(request , *args, **kwargs)
    

## for product and plans here

class ProductView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class =  ProductSerialize
    permission_classes = [IsAuthenticated]

    @is_superadmin
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset =  Product.objects.all()
    serializer_class = ProductSerialize

    @is_superadmin
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @is_superadmin
    def patch(self , request , *args, **kwargs):
        return super().patch(request , *args, **kwargs)

    @is_superadmin
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


## for plan

class PlanView(generics.ListCreateAPIView):
    queryset =  Plan.objects.all()
    serializer_class = PlanSerialize
    permission_classes =  [IsAuthenticated]


    @is_superadmin
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class PlanDetailView(generics.RetrieveAPIView):
    queryset =  Plan.objects.all()
    serializer_class =  PlanSerialize
    permission_classes =  [IsAuthenticated]


## for user subscription

class UserSubscriptionView(viewsets.ModelViewSet):
    queryset =  UserSubscription.objects.all()
    serializer_class = UserSubscriptionSerializer
    permission_classes = [IsAuthenticated]

    http_method_names = ['get' , 'post']

    def create(self, request, *args, **kwargs):
        plan_id = request.data.get('plan')
        try:
            plan = Plan.objects.get(id=plan_id)

        except Plan.DoesNotExist :
            return Response({
                
                'status' : status.HTTP_500_INTERNAL_SERVER_ERROR ,
            })
        
        start_date =  date.today()

        plandetail =  plan.billing_cycle
        end_date = ''

        if plandetail == "monthly" :
            end_date  = start_date + timedelta(days=30)
        else:
            end_date  = start_date + timedelta(days=365)

        data = {
            'user': request.user.id,
            'plan': plan_id,
            'start_date': start_date,
            'end_date': end_date,
            'is_active': True
        }
        try:
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)

            ## store the invoice

            user_subscription  = serializer.instance
            invoice =  Invoice()
            invoice.user_subscription = user_subscription
            plan = Plan.objects.get(id=plan_id)
            invoice.amount =  plan.price
            invoice.invoice_date =  date.today()
            invoice.save()


            ## get user
            user = User.objects.get(id=request.user.id)
            fullname =  user.first_name + " " + user.last_name

            send_order_email(user.email , fullname , plan.product.name , plan.price , plan.billing_cycle)

            return Response(serializer.data, status=status.HTTP_201_CREATED)


        except Exception as e:
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    
    def list(self, request, *args, **kwargs):
        user_id =  request.query_params.get('user_id')
        is_active = request.query_params.get('is_active')

        try:
            try:
                user =  User.objects.get(id=user_id)
            except User.DoesNotExist :
                  return Response({
                'status' : status.HTTP_500_INTERNAL_SERVER_ERROR ,
                'error' : "user doesn't exists "
            })

            usersubscribtion =  UserSubscription.objects.filter(user= user)
            
            if is_active:
                is_active = int(is_active)
                if is_active == 1:
                    usersubscribtion = usersubscribtion.filter(end_date__gte=date.today())

                elif is_active == 2:
                    usersubscribtion = usersubscribtion.filter(end_date__lt=date.today())

            serialize =  UserSubscriptionSerializer(usersubscribtion , many=True)

            return Response({
                'status' : status.HTTP_200_OK ,
                'data' : serialize.data
            })

        except :
            return Response({
                'status' : status.HTTP_500_INTERNAL_SERVER_ERROR ,
                'error' : serialize.errors
            })

# for invoice now
class InvoiceView(generics.ListAPIView):
    queryset =  Invoice.objects.all()
    serializer_class =  InvoiceSerialize
    permission_classes = [IsAuthenticated]

    @is_superadmin
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
class InvoiceDetailView(generics.RetrieveAPIView):
    queryset =  Invoice.objects.all()
    serializer_class =  InvoiceSerialize
    permission_classes = [IsAuthenticated]
    lookup_field = 'user_subscription_id'


class UserInvoiceListView(generics.ListAPIView):
    queryset =  Invoice.objects.all()
    serializer_class =  InvoiceSerialize
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        user_id = request.query_params.get('user_id')

        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user =  User.objects.get(id=user_id)

        except User.DoesNotExist:
            return Response({
                'status': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'error': "User Doesn't exists" 
            })

        invoices = Invoice.objects.filter(user_subscription__user=user)


        serializer = InvoiceSerialize(invoices, many=True)

        return Response({
            'status': status.HTTP_200_OK,
            'data': serializer.data
        })

