from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dashboard', '0002_alter_statistics_options_artist_account_type_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='release',
            name='release_type',
            field=models.CharField(max_length=20, choices=[('single', 'إصدار فردي'), ('album', 'ألبوم')], default='single', verbose_name='نوع الإصدار'),
            preserve_default=False,
        ),
    ]
