# users/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    ACCOUNT_TYPES = [
        ('artist', 'فنان'),
        ('label', 'شركة تسجيلات'),
    ]
    
    COUNTRIES = [
        ('SA', 'المملكة العربية السعودية'),
        ('AE', 'الإمارات العربية المتحدة'),
        ('KW', 'الكويت'),
        ('QA', 'قطر'),
        ('BH', 'البحرين'),
        ('OM', 'عُمان'),
        ('JO', 'الأردن'),
        ('LB', 'لبنان'),
        ('SY', 'سوريا'),
        ('IQ', 'العراق'),
        ('EG', 'مصر'),
        ('LY', 'ليبيا'),
        ('TN', 'تونس'),
        ('DZ', 'الجزائر'),
        ('MA', 'المغرب'),
        ('SD', 'السودان'),
        ('YE', 'اليمن'),
        ('PS', 'فلسطين'),
        ('US', 'الولايات المتحدة'),
        ('CA', 'كندا'),
        ('GB', 'المملكة المتحدة'),
        ('FR', 'فرنسا'),
        ('DE', 'ألمانيا'),
        ('IT', 'إيطاليا'),
        ('ES', 'إسبانيا'),
        ('TR', 'تركيا'),
        ('IR', 'إيران'),
        ('PK', 'باكستان'),
        ('IN', 'الهند'),
        ('BD', 'بنغلاديش'),
        ('MY', 'ماليزيا'),
        ('ID', 'إندونيسيا'),
        ('OTHER', 'أخرى'),
    ]
    
    COUNTRY_CODES = [
        ('SA', '+966', 'المملكة العربية السعودية'),
        ('AE', '+971', 'الإمارات العربية المتحدة'),
        ('KW', '+965', 'الكويت'),
        ('QA', '+974', 'قطر'),
        ('BH', '+973', 'البحرين'),
        ('OM', '+968', 'عُمان'),
        ('JO', '+962', 'الأردن'),
        ('LB', '+961', 'لبنان'),
        ('SY', '+963', 'سوريا'),
        ('IQ', '+964', 'العراق'),
        ('EG', '+20', 'مصر'),
        ('LY', '+218', 'ليبيا'),
        ('TN', '+216', 'تونس'),
        ('DZ', '+213', 'الجزائر'),
        ('MA', '+212', 'المغرب'),
        ('SD', '+249', 'السودان'),
        ('YE', '+967', 'اليمن'),
        ('PS', '+970', 'فلسطين'),
        ('US', '+1', 'الولايات المتحدة'),
        ('CA', '+1', 'كندا'),
        ('GB', '+44', 'المملكة المتحدة'),
        ('FR', '+33', 'فرنسا'),
        ('DE', '+49', 'ألمانيا'),
        ('IT', '+39', 'إيطاليا'),
        ('ES', '+34', 'إسبانيا'),
        ('TR', '+90', 'تركيا'),
        ('IR', '+98', 'إيران'),
        ('PK', '+92', 'باكستان'),
        ('IN', '+91', 'الهند'),
        ('BD', '+880', 'بنغلاديش'),
        ('MY', '+60', 'ماليزيا'),
        ('ID', '+62', 'إندونيسيا'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200, verbose_name="الاسم الكامل")
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES, verbose_name="نوع الحساب")
    display_name = models.CharField(max_length=150, verbose_name="اسم الفنان/الشركة")
    country_code = models.CharField(max_length=5, default='+966', verbose_name="كود الدولة")
    phone = models.CharField(max_length=20, verbose_name="رقم الهاتف")
    nationality = models.CharField(max_length=5, choices=COUNTRIES, default='SA', verbose_name="الجنسية")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")

    def __str__(self):
        return f"{self.full_name} ({self.get_account_type_display()})"
    
    def get_full_phone(self):
        return f"{self.country_code}{self.phone}"
    
    class Meta:
        verbose_name = "الملف الشخصي"
        verbose_name_plural = "الملفات الشخصية"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()