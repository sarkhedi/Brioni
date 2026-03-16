from django import forms

class CouponApplyForm(forms.Form):
    code = forms.CharField(label='Coupon Code', widget=forms.TextInput(attrs={
        'class': 'coupon-input',
        'placeholder': 'Enter Coupon Code'
    }))