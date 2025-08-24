# dashboard/views.py - محدث مع إضافة الإصدار
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import json
import os
from datetime import datetime, date
from PIL import Image
import mutagen
from mutagen.wave import WAVE

from .models import Release, Statistics, Earnings, Activity, Artist, LabelArtist, SecondaryArtist

@login_required
def home_view(request):
    """لوحة التحكم الرئيسية"""
    try:
        artist = Artist.objects.get(user=request.user)
    except Artist.DoesNotExist:
        from users.models import Profile
        profile = getattr(request.user, 'profile', None)
        artist = Artist.objects.create(
            user=request.user,
            display_name=profile.display_name if profile else request.user.username,
            phone=profile.phone if profile else '',
            account_type=profile.account_type if profile else 'artist'
        )
    
    # الحصول على الإحصائيات
    statistics, created = Statistics.objects.get_or_create(artist=artist)
    
    # بيانات الإحصائيات
    stats = {
        "total_earnings": float(statistics.total_earnings),
        "total_streams": statistics.total_streams,
        "monthly_earnings": float(statistics.monthly_earnings),
        "growth_percentage": statistics.growth_percentage,
    }
    
    # آخر الأنشطة
    activities = Activity.objects.filter(artist=artist).order_by('-timestamp')[:5]
    
    # الإصدارات
    releases = Release.objects.filter(artist=artist).order_by('-created_at')
    
    # إحصائيات سريعة
    release_stats = {
        'total': releases.count(),
        'pending': releases.filter(status__in=['draft', 'pending']).count(),
        'live': releases.filter(status='live').count(),
    }
    # Build a safe list using existing DB columns so templates don't touch missing fields
    releases_qs = Release.objects.filter(artist=artist).order_by('-id').values(
        'title', 'created_at', 'status', 'selected_platforms', 'primary_genre', 'secondary_genre'
    )
    releases = []
    for r in releases_qs:
        title = r.get('title')
        upload_date = r.get('created_at')
        raw_platforms = r.get('selected_platforms') or ''
        platforms = []
        # selected_platforms is stored as JSON string on the model helpers; handle both JSON and legacy comma strings
        if isinstance(raw_platforms, str):
            try:
                platforms = json.loads(raw_platforms)
            except Exception:
                if raw_platforms.strip():
                    platforms = [p.strip() for p in raw_platforms.split(',') if p.strip()]
                else:
                    platforms = []
        elif isinstance(raw_platforms, (list, tuple)):
            platforms = list(raw_platforms)

        # prefer primary_genre, fall back to secondary
        genre = r.get('primary_genre') or r.get('secondary_genre')

        releases.append({
            'title': title,
            'upload_date': upload_date,
            'status': r.get('status', ''),
            'platforms': platforms,
            'genre': genre,
            'admin_notes': '',
        })
    
    context = {
        "artist": artist,
        "stats": stats,
        "activities": activities,
        "releases": releases,
        "release_stats": release_stats,
    }
    return render(request, "dashboard/home.html", context)

@login_required
def add_release_view(request):
    """واجهة إضافة إصدار جديد"""
    try:
        artist = Artist.objects.get(user=request.user)
    except Artist.DoesNotExist:
        messages.error(request, 'حدث خطأ في الوصول لحسابك')
        return redirect('dashboard_home')
    
    if request.method == 'POST':
        return handle_release_submission(request, artist)
    
    # الحصول على الفنانين المتاحين للحساب
    available_artists = []
    
    if artist.account_type == 'label':
        # شركة تسجيلات - جلب الفنانين المسجلين
        label_artists = LabelArtist.objects.filter(label=artist, is_active=True)
        available_artists = [{'value': la.artist_name, 'label': la.artist_name} for la in label_artists]
    else:
        # فنان فردي
        available_artists = [{'value': artist.display_name, 'label': artist.display_name}]
    
    # الحصول على الفنانين الثانويين المحفوظين سابقاً
    secondary_artists = SecondaryArtist.objects.filter(owner=artist).values('name', 'role').distinct()
    
    context = {
        'artist': artist,
        'available_artists': available_artists,
        'secondary_artists': list(secondary_artists),
    }
    
    return render(request, 'dashboard/add_release.html', context)

