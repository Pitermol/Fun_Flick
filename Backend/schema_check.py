import sqlite3
c = sqlite3.connect('d:/Fun_Flick/Backend/items.db')
print([t[0] for t in c.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()])
c.execute("PRAGMA table_info(Sessions)")
print("Sessions:", c.fetchall())
c.execute("PRAGMA table_info(Core_form)")
print("Core_form:", c.fetchall())
