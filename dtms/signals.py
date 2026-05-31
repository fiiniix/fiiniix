from django.db.models.signals import post_save
from django.dispatch import receiver
from .consumers import send_data_to_clients
from .models import Data

@receiver(post_save, sender=Data)
def handle_new_data(sender, instance, created, **kwargs):
    
    if created:
        data ={
            'type': 'send_data',
            'hourly' : instance.hourly,
            'voltage_r' : instance.voltage_r,
            'voltage_y' : instance.voltage_y,
            'voltage_b' : instance.voltage_b,
            'currents_r' : instance.currents_r,
            'currents_y' : instance.currents_y,
            'currents_b' : instance.currents_b,
            'power_r' : instance.power_r,
            'power_y' : instance.power_y,
            'power_b' : instance.power_b,
            'temp' : instance.temp,
            'station_code' : instance.station_code
        }
        send_data_to_clients(instance.station_code,data)