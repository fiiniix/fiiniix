import django, os, sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fiiniixtech.settings')
django.setup()
from django.test import Client
from django.urls import reverse
from mainpage.models import DomesticLoadQuote

c = Client()
url = reverse('mainpage:request_domestic_load_quote')
data = {
 'fullname':'Client Test',
 'email':'clienttest@example.com',
 'mobile':'0800999888',
 'address':'Client Address',
 'total_load':'800',
 'inverter_rating':'1500',
 'battery_capacity':'220',
 'battery_volts':'12',
 'backup_time':'5',
 'selected_appliances':'Bulb (Qty:2, Power:120W)'
}
resp = c.post(url, data)
print('status_code', resp.status_code)
print('redirected:', resp.url if hasattr(resp, 'url') else '')
print('messages:', resp.cookies.get('messages'))
print('latest Domestic:', DomesticLoadQuote.objects.filter(email='clienttest@example.com').exists())
