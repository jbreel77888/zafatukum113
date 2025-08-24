from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
import json

class Artist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="المستخدم")
    display_name = models.CharField(max_length=150, verbose_name="اسم الفنان/الشركة")
    phone = models.CharField(max_length=20, blank=True, verbose_name="رقم الهاتف")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنضمام")
    is_active = models.BooleanField(default=True, verbose_name="نشط")
    account_type = models.CharField(
        max_length=20, 
        choices=[('artist', 'فنان'), ('label', 'شركة تسجيلات')],
        default='artist',
        verbose_name="نوع الحساب"
    )
    
    def __str__(self):
        return f"{self.display_name} ({self.user.username})"
    
    class Meta:
        verbose_name = "فنان"
        verbose_name_plural = "الفنانين"
        ordering = ['-created_at']

class LabelArtist(models.Model):
    label = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='managed_artists')
    artist_name = models.CharField(max_length=150, verbose_name="اسم الفنان")
    artist_bio = models.TextField(blank=True, verbose_name="نبذة عن الفنان")
    phone = models.CharField(max_length=20, blank=True, verbose_name="رقم الهاتف")
    email = models.EmailField(blank=True, verbose_name="البريد الإلكتروني")
    is_active = models.BooleanField(default=True, verbose_name="نشط")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإضافة")
    
    def __str__(self):
        return f"{self.artist_name} - {self.label.display_name}"
    
    class Meta:
        verbose_name = "فنان تحت إدارة شركة"
        verbose_name_plural = "فنانين تحت إدارة الشركات"

class SecondaryArtist(models.Model):
    """فنانين ثانويين يمكن إضافتهم للإصدارات"""
    owner = models.ForeignKey(Artist, on_delete=models.CASCADE, verbose_name="صاحب الحساب")
    name = models.CharField(max_length=150, verbose_name="اسم الفنان")
    role = models.CharField(max_length=100, verbose_name="الدور", help_text="مغني، عازف جيتار، كورال، إلخ")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "فنان ثانوي"
        verbose_name_plural = "فنانين ثانويين"
        unique_together = [['owner', 'name', 'role']]

