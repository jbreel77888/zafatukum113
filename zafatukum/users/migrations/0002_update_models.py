from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='full_name',
            field=models.CharField(default='', max_length=200, verbose_name='الاسم الكامل'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='profile',
            name='account_type',
            field=models.CharField(
                choices=[('artist', 'فنان'), ('label', 'شركة تسجيلات')],
                default='artist',
                max_length=20,
                verbose_name='نوع الحساب'
            ),
        ),
        migrations.AddField(
            model_name='profile',
            name='country_code',
            field=models.CharField(default='+966', max_length=5, verbose_name='كود الدولة'),
        ),
        migrations.AddField(
            model_name='profile',
            name='nationality',
            field=models.CharField(
                choices=[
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
                ],
                default='SA',
                max_length=5,
                verbose_name='الجنسية'
            ),
        ),
        migrations.AlterField(
            model_name='profile',
            name='phone',
            field=models.CharField(max_length=20, verbose_name='رقم الهاتف'),
        ),
        migrations.AlterField(
            model_name='profile',
            name='display_name',
            field=models.CharField(max_length=150, verbose_name='اسم الفنان/الشركة'),
        ),
    ]