def handle_release_submission(request, artist):
    """معالجة إرسال نموذج الإصدار"""
    try:
        # استخراج البيانات من النموذج
        data = extract_form_data(request)
        
        # التحقق من صحة البيانات
        errors = validate_release_data(data, request.FILES)
        
        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'dashboard/add_release.html', {'artist': artist})
        
        # معالجة الملفات
        audio_file = handle_audio_file(request.FILES.get('audio_file'))
        artwork_file = handle_artwork_file(request.FILES.get('artwork'))
        
        if not audio_file or not artwork_file:
            messages.error(request, 'حدث خطأ في معالجة الملفات')
            return render(request, 'dashboard/add_release.html', {'artist': artist})
        
        # إنشاء الإصدار
        release = create_release(artist, data, audio_file, artwork_file)
        
        # حفظ الفنانين الثانويين الجدد
        save_secondary_artists(artist, data.get('secondary_artists', []))
        
        # تسجيل النشاط
        Activity.objects.create(
            artist=artist,
            activity_type='release_uploaded',
            description=f"تم رفع إصدار جديد: {release.get_full_title()}",
            details=f"حالة الإصدار: مسودة - في انتظار المراجعة"
        )
        
        messages.success(request, 'تم رفع الإصدار بنجاح! سيتم مراجعته خلال 24-48 ساعة.')
        return redirect('dashboard_home')
        
    except Exception as e:
        messages.error(request, f'حدث خطأ غير متوقع: {str(e)}')
        return render(request, 'dashboard/add_release.html', {'artist': artist})

def extract_form_data(request):
    """استخراج البيانات من النموذج"""
    data = {
    'release_type': request.POST.get('release_type', 'single'),
        'title': request.POST.get('title', '').strip(),
        'version_info': request.POST.get('version_info', '').strip(),
        'primary_artists': request.POST.getlist('primary_artists[]'),
        'language': request.POST.get('language'),
        'primary_genre': request.POST.get('primary_genre'),
        'secondary_genre': request.POST.get('secondary_genre', ''),
        'release_date': request.POST.get('release_date'),
        'previously_released': request.POST.get('previously_released') == 'yes',
        'original_release_date': request.POST.get('original_release_date') if request.POST.get('previously_released') == 'yes' else None,
        'label_name': request.POST.get('label_name', '').strip(),
        'copyright_owner': request.POST.get('copyright_owner', '').strip(),
        'distribution_type': request.POST.get('distribution_type', 'worldwide'),
        'selected_countries': request.POST.getlist('countries[]') if request.POST.get('distribution_type') == 'specific' else ['worldwide'],
        'selected_platforms': get_selected_platforms(request),
        'composer': request.POST.get('composer', '').strip(),
        'lyricist': request.POST.get('lyricist', '').strip(),
        'producer': request.POST.get('producer', '').strip(),
        'owns_all_rights': request.POST.get('owns_all_rights') == 'yes',
        'is_cover_remix': request.POST.get('is_cover_remix') == 'yes',
        'has_lyrics': request.POST.get('has_lyrics') == 'yes',
        'lyrics': request.POST.get('lyrics', '').strip() if request.POST.get('has_lyrics') == 'yes' else '',
        'upc_code': request.POST.get('upc_code', '').strip(),
        'isrc_code': request.POST.get('isrc_code', '').strip(),
        'secondary_artists': extract_secondary_artists(request),
    }
    
    return data

def get_selected_platforms(request):
    """استخراج المنصات المختارة"""
    # في واقع الأمر، سيتم إرسال هذه البيانات عبر JavaScript
    # لكن يمكن أيضاً معالجتها من النموذج التقليدي
    selected = []
    platforms = [
        'spotify', 'apple_music', 'youtube_music', 'anghami', 'amazon_music',
        'deezer', 'tidal', 'soundcloud', 'bandcamp', 'pandora'
    ]
    
    for platform in platforms:
        if request.POST.get(f'platform_{platform}'):
            selected.append(platform)
    
    # إذا لم يتم تحديد أي منصة، استخدم المنصات الأساسية
    if not selected:
        selected = ['spotify', 'apple_music', 'youtube_music', 'anghami']
    
    return selected

