import sqlite3
import re

DB_BACKEND = r'd:/Fun_Flick/Backend/items.db'

# Mapping English categories/subcategories to Russian
TAXONOMY_MAP = {
    # Categories
    "games": "Игры",
    "movies": "Кино",
    "creativity": "Творчество",
    "brain": "Развитие",
    "social": "Общение",
    "relax": "Отдых",
    "activities": "Спорт",
    "sport": "Спорт",
    "cooking": "Кулинария",
    "adventure": "Приключения",
    "music": "Музыка",
    "tech": "Технологии",
    
    # Subcategories
    "card": "Карточные",
    "board": "Настольные",
    "word": "Слова",
    "digital": "Цифровые",
    "streaming": "Стриминг",
    "digital_art": "Цифровое искусство",
    "puzzles": "Головоломки",
    "chat": "Чат",
    "meditation": "Медитация",
    "home_viewing": "Домашний просмотр",
    "crafting": "Рукоделие",
    "crafts": "Рукоделие",
    "sports": "Спорт",
    "conversation": "Беседа",
    "leisure": "Досуг",
    "baking": "Выпечка",
    "recipes": "Рецепты",
    "cocktails": "Коктейли",
    "fitness": "Фитнес",
    "outdoor": "На улице",
    "indoor": "В помещении",
    "writing": "Писательство",
    "learning": "Обучение",
    "nature": "Природа",
    "spa": "Спа",
    "events": "Мероприятия",
    "discussion": "Обсуждение",
    "exploration": "Исследование",
    "quests": "Квесты",
    "playing": "Игра на инструментах",
    "listening": "Прослушивание",
    "coding": "Программирование",
    "diy": "Своими руками",
    "vr": "VR",
    "rpg": "RPG"
}

# Brands and Games to revert to English
BRAND_REVERSALS = {
    "Онлайн Покер": "Online Poker",
    "Уно Онлайн": "Uno Online",
    "Каркассон Онлайн": "Carcassonne Online",
    "Эрудит Онлайн": "Scrabble Online",
    "Кодовые Имена Онлайн": "Codenames Online",
    "Среди Нас (Among Us)": "Among Us",
    "Джекбокс Пати Пак": "Jackbox Party Pack",
    "Вордли — Слово Дня": "Wordle",
    "Гартлик Фон": "Gartic Phone",
    "ГеоГессер": "GeoGuessr",
    "Уно": "Uno",
    "Монополия": "Monopoly",
    "Колонизаторы (Catan)": "Settlers of Catan",
    "Алиас": "Alias",
    "Дженга": "Jenga",
    "Твистер": "Twister",
    "Онлайн Судоку": "Online Sudoku",
    "Судоку": "Sudoku",
    "ТикТок": "TikTok",
    "Ютуб": "YouTube",
    "Дискорд": "Discord",
    "Ардуино": "Arduino",
    "Распберри Пай": "Raspberry Pi",
    "ТЕД": "TED",
    "TED": "TED",
    "TED-лекции": "TED talks",
    "Дуолинго": "Duolingo",
}

def localize_taxonomy():
    conn = sqlite3.connect(DB_BACKEND)
    conn.row_factory = sqlite3.Row
    curr = conn.cursor()
    
    # 1. Update Category and Subcategory
    print("Updating taxonomy...")
    rows = curr.execute("SELECT id, category, subcategory FROM activities").fetchall()
    for row in rows:
        cat = row['category']
        subcat = row['subcategory']
        
        new_cat = TAXONOMY_MAP.get(cat, cat)
        new_subcat = TAXONOMY_MAP.get(subcat, subcat)
        
        # Cleanup any weird characters seen in previous lists (like empty strings or weird symbols)
        if not new_cat or not re.search(r'[а-яА-Я]', new_cat) and new_cat in TAXONOMY_MAP.values():
            pass # already translated or correctly mapped
        
        curr.execute("UPDATE activities SET category = ?, subcategory = ? WHERE id = ?", (new_cat, new_subcat, row['id']))
    
    # 2. Revert brand names to English where requested
    print("Reverting brand names...")
    rows = curr.execute("SELECT id, name FROM activities").fetchall()
    for row in rows:
        name = row['name']
        for rus, eng in BRAND_REVERSALS.items():
            if rus in name:
                new_name = name.replace(rus, eng)
                curr.execute("UPDATE activities SET name = ? WHERE id = ?", (new_name, row['id']))
                break
                
    # 3. Categorization audit/fixes
    print("Auditing categorizations...")
    # Example: Monopoly should be games/board
    # "Monopoly" was reverted to English first.
    curr.execute("UPDATE activities SET category='Игры', subcategory='Настольные' WHERE name LIKE '%Monopoly%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Настольные' WHERE name LIKE '%UNO%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Настольные' WHERE name LIKE '%Jenga%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Карточные' WHERE name LIKE '%Poker%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Цифровые' WHERE name LIKE '%Among Us%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Цифровые' WHERE name LIKE '%Jackbox%'")
    curr.execute("UPDATE activities SET category='Игры', subcategory='Цифровые' WHERE name LIKE '%Gartic%'")
    curr.execute("UPDATE activities SET category='Технологии', subcategory='Своими руками' WHERE name LIKE '%Arduino%'")
    curr.execute("UPDATE activities SET category='Технологии', subcategory='Своими руками' WHERE name LIKE '%Raspberry Pi%'")
    curr.execute("UPDATE activities SET category='Развитие', subcategory='Обучение' WHERE name LIKE '%TED%' OR name LIKE '%TED talks%'")
    
    conn.commit()
    conn.close()
    print("Taxonomy localization and brand refinement complete.")

if __name__ == "__main__":
    localize_taxonomy()
