from django.db import models
from django.contrib.auth.models import AbstractUser , User
from django.db import models
# Create your models here.


class CustomUser(AbstractUser):
    is_verified = models.BooleanField(default=False)
    phone = models.CharField(max_length=15, default='', null=True)