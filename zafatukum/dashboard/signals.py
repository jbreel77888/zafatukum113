# dashboard/signals.py
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Artist, Statistics, Release, Activity
from users.models import Profile

@receiver(post_save, sender=User)
def create_artist_profile(sender, instance, created, **kwargs):
    """إنشاء ملف فنان تلقائياً عند تسجيل مستخدم جديد"""
    if created:
        # الحصول على معلومات الملف الشخصي إن وجد
        try:
            profile = Profile.objects.get(user=instance)
            display_name = profile.display_name
            phone = profile.get_full_phone()
            account_type = profile.account_type
        except Profile.DoesNotExist:
            display_name = instance.username
            phone = ''
            account_type = 'artist'
        
        # إنشاء ملف الفنان
        artist, created = Artist.objects.get_or_create(
            user=instance,
            defaults={
                'display_name': display_name,
                'phone': phone,
                'account_type': account_type
            }
        )
        
        # إنشاء ملف الإحصائيات
        Statistics.objects.get_or_create(artist=artist)
        
        # إنشاء نشاط تسجيل
        Activity.objects.create(
            artist=artist,
            activity_type='artist_registered',
            description=f"تم تسجيل {'شركة' if account_type == 'label' else 'فنان'} {display_name} في المنصة",
            details=f"نوع الحساب: {'شركة تسجيلات' if account_type == 'label' else 'فنان'}"
        )

@receiver(post_save, sender=Profile)
def update_artist_profile(sender, instance, **kwargs):
    """تحديث معلومات الفنان عند تحديث الملف الشخصي"""
    try:
        artist = Artist.objects.get(user=instance.user)
        
        # تحديث المعلومات
        updated = False
        if artist.display_name != instance.display_name:
            artist.display_name = instance.display_name
            updated = True
            
        if artist.phone != instance.get_full_phone():
            artist.phone = instance.get_full_phone()
            updated = True
            
        if artist.account_type != instance.account_type:
            artist.account_type = instance.account_type
            updated = True
            
        if updated:
            artist.save()
            
            # تسجيل نشاط التحديث
            Activity.objects.create(
                artist=artist,
                activity_type='stats_updated',
                description="تم تحديث معلومات الحساب",
                details="تم تحديث المعلومات الشخصية"
            )
            
    except Artist.DoesNotExist:
        pass

@receiver(post_save, sender=Release)
def release_activity_logger(sender, instance, created, **kwargs):
    """تسجيل الأنشطة عند إضافة أو تعديل الإصدارات"""
    if created:
        # نشاط رفع إصدار جديد
        artist_name = instance.get_artist_name()
        Activity.objects.create(
            artist=instance.artist,
            activity_type='release_uploaded',
            description=f"تم رفع إصدار جديد: {instance.title}",
            details=f"الفنان: {artist_name} | الحالة: {instance.get_status_display()}"
        )
    else:
        # تحقق من تغيير الحالة
        if hasattr(instance, '_old_status'):
            try:
                old_instance = Release.objects.get(pk=instance.pk)
                if old_instance.status != instance.status:
                    Activity.objects.create(
                        artist=instance.artist,
                        activity_type='status_changed',
                        description=f"تم تغيير حالة الإصدار: {instance.title}",
                        details=f"من {old_instance.get_status_display()} إلى {instance.get_status_display()}"
                    )
            except Release.DoesNotExist:
                pass

@receiver(pre_save, sender=Release)
def store_old_status(sender, instance, **kwargs):
    """حفظ الحالة القديمة للمقارنة"""
    if instance.pk:
        try:
            old_instance = Release.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
        except Release.DoesNotExist:
            pass

from .models import LabelArtist

@receiver(post_save, sender=LabelArtist)
def label_artist_activity_logger(sender, instance, created, **kwargs):
    """تسجيل نشاط عند إضافة فنان جديد لشركة التسجيلات"""
    if created:
        Activity.objects.create(
            artist=instance.label,
            activity_type='label_artist_added',
            description=f"تم إضافة فنان جديد: {instance.artist_name}",
            details=f"تمت إضافة الفنان {instance.artist_name} إلى قائمة فناني الشركة"
        )