import sqlite3
import re

DB_BACKEND = r'd:/Fun_Flick/Backend/items.db'

def normalize(name):
    name = name.lower()
    name = re.sub(r'[^а-яa-z0-9]', '', name)
    return name

def final_cleanup():
    conn = sqlite3.connect(DB_BACKEND)
    conn.row_factory = sqlite3.Row
    curr = conn.cursor()
    
    rows = curr.execute("SELECT id, name FROM activities").fetchall()
    seen = {} # normalized_name -> id
    to_delete = []
    
    for row in rows:
        norm = normalize(row['name'])
        if norm in seen:
            to_delete.append(row['id'])
        else:
            seen[norm] = row['id']
            
    print(f"Found {len(to_delete)} more duplicates.")
    for rid in to_delete:
        curr.execute("DELETE FROM activities WHERE id = ?", (rid,))
        
    conn.commit()
    
    # Simple check for any remaining English bits
    rows = curr.execute("SELECT id, name, description, tags, props FROM activities").fetchall()
    
    # Dictionary for common English leftovers replacement
    REPLACEMENTS = {
        "(Among Us)": "(Among Us)",
        "Discord": "Дискорд",
        "YouTube": "Ютуб",
        "TED-talks": "TED-лекции",
        "ASMR": "АСМР",
        "Scavenger Hunt": "Охота за предметами",
        "Arduino": "Ардуино",
        "Raspberry Pi": "Распберри Пай",
        "TikTok": "ТикТок",
        "Catan": "Колонизаторы",
        "VR": "Виртуальная реальность",
        "RPG": "РПГ",
        "SUP": "САП",
    }
    
    updated = 0
    for row in rows:
        needs_update = False
        new_name = row['name']
        new_desc = row['description']
        new_tags = row['tags']
        new_props = row['props']
        
        for eng, rus in REPLACEMENTS.items():
            if eng in new_name or eng in new_desc or eng in new_tags or eng in new_props:
                new_name = new_name.replace(eng, rus)
                new_desc = new_desc.replace(eng, rus)
                new_tags = new_tags.replace(eng, rus)
                new_props = new_props.replace(eng, rus)
                needs_update = True
        
        if needs_update:
            curr.execute("UPDATE activities SET name=?, description=?, tags=?, props=? WHERE id=?", 
                         (new_name, new_desc, new_tags, new_props, row['id']))
            updated += 1
            
    conn.commit()
    conn.close()
    print(f"Cleanup complete. {len(to_delete)} duplicates removed, {updated} items refined.")

if __name__ == "__main__":
    final_cleanup()
