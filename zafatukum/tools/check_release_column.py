import os
import django
from django.conf import settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zafatukum.settings')
django.setup()
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("PRAGMA table_info(dashboard_release)")
    cols = cursor.fetchall()
    print('columns:', [c[1] for c in cols])
    names = [c[1] for c in cols]
    print('has release_type?', 'release_type' in names)
