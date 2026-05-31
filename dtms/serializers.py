from rest_framework import serializers
from .models import *
from authentications.serializers import UserSerializer



class StationSerializer(serializers.ModelSerializer):
    #profile = UserSerializer(many=True, read_only=True)
    profile = UserSerializer(many=True)
    class Meta:
        model = Station
        fields = '__all__'

class DataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Data
        fields = '__all__'