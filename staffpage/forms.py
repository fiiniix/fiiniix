from django import forms

from payment.models import Payments
from authentication.models import Staff


class StaffPaymentUpdateForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ['dispatched_at', 'delivered_at']:
            self.fields[field_name].input_formats = ['%Y-%m-%dT%H:%M']
            value = getattr(self.instance, field_name, None)
            if value:
                self.initial[field_name] = value.strftime('%Y-%m-%dT%H:%M')

    class Meta:
        model = Payments
        fields = (
            'status',
            'logistics_status',
            'courier_name',
            'tracking_number',
            'tracking_url',
            'delivery_address',
            'staff_note',
            'dispatched_at',
            'delivered_at',
        )
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'logistics_status': forms.Select(attrs={'class': 'form-control'}),
            'courier_name': forms.TextInput(attrs={'class': 'form-control'}),
            'tracking_number': forms.TextInput(attrs={'class': 'form-control'}),
            'tracking_url': forms.URLInput(attrs={'class': 'form-control'}),
            'delivery_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'staff_note': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'dispatched_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'delivered_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }



class StaffCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), required=True, label='Password')
    is_admin = forms.BooleanField(required=False, label='Grant admin privileges')

    class Meta:
        model = Staff
        fields = ('email', 'first_name', 'last_name', 'username')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        staff = super().save(commit=False)
        pwd = self.cleaned_data.get('password')
        if pwd:
            staff.set_password(pwd)
        is_admin = self.cleaned_data.get('is_admin')
        if is_admin:
            staff.is_superuser = True
        staff.is_active = True
        if commit:
            staff.save()
            if is_admin:
                from django.contrib.auth.models import Group
                group, _ = Group.objects.get_or_create(name='Admin')
                staff.groups.add(group)
        return staff


class StaffUpdateForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = ('email', 'first_name', 'last_name', 'username', 'is_active')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class UserUpdateForm(forms.ModelForm):
    class Meta:
        from authentication.models import User
        model = User
        fields = ('email', 'first_name', 'last_name', 'username', 'is_staff', 'is_active')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
