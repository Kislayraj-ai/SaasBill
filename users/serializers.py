from rest_framework import serializers 
from django.contrib.auth import get_user_model

User =  get_user_model()

class LoginSerializer(serializers.Serializer):

    username =  serializers.CharField()
    password =  serializers.CharField()

class UserSerializer(serializers.ModelSerializer):
    class Meta :
        model =  User
        fields = ['id', 'username', 'email' , 'password' , 'is_superuser' , 'first_name' , 'last_name' ,
                  'phone'
                  ] 
        extra_kwargs = {'password' : {'write_only' : True }}

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = self.Meta.model(**validated_data)
        user.set_password(password)
        user.save()
        return user