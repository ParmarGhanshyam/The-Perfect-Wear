"""Forms for registration, authentication, profile management, and password change."""

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from .models import Area, City, State, User


class CustomerRegistrationForm(UserCreationForm):
    """Customer sign-up form with location cascade (State -> City -> Area)."""

    state = forms.ModelChoiceField(
        queryset=State.objects.all(),
        required=False,
        empty_label='Select State',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_state'}),
    )
    city = forms.ModelChoiceField(
        queryset=City.objects.none(),
        required=False,
        empty_label='Select City',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_city'}),
    )
    area = forms.ModelChoiceField(
        queryset=Area.objects.none(),
        required=True,
        empty_label='Select Area / Pincode',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_area'}),
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'dob',
            'address',
            'area',
            'profile_image',
            'password1',
            'password2',
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit mobile number'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'House / Street / Landmark'}),
            'profile_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['phone'].required = True
        self.fields['address'].required = True
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Create password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm password'})

        if 'state' in self.data and self.data.get('state'):
            try:
                state_id = int(self.data.get('state'))
                self.fields['city'].queryset = City.objects.filter(state_id=state_id).order_by('city_name')
            except (ValueError, TypeError):
                pass
        if 'city' in self.data and self.data.get('city'):
            try:
                city_id = int(self.data.get('city'))
                self.fields['area'].queryset = Area.objects.filter(city_id=city_id).order_by('area_name')
            except (ValueError, TypeError):
                pass
        elif not self.is_bound:
            self.fields['area'].queryset = Area.objects.select_related('city', 'city__state').all()

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10 or len(digits) > 15:
            raise forms.ValidationError('Please enter a valid 10 to 15 digit mobile number.')
        return phone


class LoginForm(forms.Form):
    """Unified login form accepting username or email address."""

    identifier = forms.CharField(
        label='Username or Email',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username or email', 'autofocus': True}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get('identifier', '').strip()
        password = cleaned_data.get('password')

        if identifier and password:
            username = identifier
            if '@' in identifier:
                user_obj = User.objects.filter(email__iexact=identifier).first()
                if user_obj:
                    username = user_obj.username
            user = authenticate(username=username, password=password)
            if user is None:
                raise forms.ValidationError('Invalid username/email or password.')
            if not user.is_active:
                raise forms.ValidationError('This account is inactive. Please contact support.')
            cleaned_data['user'] = user
        return cleaned_data


class ProfileUpdateForm(forms.ModelForm):
    """Allows authenticated users to update their profile details."""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'dob', 'address', 'area', 'profile_image']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'area': forms.Select(attrs={'class': 'form-select'}),
            'profile_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class StyledPasswordChangeForm(PasswordChangeForm):
    """Bootstrap-styled password change form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
