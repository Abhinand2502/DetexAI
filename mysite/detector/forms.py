from django import forms
from .models import CustomUser
from django.contrib.auth.forms import AuthenticationForm
class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['name', 'email', 'password', 'profile_pic', 'phone', 'address']


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['name', 'email', 'address', 'phone', 'profile_pic']


from django import forms
from .models import Complaint

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your complaint...'}),
        }
