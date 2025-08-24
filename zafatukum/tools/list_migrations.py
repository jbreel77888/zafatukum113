import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zafatukum.settings')
django.setup()
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT app, name FROM django_migrations WHERE app='dashboard'")
    rows = cursor.fetchall()
    print('dashboard migrations:', rows)
