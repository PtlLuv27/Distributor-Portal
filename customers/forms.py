import re
from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class CustomerRegistrationForm(forms.Form):
    full_name        = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full name'}))
    email            = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}))
    phone            = forms.CharField(max_length=10, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit mobile', 'inputmode': 'numeric'}))
    password         = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password', 'id': 'password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password'}))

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
            raise forms.ValidationError('Must contain at least one uppercase letter.')
        if not re.search(r'\d', pw):
            raise forms.ValidationError('Must contain at least one digit.')
        return pw

    def clean(self):
        cleaned = super().clean()
        pw1 = cleaned.get('password')
        pw2 = cleaned.get('confirm_password')
        if pw1 and pw2 and pw1 != pw2:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned

    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(
            email=data['email'], full_name=data['full_name'],
            phone=data['phone'], password=data['password'], role='CUSTOMER',
        )
        from customers.models import CustomerProfile
        CustomerProfile.objects.get_or_create(user=user)
        return user


class PurchaseRequestForm(forms.Form):
    quantity      = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1', 'min': '1'})
    )
    customer_note = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Any additional note (optional)'})
    )
