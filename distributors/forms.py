import re
from django import forms
from django.contrib.auth import get_user_model
from .models import DistributorProfile, Product, INDIAN_STATES

User = get_user_model()


class RegistrationForm(forms.Form):
    full_name        = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name', 'id': 'full_name'}))
    email            = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address', 'id': 'email'}))
    phone            = forms.CharField(max_length=10, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit mobile', 'id': 'phone', 'inputmode': 'numeric'}))
    password         = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password', 'id': 'password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password', 'id': 'confirm_password'}))
    business_name    = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Business / firm name', 'id': 'business_name'}))
    business_type    = forms.ChoiceField(choices=[('', '— Select business type —')] + DistributorProfile.BUSINESS_TYPE_CHOICES, widget=forms.Select(attrs={'class': 'form-select', 'id': 'business_type'}))
    gst_number       = forms.CharField(required=False, max_length=15, widget=forms.TextInput(attrs={'class': 'form-control text-uppercase', 'placeholder': 'GST number (optional)', 'id': 'gst_number'}))
    address_line1    = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address line 1', 'id': 'address_line1'}))
    city             = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City', 'id': 'city'}))
    state            = forms.ChoiceField(choices=[('', '— Select state —')] + INDIAN_STATES, widget=forms.Select(attrs={'class': 'form-select', 'id': 'state'}))
    pin_code         = forms.CharField(max_length=6, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'PIN code', 'id': 'pin_code', 'inputmode': 'numeric'}))
    profile_photo    = forms.ImageField(required=False, widget=forms.ClearableFileInput(attrs={'class': 'form-control', 'id': 'profile_photo', 'accept': 'image/jpeg,image/png'}))

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.match(r'^[6-9]\d{9}$', phone):
            raise forms.ValidationError('Enter a valid 10-digit Indian mobile number.')
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError('This phone number is already registered.')
        return phone

    def clean_password(self):
        pw = self.cleaned_data.get('password', '')
        if len(pw) < 8:
            raise forms.ValidationError('Password must be at least 8 characters.')
        if not re.search(r'[A-Z]', pw):
            raise forms.ValidationError('Password must contain at least one uppercase letter.')
        if not re.search(r'\d', pw):
            raise forms.ValidationError('Password must contain at least one digit.')
        return pw

    def clean(self):
        cleaned = super().clean()
        pw1 = cleaned.get('password')
        pw2 = cleaned.get('confirm_password')
        if pw1 and pw2 and pw1 != pw2:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned

    def clean_gst_number(self):
        gst = self.cleaned_data.get('gst_number', '').strip().upper()
        if gst and not re.match(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$', gst):
            raise forms.ValidationError('Invalid GST number format.')
        return gst or None

    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(
            email=data['email'], full_name=data['full_name'],
            phone=data['phone'], password=data['password'], role='DISTRIBUTOR',
        )
        profile, _ = DistributorProfile.objects.get_or_create(user=user)
        profile.business_name = data['business_name']
        profile.business_type = data['business_type']
        profile.gst_number    = data.get('gst_number')
        profile.address_line1 = data['address_line1']
        profile.city          = data['city']
        profile.state         = data['state']
        profile.pin_code      = data['pin_code']
        if data.get('profile_photo'):
            profile.profile_photo = data['profile_photo']
        profile.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    full_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone     = forms.CharField(max_length=10, widget=forms.TextInput(attrs={'class': 'form-control', 'inputmode': 'numeric'}))

    class Meta:
        model  = DistributorProfile
        fields = ['business_name', 'business_type', 'gst_number', 'address_line1', 'city', 'state', 'pin_code', 'profile_photo']
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control'}),
            'business_type': forms.Select(attrs={'class': 'form-select'}),
            'gst_number':    forms.TextInput(attrs={'class': 'form-control text-uppercase', 'placeholder': 'Optional'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control'}),
            'city':          forms.TextInput(attrs={'class': 'form-control'}),
            'state':         forms.Select(attrs={'class': 'form-select'}),
            'pin_code':      forms.TextInput(attrs={'class': 'form-control', 'inputmode': 'numeric'}),
            'profile_photo': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/jpeg,image/png'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['full_name'].initial = user.full_name
            self.fields['phone'].initial     = user.phone
        self._user = user

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self._user:
            self._user.full_name = self.cleaned_data['full_name']
            self._user.phone     = self.cleaned_data['phone']
            self._user.save()
        if commit:
            profile.save()
        return profile


class ProductForm(forms.ModelForm):
    class Meta:
        model  = Product
        fields = ['name', 'price', 'gst_percent', 'description', 'is_active']
        widgets = {
            'name':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product name'}),
            'price':       forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'step': '0.01', 'min': '1'}),
            'gst_percent': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Brief description (optional)', 'maxlength': '255'}),
            'is_active':   forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'gst_percent': 'GST %',
            'is_active':   'Active (visible on homepage)',
        }
