
#from turtle import title
from django.db import models
#from django.contrib.auth.models import User
from authentication.models import User
from django.urls import reverse
from phonenumber_field.modelfields import PhoneNumberField
from django_countries.fields import CountryField
from fiiniixtech.validators import validate_image_file




class SlideShowM(models.Model):
	poster_name =models.CharField(max_length=255, blank=False)
	slides1 = models.ImageField(upload_to='Images/slideDisplay/', blank=True, validators=[validate_image_file])
	slides2 = models.ImageField(upload_to='Images/slideDisplay/', blank=True, validators=[validate_image_file])
	slides3 = models.ImageField(upload_to='Images/slideDisplay/', blank=True, validators=[validate_image_file])
	Policy = models.TextField(blank=True)
	about_us = models.TextField(blank=True)
	terms_condtions = models.TextField(blank=True)

	class Meta:
		verbose_name_plural = 'slideshowms'

	def __str__(self):
		return self.poster_name

	def get_absolute_url(self):
		return reverse('mainpage:slideshow_list', args=[self.slug])



class ServiceCategory(models.Model):
	name = models.CharField(max_length=255, db_index=True)
	image = models.ImageField(upload_to='Images/category/', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	slug = models.SlugField(max_length=255, unique=True)

	class Meta:
		verbose_name_plural = 'serviceCategories'

	def __str__(self):
		return self.name
    # it help us to dynamicly link to our service categories from the html
	def get_absolute_url(self):
		return reverse('mainpage:serviceCategory_list', args=[self.slug])


class Service(models.Model):
	sercategory = models.ForeignKey(ServiceCategory, related_name='service', on_delete=models.CASCADE)
	title = models.CharField(max_length=255)
	description1 = models.TextField(blank=True)
	description2 = models.TextField(blank=True)
	description3 = models.TextField(blank=True)
	description4 = models.TextField(blank=True)
	slug = models.SlugField(max_length=255)
	price = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
	icon = models.ImageField(upload_to='Images/services/icon/', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	image = models.ImageField(upload_to='Images/services', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	image2 = models.ImageField(upload_to='Images/services', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	image3 = models.ImageField(upload_to='Images/services', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	image4 = models.ImageField(upload_to='Images/services', default='Images/default.jpg', blank=True, validators=[validate_image_file])
	link = models.URLField(max_length=500, blank=True, null=True)
	is_active= models.BooleanField(default=True)

	class Meta:
		verbose_name_plural = 'services'

	def get_absolute_url(self):
		return reverse('mainpage:service_detail', args=[self.slug])

	def __str__(self):
		return self.title


class HomeImage(models.Model):
	title = models.ForeignKey(ServiceCategory, related_name='homepageService', on_delete=models.CASCADE)
	service = models.ImageField(upload_to='Images/home_image/', blank=True, validators=[validate_image_file])
	disciption = models.TextField(blank=True)

	class Meta:
		verbose_name_plural = 'homeimages'

	def __str__(self):
		return self.title

	def get_absolute_url(self):
		return reverse('mainpage:home_images', args=[self.slug])



class Contact(models.Model):
	username_contact = models.CharField(max_length=255, blank=True)
	first_name = models.CharField(max_length=255)
	last_name = models.CharField(max_length=255)
	address = models.CharField(max_length=255)
	email = models.EmailField( max_length=255)
	subject = models.CharField(max_length=255)
	phone_number = PhoneNumberField()
	subject_description = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)


	def __str__(self):
		return self.email


class IndustrialCoolingQuote(models.Model):
	fullname = models.CharField(max_length=255)
	email = models.EmailField(max_length=255)
	mobile = models.CharField(max_length=50, blank=True, null=True)
	address = models.TextField(blank=True, null=True)
	room_area = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	ac_power_btu = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	solar_panel_watt = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	solar_hours = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
	battery_hours = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
	num_acs_needed = models.IntegerField(blank=True, null=True)
	total_power_watt = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	solar_panels_needed = models.IntegerField(blank=True, null=True)
	battery_storage_wh = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	requested_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural = 'Industrial Cooling Quotes'

	def __str__(self):
		return f"Quote for {self.fullname} ({self.email})"


class DomesticLoadQuote(models.Model):
	fullname = models.CharField(max_length=255)
	email = models.EmailField(max_length=255)
	mobile = models.CharField(max_length=50, blank=True, null=True)
	address = models.TextField(blank=True, null=True)

	total_load = models.CharField(max_length=100, blank=True, null=True)
	inverter_rating = models.CharField(max_length=100, blank=True, null=True)
	battery_capacity = models.CharField(max_length=100, blank=True, null=True)
	battery_volts = models.CharField(max_length=100, blank=True, null=True)
	backup_time = models.CharField(max_length=100, blank=True, null=True)

	selected_appliances = models.TextField(blank=True, null=True) # Detailed summary of selected items
	requested_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural = 'Domestic Load Quotes'

	def __str__(self):
		return f"Domestic Quote for {self.fullname}"


class IndustrialLoadQuote(models.Model):
	fullname = models.CharField(max_length=255)
	email = models.EmailField(max_length=255)
	mobile = models.CharField(max_length=50, blank=True, null=True)
	address = models.TextField(blank=True, null=True)

	total_load_kw = models.CharField(max_length=100, blank=True, null=True)
	inverter_kva = models.CharField(max_length=100, blank=True, null=True)
	inverter_phase = models.CharField(max_length=100, blank=True, null=True)
	battery_kwh = models.CharField(max_length=100, blank=True, null=True)
	solar_kwp = models.CharField(max_length=100, blank=True, null=True)

	equipment_details = models.TextField(blank=True, null=True) # Detailed summary of selected items
	requested_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		verbose_name_plural = 'Industrial Load Quotes'

	def __str__(self):
		return f"Industrial Quote for {self.fullname}"