class Release(models.Model):
    RELEASE_TYPES = [
        ('single', 'إصدار فردي'),
        ('album', 'ألبوم'),
    ]
    
    PRIMARY_GENRES = [
        ('alternative', 'البديل'),
        ('blues', 'البلوز'),
        ('children', 'أطفال'),
        ('christian', 'مسيحي'),
        ('classical', 'كلاسيكي'),
        ('country', 'ريفي'),
        ('dance', 'رقص'),
        ('electronic', 'إلكتروني'),
        ('folk', 'شعبي'),
        ('hip_hop', 'هيب هوب'),
        ('jazz', 'جاز'),
        ('latin', 'لاتيني'),
        ('new_age', 'العصر الجديد'),
        ('pop', 'بوب'),
        ('r_and_b', 'آر أند بي'),
        ('reggae', 'ريغي'),
        ('rock', 'روك'),
        ('world', 'عالمي'),
        ('arabic', 'عربي'),
        ('islamic', 'إسلامي'),
    ]
    
    SECONDARY_GENRES = [
        ('acoustic', 'أكوستك'),
        ('ambient', 'أمبينت'),
        ('ballad', 'بالاد'),
        ('experimental', 'تجريبي'),
        ('instrumental', 'موسيقى آلة'),
        ('live', 'حي'),
        ('remix', 'ريمكس'),
        ('traditional', 'تقليدي'),
        ('wedding', 'زفاف'),
        ('religious', 'ديني'),
    ]
    
    LANGUAGES = [
        ('ar', 'العربية'),
        ('en', 'الإنجليزية'),
        ('fr', 'الفرنسية'),
        ('es', 'الإسبانية'),
        ('de', 'الألمانية'),
        ('it', 'الإيطالية'),
        ('pt', 'البرتغالية'),
        ('ru', 'الروسية'),
        ('ja', 'اليابانية'),
        ('ko', 'الكورية'),
        ('zh', 'الصينية'),
        ('hi', 'الهندية'),
        ('ur', 'الأردية'),
        ('fa', 'الفارسية'),
        ('tr', 'التركية'),
        ('he', 'العبرية'),
        ('sw', 'السواحيلية'),
        ('am', 'الأمهرية'),
        ('bn', 'البنغالية'),
        ('ta', 'التاميلية'),
        ('te', 'التيلوغو'),
        ('mr', 'الماراثي'),
        ('gu', 'الغوجاراتية'),
        ('kn', 'الكانادا'),
        ('ml', 'المالايالامية'),
        ('pa', 'البنجابية'),
        ('or', 'الأوريا'),
        ('as', 'الآسامية'),
        ('instrumental', 'موسيقى آلة بلا كلمات'),
    ]
    
    COUNTRIES = [
        ('worldwide', 'جميع أنحاء العالم'),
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
        ('IN', 'الهند'),
        ('PK', 'باكستان'),
        ('BD', 'بنغلاديش'),
        ('MY', 'ماليزيا'),
        ('ID', 'إندونيسيا'),
    ]
    
    PLATFORMS = [
        ('spotify', 'Spotify'),
        ('apple_music', 'Apple Music'),
        ('youtube_music', 'YouTube Music'),
        ('amazon_music', 'Amazon Music'),
        ('deezer', 'Deezer'),
        ('tidal', 'TIDAL'),
        ('anghami', 'Anghami'),
        ('soundcloud', 'SoundCloud'),
        ('bandcamp', 'Bandcamp'),
        ('pandora', 'Pandora'),
        ('iheartradio', 'iHeartRadio'),
        ('napster', 'Napster'),
        ('7digital', '7digital'),
        ('beatport', 'Beatport'),
        ('traxsource', 'Traxsource'),
        ('juno_download', 'Juno Download'),
        ('boomplay', 'Boomplay'),
        ('audiomack', 'Audiomack'),
        ('jiosaavn', 'JioSaavn'),
        ('gaana', 'Gaana'),
        ('wynk', 'Wynk Music'),
        ('resso', 'Resso'),
        ('yandex', 'Yandex Music'),
        ('vk_music', 'VK Music'),
    ]

    # معلومات أساسية
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, verbose_name="صاحب الحساب")
    release_type = models.CharField(max_length=20, choices=RELEASE_TYPES, default='single', verbose_name="نوع الإصدار")
    title = models.CharField(max_length=200, verbose_name="عنوان الإصدار")
    version_info = models.CharField(max_length=100, blank=True, verbose_name="بيانات النسخة")
    
    # الفنانين الأساسيين
    primary_artists = models.TextField(verbose_name="الفنانين الأساسيين", help_text="JSON array of artist names")
    
    # معلومات أساسية أخرى
    language = models.CharField(max_length=20, choices=LANGUAGES, verbose_name="لغة الإصدار")
    primary_genre = models.CharField(max_length=50, choices=PRIMARY_GENRES, verbose_name="النوع الأساسي")
    secondary_genre = models.CharField(max_length=50, choices=SECONDARY_GENRES, blank=True, verbose_name="النوع الثانوي")
    release_date = models.DateField(verbose_name="تاريخ الإصدار")
    
    # تاريخ الإصدار الأصلي
    previously_released = models.BooleanField(default=False, verbose_name="هل تم إصداره مسبقاً؟")
    original_release_date = models.DateField(null=True, blank=True, verbose_name="تاريخ الإصدار الأصلي")
    
    # معلومات الحقوق
    label_name = models.CharField(max_length=200, verbose_name="اسم الليبل")
    copyright_owner = models.CharField(max_length=200, verbose_name="صاحب الحقوق")
    
    # التوزيع الجغرافي
    distribution_countries = models.TextField(verbose_name="دول التوزيع", help_text="JSON array of country codes")
    
    # منصات التوزيع
    selected_platforms = models.TextField(verbose_name="منصات التوزيع", help_text="JSON array of platform codes")
    
    # الفنانين الثانويين
    secondary_artists_data = models.TextField(blank=True, verbose_name="بيانات الفنانين الثانويين", help_text="JSON data")
    
    # معلومات الإنتاج
    composer = models.CharField(max_length=200, blank=True, verbose_name="الملحن")
    lyricist = models.CharField(max_length=200, blank=True, verbose_name="الشاعر/كاتب الكلمات")
    producer = models.CharField(max_length=200, blank=True, verbose_name="المنتج")
    
    # حقوق وإذونات
    owns_all_rights = models.BooleanField(default=False, verbose_name="أملك كافة الحقوق")
    is_cover_remix = models.BooleanField(default=False, verbose_name="نسخة مقتبسة/مشتقة/ريمكس")
    
    # كلمات الأغنية
    has_lyrics = models.BooleanField(default=False, verbose_name="يحتوي على كلمات")
    lyrics = models.TextField(blank=True, verbose_name="كلمات الأغنية")
    
    # أكواد اختيارية
    upc_code = models.CharField(max_length=50, blank=True, verbose_name="رمز UPC")
    isrc_code = models.CharField(max_length=50, blank=True, verbose_name="رمز ISRC")
    
    # ملفات
    audio_file = models.FileField(upload_to='releases/audio/', null=True, blank=True, verbose_name="الملف الصوتي")
    artwork = models.ImageField(upload_to='releases/artwork/', null=True, blank=True, verbose_name="غلاف الإصدار")
    
    # معلومات النظام
    status = models.CharField(max_length=20, default='draft', verbose_name="الحالة")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def get_primary_artists_list(self):
        try:
            return json.loads(self.primary_artists)
        except:
            return []
    
    def set_primary_artists_list(self, artists_list):
        self.primary_artists = json.dumps(artists_list, ensure_ascii=False)
    
    def get_distribution_countries_list(self):
        try:
            return json.loads(self.distribution_countries)
        except:
            return []
    
    def set_distribution_countries_list(self, countries_list):
        self.distribution_countries = json.dumps(countries_list)
    
    def get_selected_platforms_list(self):
        try:
            return json.loads(self.selected_platforms)
        except:
            return []
    
    def set_selected_platforms_list(self, platforms_list):
        self.selected_platforms = json.dumps(platforms_list)
    
    def get_secondary_artists_data(self):
        try:
            return json.loads(self.secondary_artists_data)
        except:
            return []
    
    def set_secondary_artists_data(self, data):
        self.secondary_artists_data = json.dumps(data, ensure_ascii=False)
    
    def get_full_title(self):
        """إرجاع العنوان الكامل مع بيانات النسخة"""
        if self.version_info:
            return f"{self.title} ({self.version_info})"
        return self.title
    
    def __str__(self):
        return self.get_full_title()
    
    class Meta:
        verbose_name = "إصدار"
        verbose_name_plural = "الإصدارات"
        ordering = ['-created_at']