def extract_secondary_artists(request):
    """استخراج بيانات الفنانين الثانويين"""
    secondary_artists = []
    names = request.POST.getlist('secondary_artist_name[]')
    roles = request.POST.getlist('secondary_artist_role[]')
    
    for i, name in enumerate(names):
        if name.strip() and i < len(roles) and roles[i].strip():
            secondary_artists.append({
                'name': name.strip(),
                'role': roles[i].strip()
            })
    
    return secondary_artists

def validate_release_data(data, files):
    """التحقق من صحة بيانات الإصدار"""
    errors = []
    
    # التحقق من البيانات الأساسية
    if not data['title'] or len(data['title']) < 2:
        errors.append('يرجى إدخال اسم صحيح للإصدار (حرفين على الأقل)')
    
    if not data['primary_artists'] or not any(artist.strip() for artist in data['primary_artists']):
        errors.append('يرجى اختيار فنان أساسي واحد على الأقل')
    
    if not data['language']:
        errors.append('يرجى اختيار لغة الإصدار')
    
    if not data['primary_genre']:
        errors.append('يرجى اختيار النوع الأساسي للإصدار')
    
    if not data['release_date']:
        errors.append('يرجى تحديد تاريخ الإصدار')
    else:
        try:
            release_date = datetime.strptime(data['release_date'], '%Y-%m-%d').date()
            if release_date < date.today():
                errors.append('يجب أن يكون تاريخ الإصدار اليوم أو في المستقبل')
        except ValueError:
            errors.append('تاريخ الإصدار غير صحيح')
    
    if data['previously_released'] and not data['original_release_date']:
        errors.append('يرجى تحديد تاريخ الإصدار الأصلي')
    
    if not data['label_name']:
        errors.append('يرجى إدخال اسم الليبل')
    
    if not data['copyright_owner']:
        errors.append('يرجى إدخال اسم صاحب الحقوق')
    
    if not data['selected_platforms']:
        errors.append('يرجى اختيار منصة واحدة على الأقل للتوزيع')
    
    if data['distribution_type'] == 'specific' and not data['selected_countries']:
        errors.append('يرجى اختيار دولة واحدة على الأقل للتوزيع')
    
    # التحقق من الملفات
    if not files.get('audio_file'):
        errors.append('يرجى رفع الملف الصوتي')
    elif not files['audio_file'].name.lower().endswith('.wav'):
        errors.append('يجب أن يكون الملف الصوتي بتنسيق WAV')
    
    if not files.get('artwork'):
        errors.append('يرجى رفع غلاف الإصدار')
    elif not files['artwork'].content_type.startswith('image/'):
        errors.append('يجب أن يكون الغلاف ملف صورة صحيح')
    
    return errors

def handle_audio_file(audio_file):
    """معالجة الملف الصوتي"""
    if not audio_file:
        return None
    
    try:
        # التحقق من تنسيق الملف
        if not audio_file.name.lower().endswith('.wav'):
            return None
        
        # التحقق من صحة الملف باستخدام mutagen
        try:
            audio_info = WAVE(audio_file)
            duration = audio_info.info.length
            
            # التحقق من المدة (يجب أن تكون أكثر من 10 ثوانِ وأقل من 20 دقيقة)
            if duration < 10 or duration > 1200:
                return None
                
        except Exception:
            return None
        
        # حفظ الملف
        file_path = f"releases/audio/{datetime.now().strftime('%Y/%m/')}{audio_file.name}"
        saved_path = default_storage.save(file_path, audio_file)
        
        return saved_path
        
    except Exception as e:
        print(f"Error handling audio file: {e}")
        return None

