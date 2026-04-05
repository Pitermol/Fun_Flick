import sqlite3
c = sqlite3.connect('d:/Fun_Flick/items.db')
c.row_factory = sqlite3.Row

total = c.execute('SELECT COUNT(*) FROM activities').fetchone()[0]
online = c.execute('SELECT COUNT(*) FROM activities WHERE online=1').fetchone()[0]
offline = c.execute('SELECT COUNT(*) FROM activities WHERE online=0').fetchone()[0]
active = c.execute('SELECT COUNT(*) FROM activities WHERE is_active=1').fetchone()[0]
passive = c.execute('SELECT COUNT(*) FROM activities WHERE is_active=0').fetchone()[0]
online_solo = c.execute('SELECT COUNT(*) FROM activities WHERE online=1 AND players_min<=1 AND players_max>=1').fetchone()[0]
offline_solo = c.execute('SELECT COUNT(*) FROM activities WHERE online=0 AND players_min<=1 AND players_max>=1').fetchone()[0]

print(f"Total:{total} Online:{online} Offline:{offline} Active:{active} Passive:{passive}")
print(f"OnlineSolo:{online_solo} OfflineSolo:{offline_solo}")

cats = c.execute('SELECT category, subcategory, COUNT(*) as cnt FROM activities GROUP BY category, subcategory ORDER BY cnt DESC').fetchall()
for r in cats:
    print(f"  {r[0]}>{r[1]}:{r[2]}")

cols = c.execute('PRAGMA table_info(activities)').fetchall()
print("Columns:", [r[1] for r in cols])

samples = c.execute('SELECT id,name,category,subcategory,online,players_min,players_max,time,is_active,gender,age_group,tags,props FROM activities').fetchall()
for s in samples:
    print(f"[{s[0]}] {s[1]} | {s[2]}>{s[3]} | on={s[4]} p={s[5]}-{s[6]} t={s[7]} act={s[8]} g={s[9]} age={s[10]} tags={s[11]} props={s[12]}")
