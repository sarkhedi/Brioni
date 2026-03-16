from django import forms
from django.core.validators import RegexValidator
from .models import Order

class OrderForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=50,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z][A-Za-z\s'.-]{1,}$",
                message='First name must contain only letters and spaces.',
                code='invalid_first_name'
            )
        ],
        widget=forms.TextInput(attrs={
            'pattern': "[A-Za-z][A-Za-z\\s'.-]{1,}",
            'title': 'Only letters, spaces, apostrophes, dots, and hyphens allowed'
        })
    )

    last_name = forms.CharField(
        max_length=50,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z][A-Za-z\s'.-]{1,}$",
                message='Last name must contain only letters and spaces.',
                code='invalid_last_name'
            )
        ],
        widget=forms.TextInput(attrs={
            'pattern': "[A-Za-z][A-Za-z\\s'.-]{1,}",
            'title': 'Only letters, spaces, apostrophes, dots, and hyphens allowed'
        })
    )

    phone = forms.CharField(
        max_length=10,
        min_length=10,
        validators=[
            RegexValidator(
                regex=r'^[0-9]{10}$',
                message='Phone number must be exactly 10 digits.',
                code='invalid_phone'
            )
        ],
        widget=forms.TextInput(attrs={
            'pattern': '[0-9]{10}',
            'title': 'Phone number must be exactly 10 digits',
            'maxlength': '10'
        })
    )

    address_line_1 = forms.CharField(
        max_length=50,
        validators=[
            RegexValidator(
                regex=r'^[A-Za-z0-9][A-Za-z0-9\s,.\-#/]{4,}$',
                message='Enter a valid address (min 5 characters)',
                code='invalid_address'
            )
        ],
        widget=forms.TextInput(attrs={
            'pattern': '[A-Za-z0-9][A-Za-z0-9\\s,\\.\\-#\\/]{4,}',
            'title': 'Min 5 chars; letters, numbers, spaces and ,.-#/'
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'pattern': '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}',
            'title': 'Please enter a valid email address'
        })
    )

    city = forms.CharField(
        max_length=50,
        validators=[RegexValidator(regex=r'^[A-Za-z][A-Za-z\s.-]{1,}$', message='Enter a valid city')],
        widget=forms.TextInput(attrs={'pattern': '[A-Za-z][A-Za-z\\s.-]{1,}', 'title': 'Only letters and spaces'})
    )
    state = forms.CharField(
        max_length=50,
        validators=[RegexValidator(regex=r'^[A-Za-z][A-Za-z\s.-]{1,}$', message='Enter a valid state')],
        widget=forms.TextInput(attrs={'pattern': '[A-Za-z][A-Za-z\\s.-]{1,}', 'title': 'Only letters and spaces'})
    )
    country = forms.CharField(
        max_length=50,
        validators=[RegexValidator(regex=r'^[A-Za-z][A-Za-z\s.-]{1,}$', message='Enter a valid country')],
        widget=forms.TextInput(attrs={'pattern': '[A-Za-z][A-Za-z\\s.-]{1,}', 'title': 'Only letters and spaces'})
    )

    class Meta:
        model = Order
        fields = [
            'first_name', 'last_name', 'phone', 'email',
            'address_line_1', 'address_line_2',
            'country', 'state', 'city', 'order_note'
        ]

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:

            phone = ''.join(filter(str.isdigit, phone))
            if len(phone) != 10:
                raise forms.ValidationError('Phone number must be exactly 10 digits.')
        return phone
