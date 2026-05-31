from rest_framework import serializers
from authentication.models import *



class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username','last_name','first_name', 'email', 'staff_id_number', 'regional_office', 'regional_office', 'profile_pic', 'staff_position']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User(
            username=validated_data['username'], email=validated_data['email'], last_name=validated_data['last_name'], first_name=validated_data['first_name'],
            staff_id_number=validated_data['staff_id_number'], regional_office=validated_data['regional_office'], profile_pic=validated_data['profile_pic'],
            staff_position=validated_data['staff_position']
        )
        user.set_password(validated_data['password'])
        user.save()
        return user
    
'''
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['message', 'timestamp', 'station_codes', 'area_office']
'''

