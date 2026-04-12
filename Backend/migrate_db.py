import sqlite3
import random

db_path = 'd:/Fun_Flick/Backend/items.db'

def create_missing_tables():
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    # Create Users
    cur.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mail TEXT,
            phone TEXT
        )
    ''')
    # Create Core_form
    cur.execute('''
        CREATE TABLE IF NOT EXISTS Core_form (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            sex INTEGER,
            age INTEGER,
            hobbies TEXT,
            like_sport INTEGER
        )
    ''')
    # Create Sessions (with budget instead of props)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS Sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            free_hours REAL,
            company INTEGER,
            place TEXT,
            budget INTEGER,
            vibe TEXT,
            good_swipes TEXT DEFAULT "",
            bad_swipes TEXT DEFAULT "",
            date_of_creation TEXT
        )
    ''')
    print("Tables created or already exist.")

    # Add cost to activities
    try:
        cur.execute("ALTER TABLE activities ADD COLUMN cost INTEGER DEFAULT 0")
        print("Column 'cost' added to activities.")
    except sqlite3.OperationalError:
        print("Column 'cost' already exists.")

    con.commit()

    # Populate cost intelligently
    cur.execute("SELECT id, name, category, subcategory, online, tags FROM activities")
    rows = cur.fetchall()

    updated = 0
    for row in rows:
        r_id, name, cat, subcat, online, tags = row
        cost = 0
        name_l = name.lower()
        tags_l = tags.lower() if tags else ""
        
        # Free stuff
        if online == 1 or "онлайн" in name_l or "online" in name_l:
            cost = 0
        elif "прогулк" in name_l or "парк" in name_l or "город" in name_l or "природа" in name_l:
            cost = 0
        elif "книга" in name_l or "чтение" in name_l or "ютуб" in name_l or "youtube" in name_l:
            cost = 0
        # Medium
        elif "выпечка" in subcat.lower() or "рецепт" in subcat.lower() or "еда" in name_l:
            cost = random.randint(500, 1500)
        elif cat == "Кино" or "настольн" in subcat.lower() or "настолка" in tags_l:
            if online == 1:
                cost = 0
            else:
                cost = random.randint(300, 1000)
        elif "квест" in name_l or "картинг" in name_l or "батут" in name_l:
            cost = random.randint(1500, 3000)
        elif "бар" in name_l or "ужин" in name_l or "ресторан" in name_l or "дегустация" in name_l:
            cost = random.randint(2000, 5000)
        elif cat == "Спорт" and online == 0:
            if "зал" in name_l or "бассейн" in name_l or "клуб" in name_l:
                cost = random.randint(500, 1500)
        else:
            if online == 0:
                cost = random.choice([0, 500, 1000, 1500])
        
        cur.execute("UPDATE activities SET cost = ? WHERE id = ?", (cost, r_id))
        updated += 1
        
    con.commit()
    print(f"Updated cost for {updated} activities.")
    con.close()

if __name__ == '__main__':
    create_missing_tables()
