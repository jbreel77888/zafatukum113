# ملف إعداد قاعدة البيانات الكاملة لمشروع زفاتكم
# management/commands/setup_database.py

import os
import django
from datetime import datetime, timedelta, date
from decimal import Decimal
import random

# إعداد Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zafatukum.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Profile
from dashboard.models import Artist, Release, Statistics, Earnings, Activity

class DatabaseSetup:
    def __init__(self):
        self.users_data = []
        self.artists_data = []
        self.releases_data = []
        self.stats_data = []
        self.earnings_data = []
        self.activities_data = []

    def create_admin_user(self):
        """إنشاء مستخدم الإدارة"""
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@zafatukum.com',
                password='admin123',
                first_name='مدير',
                last_name='النظام'
            )
            print("✅ تم إنشاء مستخدم الإدارة - admin/admin123")
            return admin_user
        else:
            print("ℹ️ مستخدم الإدارة موجود بالفعل")
            return User.objects.get(username='admin')

    def create_sample_users_and_artists(self):
        """إنشاء مستخدمين وفنانين تجريبيين"""
        sample_artists = [
            {
                'username': 'mohammed_al_salem',
                'email': 'mohammed@zafatukum.com',
                'password': 'password123',
                'display_name': 'محمد السالم',
                'phone': '+966501234567'
            },
            {
                'username': 'sara_music',
                'email': 'sara@zafatukum.com', 
                'password': 'password123',
                'display_name': 'سارة للإنتاج الموسيقي',
                'phone': '+966507654321'
            },
            {
                'username': 'khalid_voice',
                'email': 'khalid@zafatukum.com',
                'password': 'password123', 
                'display_name': 'خالد الصوت الذهبي',
                'phone': '+966509876543'
            },
            {
                'username': 'nour_melodies',
                'email': 'nour@zafatukum.com',
                'password': 'password123',
                'display_name': 'نور الألحان',
                'phone': '+966502468135'
            },
            {
                'username': 'wedding_sounds',
                'email': 'wedding@zafatukum.com',
                'password': 'password123',
                'display_name': 'أصوات الأفراح',
                'phone': '+966505555555'
            }
        ]

        created_artists = []
        
        for artist_data in sample_artists:
            # إنشاء المستخدم
            if not User.objects.filter(username=artist_data['username']).exists():
                user = User.objects.create_user(
                    username=artist_data['username'],
                    email=artist_data['email'],
                    password=artist_data['password']
                )
                
                # إنشاء الملف الشخصي
                profile, created = Profile.objects.get_or_create(
                    user=user,
                    defaults={
                        'display_name': artist_data['display_name'],
                        'phone': artist_data['phone']
                    }
                )
                
                # إنشاء ملف الفنان
                artist, created = Artist.objects.get_or_create(
                    user=user,
                    defaults={
                        'display_name': artist_data['display_name'],
                        'phone': artist_data['phone'],
                        'is_active': True
                    }
                )
                
                created_artists.append(artist)
                print(f"✅ تم إنشاء الفنان: {artist_data['display_name']}")
            else:
                user = User.objects.get(username=artist_data['username'])
                artist = Artist.objects.get(user=user)
                created_artists.append(artist)
                print(f"ℹ️ الفنان موجود بالفعل: {artist_data['display_name']}")
        
        return created_artists

    def create_sample_releases(self, artists):
        """إنشاء إصدارات تجريبية"""
        sample_releases = [
            # إصدارات محمد السالم
            {
                'artist_index': 0,
                'releases': [
                    {
                        'title': 'زفة العروس الملكية',
                        'status': 'live',
                        'genre': 'زفات',
                        'duration': '3:45',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami, Deezer',
                        'admin_notes': 'إصدار ممتاز، حقق نجاح كبير'
                    },
                    {
                        'title': 'أهلاً بالعريس',
                        'status': 'live',
                        'genre': 'زفات',
                        'duration': '4:20',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami',
                        'admin_notes': ''
                    },
                    {
                        'title': 'ليلة الحناء',
                        'status': 'sent',
                        'genre': 'زفات',
                        'duration': '3:12',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami, Deezer, Tidal',
                        'admin_notes': 'تم إرساله للمنصات، في انتظار النشر'
                    }
                ]
            },
            # إصدارات سارة للإنتاج الموسيقي
            {
                'artist_index': 1,
                'releases': [
                    {
                        'title': 'دخلة العروس الأميرة',
                        'status': 'live',
                        'genre': 'زفات',
                        'duration': '5:00',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami',
                        'admin_notes': 'من أفضل الإصدارات هذا العام'
                    },
                    {
                        'title': 'مبروك للعريس والعروس',
                        'status': 'approved',
                        'genre': 'زفات',
                        'duration': '3:30',
                        'language': 'عربي', 
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami, Deezer',
                        'admin_notes': 'مُعتمد وجاهز للإرسال'
                    }
                ]
            },
            # إصدارات خالد الصوت الذهبي
            {
                'artist_index': 2,
                'releases': [
                    {
                        'title': 'زفة خليجية راقية',
                        'status': 'live',
                        'genre': 'زفات خليجية',
                        'duration': '4:15',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami, Deezer',
                        'admin_notes': 'نجح بقوة في المنطقة الخليجية'
                    },
                    {
                        'title': 'عرس البحرين',
                        'status': 'review',
                        'genre': 'زفات خليجية',
                        'duration': '3:55',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami',
                        'admin_notes': 'قيد المراجعة النهائية'
                    }
                ]
            },
            # إصدارات نور الألحان
            {
                'artist_index': 3,
                'releases': [
                    {
                        'title': 'أجمل عروس',
                        'status': 'live',
                        'genre': 'زفات عربية',
                        'duration': '3:40',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami',
                        'admin_notes': 'أداء متميز وإنتاج عالي الجودة'
                    },
                    {
                        'title': 'فرحة القلوب',
                        'status': 'pending',
                        'genre': 'زفات عربية', 
                        'duration': '4:05',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music',
                        'admin_notes': 'وصل حديثاً، سيتم المراجعة قريباً'
                    }
                ]
            },
            # إصدارات أصوات الأفراح
            {
                'artist_index': 4,
                'releases': [
                    {
                        'title': 'مجموعة زفات 2024',
                        'status': 'live',
                        'genre': 'مجموعة زفات',
                        'duration': '15:30',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami, Deezer, Tidal',
                        'admin_notes': 'مجموعة شاملة من أجمل الزفات'
                    },
                    {
                        'title': 'زفة العزاز والكرامة',
                        'status': 'revision',
                        'genre': 'زفات',
                        'duration': '4:25',
                        'language': 'عربي',
                        'platforms': 'Spotify, Apple Music, YouTube Music, Anghami',
                        'admin_notes': 'يحتاج تعديلات بسيطة في الجودة الصوتية'
                    }
                ]
            }
        ]

        created_releases = []
        
        for artist_releases in sample_releases:
            artist = artists[artist_releases['artist_index']]
            
            for release_data in artist_releases['releases']:
                # تاريخ رفع عشوائي في آخر 6 شهور
                upload_date = datetime.now() - timedelta(days=random.randint(1, 180))
                
                release, created = Release.objects.get_or_create(
                    title=release_data['title'],
                    artist=artist,
                    defaults={
                        'status': release_data['status'],
                        'genre': release_data['genre'],
                        'duration': release_data['duration'],
                        'language': release_data['language'],
                        'platforms': release_data['platforms'],
                        'admin_notes': release_data['admin_notes'],
                        'upload_date': upload_date
                    }
                )
                
                if created:
                    # تحديث تاريخ الرفع
                    release.upload_date = upload_date
                    release.save()
                    created_releases.append(release)
                    print(f"✅ تم إنشاء الإصدار: {release_data['title']} للفنان {artist.display_name}")
                else:
                    created_releases.append(release)
                    print(f"ℹ️ الإصدار موجود بالفعل: {release_data['title']}")
        
        return created_releases

    def create_statistics(self, artists):
        """إنشاء إحصائيات للفنانين"""
        stats_data = [
            {
                'total_streams': 2450000,
                'total_earnings': Decimal('12847.50'),
                'monthly_streams': 185000,
                'monthly_earnings': Decimal('1205.75'),
                'growth_percentage': 15.3
            },
            {
                'total_streams': 1875000,
                'total_earnings': Decimal('9623.25'),
                'monthly_streams': 142000,
                'monthly_earnings': Decimal('895.60'),
                'growth_percentage': 8.7
            },
            {
                'total_streams': 3200000,
                'total_earnings': Decimal('18956.80'),
                'monthly_streams': 245000,
                'monthly_earnings': Decimal('1567.90'),
                'growth_percentage': 22.1
            },
            {
                'total_streams': 1650000,
                'total_earnings': Decimal('8245.30'),
                'monthly_streams': 125000,
                'monthly_earnings': Decimal('743.25'),
                'growth_percentage': -2.4
            },
            {
                'total_streams': 4100000,
                'total_earnings': Decimal('25478.90'),
                'monthly_streams': 298000,
                'monthly_earnings': Decimal('1876.45'),
                'growth_percentage': 18.9
            }
        ]

        for i, artist in enumerate(artists):
            if i < len(stats_data):
                stats, created = Statistics.objects.get_or_create(
                    artist=artist,
                    defaults=stats_data[i]
                )
                if created:
                    print(f"✅ تم إنشاء الإحصائيات للفنان: {artist.display_name}")
                else:
                    # تحديث الإحصائيات الموجودة
                    for key, value in stats_data[i].items():
                        setattr(stats, key, value)
                    stats.save()
                    print(f"🔄 تم تحديث الإحصائيات للفنان: {artist.display_name}")

    def create_earnings(self, releases):
        """إنشاء سجلات الأرباح"""
        platforms = ['spotify', 'apple_music', 'youtube_music', 'anghami', 'deezer', 'tidal']
        
        for release in releases:
            if release.status in ['live', 'sent']:
                # إنشاء أرباح لعدة منصات
                num_platforms = random.randint(2, 4)
                selected_platforms = random.sample(platforms, num_platforms)
                
                for platform in selected_platforms:
                    # إنشاء عدة فترات أرباح
                    for month_back in range(1, 4):
                        period_end = date.today() - timedelta(days=30 * (month_back - 1))
                        period_start = period_end - timedelta(days=30)
                        
                        # حساب الأرباح بناء على المنصة
                        base_streams = random.randint(1000, 15000)
                        
                        platform_multipliers = {
                            'spotify': 0.003,
                            'apple_music': 0.007,
                            'youtube_music': 0.002,
                            'anghami': 0.004,
                            'deezer': 0.005,
                            'tidal': 0.012
                        }
                        
                        amount = Decimal(str(base_streams * platform_multipliers.get(platform, 0.003)))
                        
                        earning, created = Earnings.objects.get_or_create(
                            release=release,
                            platform=platform,
                            period_start=period_start,
                            period_end=period_end,
                            defaults={
                                'amount': amount,
                                'streams_count': base_streams,
                                'notes': f'أرباح شهر {period_start.strftime("%m/%Y")}'
                            }
                        )
                        
                        if created:
                            print(f"💰 تم إنشاء سجل أرباح: {release.title} - {platform} - ${amount}")

    def create_activities(self, artists, releases):
        """إنشاء سجل الأنشطة"""
        activity_types = [
            'release_uploaded',
            'status_changed', 
            'payment_added',
            'stats_updated'
        ]

        for artist in artists:
            # نشاط تسجيل الفنان
            Activity.objects.get_or_create(
                artist=artist,
                activity_type='artist_registered',
                description=f"تم تسجيل الفنان {artist.display_name} في المنصة",
                defaults={
                    'details': 'انضمام جديد للمنصة',
                    'timestamp': artist.created_at
                }
            )

            # أنشطة الإصدارات
            artist_releases = [r for r in releases if r.artist == artist]
            for release in artist_releases:
                # نشاط رفع الإصدار
                Activity.objects.get_or_create(
                    artist=artist,
                    activity_type='release_uploaded',
                    description=f"تم رفع إصدار جديد: {release.title}",
                    defaults={
                        'details': f"الحالة: {release.get_status_display()}",
                        'timestamp': release.upload_date
                    }
                )

                # نشاط تغيير الحالة (إذا كان الإصدار متاح)
                if release.status in ['live', 'sent', 'approved']:
                    activity_time = release.upload_date + timedelta(days=random.randint(1, 7))
                    Activity.objects.get_or_create(
                        artist=artist,
                        activity_type='status_changed',
                        description=f"تم تغيير حالة الإصدار: {release.title}",
                        defaults={
                            'details': f"إلى {release.get_status_display()}",
                            'timestamp': activity_time
                        }
                    )

            # أنشطة إضافية عشوائية
            for _ in range(random.randint(2, 5)):
                activity_type = random.choice(activity_types)
                activity_time = datetime.now() - timedelta(days=random.randint(1, 30))
                
                descriptions = {
                    'payment_added': f"تم إضافة دفعة جديدة بقيمة ${random.randint(100, 1000)}",
                    'stats_updated': "تم تحديث الإحصائيات الشهرية",
                }
                
                if activity_type in descriptions:
                    Activity.objects.get_or_create(
                        artist=artist,
                        activity_type=activity_type,
                        description=descriptions[activity_type],
                        defaults={
                            'timestamp': activity_time
                        }
                    )

        print("✅ تم إنشاء سجل الأنشطة")

    def setup_complete_database(self):
        """إعداد قاعدة البيانات الكاملة"""
        print("🚀 بدء إعداد قاعدة البيانات الكاملة لمشروع زفاتكم...")
        print("=" * 60)

        # 1. إنشاء مستخدم الإدارة
        print("\n1️⃣ إنشاء مستخدم الإدارة...")
        admin_user = self.create_admin_user()

        # 2. إنشاء المستخدمين والفنانين
        print("\n2️⃣ إنشاء المستخدمين والفنانين...")
        artists = self.create_sample_users_and_artists()

        # 3. إنشاء الإصدارات
        print("\n3️⃣ إنشاء الإصدارات...")
        releases = self.create_sample_releases(artists)

        # 4. إنشاء الإحصائيات
        print("\n4️⃣ إنشاء الإحصائيات...")
        self.create_statistics(artists)

        # 5. إنشاء سجلات الأرباح
        print("\n5️⃣ إنشاء سجلات الأرباح...")
        self.create_earnings(releases)

        # 6. إنشاء سجل الأنشطة
        print("\n6️⃣ إنشاء سجل الأنشطة...")
        self.create_activities(artists, releases)

        print("\n" + "=" * 60)
        print("🎉 تم إعداد قاعدة البيانات بنجاح!")
        print("\n📊 ملخص البيانات المُنشأة:")
        print(f"👤 المستخدمين: {User.objects.count()}")
        print(f"🎤 الفنانين: {Artist.objects.count()}")
        print(f"🎵 الإصدارات: {Release.objects.count()}")
        print(f"📈 الإحصائيات: {Statistics.objects.count()}")
        print(f"💰 سجلات الأرباح: {Earnings.objects.count()}")
        print(f"📝 الأنشطة: {Activity.objects.count()}")
        print("\n🔐 بيانات تسجيل الدخول:")
        print("👨‍💼 الإدارة: admin / admin123")
        print("🎤 الفنانون: mohammed_al_salem / password123")
        print("🎤 الفنانون: sara_music / password123")
        print("🎤 الفنانون: khalid_voice / password123")
        print("🎤 الفنانون: nour_melodies / password123") 
        print("🎤 الفنانون: wedding_sounds / password123")


# تشغيل الإعداد
if __name__ == "__main__":
    db_setup = DatabaseSetup()
    db_setup.setup_complete_database()