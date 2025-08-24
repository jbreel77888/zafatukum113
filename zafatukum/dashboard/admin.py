from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import Artist, Release, Statistics, Earnings, Activity

@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'user_username', 'phone', 'total_releases', 'total_earnings_display', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('display_name', 'user__username', 'user__email', 'phone')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('معلومات أساسية', {
            'fields': ('user', 'display_name', 'phone', 'is_active')
        }),
        ('معلومات النظام', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def user_username(self, obj):
        return obj.user.username
    user_username.short_description = 'اسم المستخدم'
    
    def total_releases(self, obj):
        count = obj.release_set.count()
        return f"{count} إصدار"
    total_releases.short_description = 'عدد الإصدارات'
    
    def total_earnings_display(self, obj):
        stats = getattr(obj, 'statistics', None)
        if stats:
            return f"${stats.total_earnings}"
        return "$0.00"
    total_earnings_display.short_description = 'إجمالي الأرباح'

@admin.register(Release)
class ReleaseAdmin(admin.ModelAdmin):
    # Use actual model field names: created_at, primary_genre, selected_platforms
    list_display = ('title', 'artist_name', 'status_badge', 'platforms_short', 'created_at', 'earnings_total')
    list_filter = ('status', 'language', 'primary_genre')
    search_fields = ('title', 'artist__display_name', 'artist__user__username')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('معلومات الإصدار', {
            'fields': ('title', 'artist', 'primary_genre', 'secondary_genre', 'language')
        }),
        ('حالة الإصدار', {
            'fields': ('status', 'selected_platforms', 'admin_notes')
        }),
        ('معلومات النظام', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def artist_name(self, obj):
        return obj.artist.display_name
    artist_name.short_description = 'الفنان'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#fbbf24',
            'review': '#3b82f6', 
            'approved': '#10b981',
            'sent': '#8b5cf6',
            'live': '#059669',
            'rejected': '#ef4444',
            'revision': '#f59e0b'
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 8px; border-radius: 12px; font-size: 11px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'الحالة'
    
    def platforms_short(self, obj):
        try:
            codes = obj.get_selected_platforms_list()
        except Exception:
            codes = []
        # map codes to display names from model PLATFORMS
        platform_map = {c[0]: c[1] for c in Release.PLATFORMS}
        names = [platform_map.get(c, c) for c in codes]
        if not names:
            return '-'
        if len(names) > 3:
            return f"{', '.join(names[:3])}... (+{len(names)-3})"
        return ', '.join(names)
    platforms_short.short_description = 'المنصات'
    
    def earnings_total(self, obj):
        total = obj.earnings_set.aggregate(Sum('amount'))['amount__sum'] or 0
        return f"${total}"
    earnings_total.short_description = 'إجمالي الأرباح'

@admin.register(Statistics)
class StatisticsAdmin(admin.ModelAdmin):
    list_display = ('artist_name', 'total_streams_formatted', 'total_earnings', 'monthly_earnings', 'growth_badge', 'last_updated')
    list_filter = ('last_updated',)
    search_fields = ('artist__display_name', 'artist__user__username')
    
    def artist_name(self, obj):
        return obj.artist.display_name
    artist_name.short_description = 'الفنان'
    
    def total_streams_formatted(self, obj):
        if obj.total_streams >= 1000000:
            return f"{obj.total_streams/1000000:.1f}M"
        elif obj.total_streams >= 1000:
            return f"{obj.total_streams/1000:.1f}K"
        return str(obj.total_streams)
    total_streams_formatted.short_description = 'إجمالي الاستماعات'
    
    def growth_badge(self, obj):
        if obj.growth_percentage > 0:
            return format_html(
                '<span style="color: #10b981; font-weight: bold;">↗ +{:.1f}%</span>',
                obj.growth_percentage
            )
        elif obj.growth_percentage < 0:
            return format_html(
                '<span style="color: #ef4444; font-weight: bold;">↘ {:.1f}%</span>',
                obj.growth_percentage
            )
        return format_html('<span style="color: #6b7280;">→ 0%</span>')
    growth_badge.short_description = 'النمو الشهري'

@admin.register(Earnings)
class EarningsAdmin(admin.ModelAdmin):
    list_display = ('release_title', 'artist_name', 'platform_badge', 'amount', 'streams_count', 'period', 'created_at')
    list_filter = ('platform', 'created_at', 'period_start')
    search_fields = ('release__title', 'release__artist__display_name')
    
    def release_title(self, obj):
        return obj.release.title
    release_title.short_description = 'الإصدار'
    
    def artist_name(self, obj):
        return obj.release.artist.display_name
    artist_name.short_description = 'الفنان'
    
    def platform_badge(self, obj):
        colors = {
            'spotify': '#1db954',
            'apple_music': '#fa57c1',
            'youtube_music': '#ff0000',
            'anghami': '#7b1fa2',
            'deezer': '#ff6600',
            'tidal': '#000000'
        }
        color = colors.get(obj.platform, '#6b7280')
        return format_html(
            '<span style="background: {}; color: white; padding: 2px 6px; border-radius: 8px; font-size: 10px;">{}</span>',
            color, obj.get_platform_display()
        )
    platform_badge.short_description = 'المنصة'
    
    def period(self, obj):
        return f"{obj.period_start} إلى {obj.period_end}"
    period.short_description = 'الفترة'

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('activity_badge', 'artist_name', 'description', 'timestamp')
    list_filter = ('activity_type', 'timestamp')
    search_fields = ('artist__display_name', 'description')
    readonly_fields = ('timestamp',)
    
    def activity_badge(self, obj):
        return format_html(
            '<span style="font-size: 12px;">{}</span>',
            obj.get_activity_type_display()
        )
    activity_badge.short_description = 'النشاط'
    
    def artist_name(self, obj):
        return obj.artist.display_name
    artist_name.short_description = 'الفنان'

# تخصيص إعدادات الإدمن
admin.site.site_header = "زفاتكم - لوحة تحكم الإدارة"
admin.site.site_title = "زفاتكم Admin"
admin.site.index_title = "إدارة منصة التوزيع الموسيقي"