# باقي النماذج الأصلية
class Statistics(models.Model):
    artist = models.OneToOneField(Artist, on_delete=models.CASCADE, verbose_name="الفنان")
    total_streams = models.BigIntegerField(default=0, verbose_name="إجمالي الاستماعات")
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="إجمالي الأرباح ($)")
    monthly_streams = models.BigIntegerField(default=0, verbose_name="استماعات هذا الشهر")
    monthly_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="أرباح هذا الشهر ($)")
    growth_percentage = models.FloatField(default=0.0, verbose_name="نسبة النمو الشهري (%)")
    last_updated = models.DateTimeField(auto_now=True, verbose_name="آخر تحديث")
    
    class Meta:
        verbose_name = "إحصائيات فنان"
        verbose_name_plural = "إحصائيات الفنانين"

class Earnings(models.Model):
    PLATFORM_CHOICES = [
        ('spotify', 'Spotify'),
        ('apple_music', 'Apple Music'),
        ('youtube_music', 'YouTube Music'),
        ('anghami', 'Anghami'),
        ('deezer', 'Deezer'),
        ('tidal', 'Tidal'),
        ('other', 'أخرى'),
    ]
    
    release = models.ForeignKey(Release, on_delete=models.CASCADE, verbose_name="الإصدار")
    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, verbose_name="المنصة")
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="المبلغ ($)")
    streams_count = models.IntegerField(default=0, verbose_name="عدد الاستماعات")
    period_start = models.DateField(verbose_name="بداية الفترة")
    period_end = models.DateField(verbose_name="نهاية الفترة")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإضافة")
    notes = models.TextField(blank=True, verbose_name="ملاحظات")
    
    class Meta:
        verbose_name = "أرباح"
        verbose_name_plural = "سجل الأرباح"
        ordering = ['-created_at']

class Activity(models.Model):
    ACTIVITY_TYPES = [
        ('release_uploaded', '📤 رفع إصدار جديد'),
        ('status_changed', '🔄 تغيير حالة الإصدار'),
        ('payment_added', '💰 إضافة دفعة'),
        ('stats_updated', '📊 تحديث الإحصائيات'),
        ('artist_registered', '👤 تسجيل فنان جديد'),
        ('label_artist_added', '👥 إضافة فنان جديد'),
    ]
    
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, verbose_name="الفنان")
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES, verbose_name="نوع النشاط")
    description = models.CharField(max_length=255, verbose_name="الوصف")
    details = models.TextField(blank=True, verbose_name="التفاصيل")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="الوقت")
    
    class Meta:
        verbose_name = "نشاط"
        verbose_name_plural = "سجل الأنشطة"
        ordering = ['-timestamp']