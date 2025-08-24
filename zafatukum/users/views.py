# users/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
import re

from .forms import LoginForm, RegisterForm
from .models import Profile

def _get_username_from_input(value: str) -> str:
    """يسمح بتسجيل الدخول عبر البريد أو اسم المستخدم"""
    if '@' in value:
        try:
            user = User.objects.get(email__iexact=value)
            return user.username
        except User.DoesNotExist:
            return value
    return value

def login_view(request):
    form = LoginForm(request.POST or None)
    
    if request.method == "POST" and form.is_valid():
        username_input = form.cleaned_data["username_or_email"]
        password = form.cleaned_data["password"]
        username = _get_username_from_input(username_input)
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            # توجيه المستخدم للداشبورد
            return redirect('dashboard_home')
        else:
            messages.error(request, "بيانات الدخول غير صحيحة.")
    
    return render(request, "users/login.html", {"form": form, "tab": "login"})

def register_view(request):
    if request.method == "POST":
        # استخراج البيانات من الطلب
        username = request.POST.get('username', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        account_type = request.POST.get('account_type', 'artist')
        display_name = request.POST.get('display_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        country_code = request.POST.get('country_code', '+966')
        phone = request.POST.get('phone', '').strip()
        nationality = request.POST.get('nationality', 'SA')
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        
        # قائمة الأخطاء
        errors = []
        
        # التحقق من صحة البيانات
        if not username or len(username) < 3:
            errors.append('اسم المستخدم يجب أن يكون 3 أحرف على الأقل')
        elif User.objects.filter(username=username).exists():
            errors.append('اسم المستخدم مستخدم بالفعل')
        elif not re.match(r'^[a-zA-Z0-9_]+$', username):
            errors.append('اسم المستخدم يجب أن يحتوي على أحرف وأرقام فقط')
            
        if not full_name or len(full_name) < 2:
            errors.append('يرجى إدخال الاسم الكامل')
            
        if not display_name or len(display_name) < 2:
            errors.append('يرجى إدخال اسم الفنان أو الشركة')
            
        if not email:
            errors.append('يرجى إدخال البريد الإلكتروني')
        else:
            try:
                validate_email(email)
                if User.objects.filter(email=email).exists():
                    errors.append('البريد الإلكتروني مستخدم بالفعل')
            except ValidationError:
                errors.append('البريد الإلكتروني غير صحيح')
                
        if not phone or len(phone) < 8:
            errors.append('يرجى إدخال رقم هاتف صحيح')
        elif not re.match(r'^[0-9]+$', phone):
            errors.append('رقم الهاتف يجب أن يحتوي على أرقام فقط')
            
        if not password1 or len(password1) < 8:
            errors.append('كلمة المرور يجب أن تكون 8 أحرف على الأقل')
        elif password1 != password2:
            errors.append('كلمة المرور وتأكيدها غير متطابقين')
            
        if account_type not in ['artist', 'label']:
            errors.append('نوع الحساب غير صحيح')
            
        # إذا كانت هناك أخطاء، عرضها
        if errors:
            for error in errors:
                messages.error(request, error)
            context = {
                'tab': 'register',
                'form_data': request.POST
            }
            return render(request, "users/register.html", context)
        
        # إنشاء المستخدم
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=full_name.split()[0] if full_name else '',
                last_name=' '.join(full_name.split()[1:]) if len(full_name.split()) > 1 else ''
            )
            
            # إنشاء أو تحديث الملف الشخصي
            profile, created = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': full_name,
                    'account_type': account_type,
                    'display_name': display_name,
                    'country_code': country_code,
                    'phone': phone,
                    'nationality': nationality,
                }
            )
            
            # تسجيل دخول المستخدم تلقائياً
            user = authenticate(request, username=username, password=password1)
            if user:
                login(request, user)
                messages.success(request, f'مرحباً {display_name}! تم إنشاء حسابك بنجاح.')
                return redirect('dashboard_home')
            else:
                messages.error(request, 'حدث خطأ في تسجيل الدخول التلقائي. يرجى المحاولة يدوياً.')
                return redirect('login')
                
        except Exception as e:
            messages.error(request, f'حدث خطأ أثناء إنشاء الحساب: {str(e)}')
            context = {
                'tab': 'register',
                'form_data': request.POST
            }
            return render(request, "users/register.html", context)
    
    # عرض نموذج التسجيل
    context = {
        'tab': 'register'
    }
    return render(request, "users/register.html", context)

def logout_view(request):
    logout(request)
    messages.info(request, 'تم تسجيل الخروج بنجاح')
    return redirect('login')

@login_required
def home_view(request):
    """توجيه المستخدم مباشرة للداشبورد"""
    return redirect('dashboard_home')