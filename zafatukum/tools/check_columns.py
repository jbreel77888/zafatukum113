import sqlite3
import sys
db=r'C:/Users/مكتب الشؤون الدولية.DESKTOP-IA955VP/Desktop/مجلد جديد/zafatukum/db.sqlite3'
con=sqlite3.connect(db)
cur=con.cursor()
cur.execute("PRAGMA table_info(dashboard_release)")
cols=cur.fetchall()
for c in cols:
    print(c)
con.close()
