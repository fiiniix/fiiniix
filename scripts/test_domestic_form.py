import django, os, sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fiiniixtech.settings')
django.setup()
from mainpage.forms import DomesticLoadQuoteForm

data = {
 'fullname':'Test User',
 'email':'test@example.com',
 'mobile':'0800123456',
 'address':'123 Test Ave',
 'total_load':'500',
 'inverter_rating':'600',
 'battery_capacity':'220',
 'battery_volts':'12',
 'backup_time':'5',
 'selected_appliances':'No items'
}
form = DomesticLoadQuoteForm(data)
print('is_valid:', form.is_valid())
print('errors:', form.errors)
if form.is_valid():
 obj = form.save(); print('saved id', obj.id)
else:
 print('Form cleaned_data:', getattr(form, 'cleaned_data', None))