def handle_artwork_file(artwork_file):
    """معالجة ملف الغلاف"""
    if not artwork_file:
        return None
    
    try:
        # فتح الصورة للتحقق من صحتها
        image = Image.open(artwork_file)
        
        # التحقق من الأبعاد (يفضل 3000x3000 أو أكبر، على الأقل 1000x1000)
        width, height = image.size
        if width < 1000 or height < 1000:
            return None
        
        # التحقق من نسبة العرض إلى الارتفاع (يجب أن تكون مربعة)
        if abs(width - height) > min(width, height) * 0.1:  # السماح بفرق 10%
            return None
        
        # تحسين الصورة إذا لزم الأمر
        if width > 3000 or height > 3000:
            # تغيير حجم الصورة إلى 3000x3000
            image = image.resize((3000, 3000), Image.Resampling.LANCZOS)
        
        # تحويل إلى RGB إذا لزم الأمر
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # حفظ الصورة المحسنة
        file_path = f"releases/artwork/{datetime.now().strftime('%Y/%m/')}{artwork_file.name}"
        
        # حفظ كـ JPEG بجودة عالية
        import io
        img_io = io.BytesIO()
        image.save(img_io, format='JPEG', quality=95, optimize=True)
        img_content = ContentFile(img_io.getvalue())
        
        saved_path = default_storage.save(file_path, img_content)
        return saved_path
        
    except Exception as e:
        print(f"Error handling artwork file: {e}")
        return None

def create_release(artist, data, audio_file_path, artwork_file_path):
    """إنشاء سجل الإصدار في قاعدة البيانات"""
    
    release = Release.objects.create(
        artist=artist,
        release_type=data.get('release_type', 'single'),
        title=data['title'],
        version_info=data['version_info'],
        language=data['language'],
        primary_genre=data['primary_genre'],
        secondary_genre=data['secondary_genre'],
        release_date=data['release_date'],
        previously_released=data['previously_released'],
        original_release_date=data['original_release_date'],
        label_name=data['label_name'],
        copyright_owner=data['copyright_owner'],
        composer=data['composer'],
        lyricist=data['lyricist'],
        producer=data['producer'],
        owns_all_rights=data['owns_all_rights'],
        is_cover_remix=data['is_cover_remix'],
        has_lyrics=data['has_lyrics'],
        lyrics=data['lyrics'],
        upc_code=data['upc_code'],
        isrc_code=data['isrc_code'],
        audio_file=audio_file_path,
        artwork=artwork_file_path,
        status='draft'  # حالة مسودة في البداية
    )
    
    # حفظ البيانات المعقدة كـ JSON
    release.set_primary_artists_list([artist.strip() for artist in data['primary_artists'] if artist.strip()])
    release.set_distribution_countries_list(data['selected_countries'])
    release.set_selected_platforms_list(data['selected_platforms'])
    release.set_secondary_artists_data(data['secondary_artists'])
    
    release.save()
    return release

def save_secondary_artists(artist, secondary_artists_data):
    """حفظ الفنانين الثانويين الجدد"""
    for artist_data in secondary_artists_data:
        SecondaryArtist.objects.get_or_create(
            owner=artist,
            name=artist_data['name'],
            role=artist_data['role']
        )

@login_required
def release_detail_view(request, release_id):
    """عرض تفاصيل إصدار محدد"""
    try:
        artist = Artist.objects.get(user=request.user)
        release = get_object_or_404(Release, id=release_id, artist=artist)
        
        context = {
            'artist': artist,
            'release': release,
        }
        
        return render(request, 'dashboard/release_detail.html', context)
        
    except Artist.DoesNotExist:
        messages.error(request, 'حدث خطأ في الوصول لحسابك')
        return redirect('dashboard_home')

@login_required
def get_artist_secondary_artists(request):
    """API لجلب الفنانين الثانويين المحفوظين"""
    try:
        artist = Artist.objects.get(user=request.user)
        secondary_artists = SecondaryArtist.objects.filter(owner=artist).values('name', 'role')
        return JsonResponse({'artists': list(secondary_artists)})
    except:
        return JsonResponse({'artists': []})