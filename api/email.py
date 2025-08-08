from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMessage , EmailMultiAlternatives


def send_order_email(user_email, user_name, product , amount , billing_cycle):

    subject = "Your Plan Purchase Summary"
    from_email =  settings.DEFAULT_FROM_EMAIL
    to_email = user_email

    ## render html here
    html_content = render_to_string('api/invoice_summary.html' ,{
        "user_name": user_name ,
        "product": product ,
        "amount": amount , 
        "user_email" : user_email ,
        "billing_cycle" : billing_cycle
    })

    email  = EmailMultiAlternatives(subject, "", from_email , [to_email])
    email.attach_alternative(html_content , "text/html")
    email.send()