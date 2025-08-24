# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class LoginForm(forms.Form):
    username_or_email = forms.CharField(
        label="البريد الإلكتروني أو اسم المستخدم", 
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'أدخل البريد الإلكتروني أو اسم المستخدم'})
    )
    password = forms.CharField(
        label="كلمة المرور", 
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'أدخل كلمة المرور'})
    )

class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label="اسم المستخدم",
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'اختر اسم مستخدم فريد'})
    )
    
    full_name = forms.CharField(
        label="الاسم الكامل",
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'الاسم الكامل لصاحب الحساب'})
    )
    
    account_type = forms.ChoiceField(
        label="نوع الحساب",
        choices=Profile.ACCOUNT_TYPES,
        widget=forms.RadioSelect(attrs={'class': 'account-type-radio'})
    )
    
    display_name = forms.CharField(
        label="اسم الفنان أو الشركة",
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'الاسم الذي سيظهر للجمهور'})
    )
    
    email = forms.EmailField(
        label="البريد الإلكتروني",
        widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'example@domain.com'})
    )
    
    country_code = forms.ChoiceField(
        label="كود الدولة",
        choices=[(code, f"{code} {country}") for country, code, country in Profile.COUNTRY_CODES],
        initial='+966',
        widget=forms.Select(attrs={'class': 'country-code-select'})
    )
    
    phone = forms.CharField(
        label="رقم الهاتف",
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-input phone-input', 'placeholder': '501234567'})
    )
    
    nationality = forms.ChoiceField(
        label="الجنسية",
        choices=Profile.COUNTRIES,
        initial='SA',
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    
    password1 = forms.CharField(
        label="كلمة المرور",
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'كلمة مرور قوية'})
    )
    
    password2 = forms.CharField(
        label="تأكيد كلمة المرور",
        widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'أعد إدخال كلمة المرور'})
    )

    class Meta:
        model = User
        fields = ('username', 'full_name', 'account_type', 'display_name', 'email', 
                 'country_code', 'phone', 'nationality', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # إنشاء أو تحديث الملف الشخصي
            profile, created = Profile.objects.get_or_create(user=user)
            profile.full_name = self.cleaned_data['full_name']
            profile.account_type = self.cleaned_data['account_type']
            profile.display_name = self.cleaned_data['display_name']
            profile.country_code = self.cleaned_data['country_code']
            profile.phone = self.cleaned_data['phone']
            profile.nationality = self.cleaned_data['nationality']
            profile.save()
        return user