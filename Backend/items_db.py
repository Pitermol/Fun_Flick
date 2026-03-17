import json
import sqlite3
from pathlib import Path

# === Пути ===
JSON_PATH = Path("../items.json")
DB_PATH = Path("../items.db")

# === Создание таблицы с нормализованными players_min / players_max ===
def create_table(conn):
    cursor = conn.cursor()
    cursor.execute('DROP TABLE IF EXISTS activities')  # Для чистоты
    cursor.execute('''
        CREATE TABLE activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            subcategory TEXT,
            online INTEGER,           -- 1 = online, 0 = offline
            tags TEXT,                -- "fun,card,casual"
            props TEXT,               -- "internet,device"
            players_min INTEGER,      -- минимальное число игроков
            players_max INTEGER,      -- максимальное число игроков
            time INTEGER,             -- в минутах
            age_group TEXT,           -- "All ages", "12+", "16+"
            gender INTEGER,           -- 0 = male only, 50 = any, 100 = female only
            is_active INTEGER         -- 1 = active, 0 = calm
        )
    ''')
    conn.commit()
    print("Таблица 'activities' создана с players_min и players_max.")

# === Определение gender (0–100) ===
def infer_gender_score(activity, category, subcategory):
    name = activity["name"].lower()
    desc = activity["description"].lower()
    tags = set(activity.get("tags", []))

    female_keywords = {
        "anime", "attack on titan", "k-drama", "romantic", "romcom", "chick flick",
        "crafting", "origami", "decor", "photo editing", "collage", "meme",
        "meditation", "yoga", "calm", "relax", "chill", "spa", "self-care"
    }
    male_keywords = {
        "poker", "hold'em", "casino", "gambling", "monopoly", "strategy",
        "chess", "competitive", "tournament", "esports", "among us", "impostor"
    }

    female_score = sum(1 for word in female_keywords if word in name or word in desc or word in tags)
    male_score = sum(1 for word in male_keywords if word in name or word in desc or word in tags)

    gender_score = 50
    if female_score > male_score:
        gender_score = min(100, 75 + female_score * 10)
    elif male_score > female_score:
        gender_score = max(0, 25 - male_score * 10)

    if any(t in tags for t in ["family", "social", "group", "friends", "team"]):
        gender_score = 50

    return gender_score

# === Определение age_group и is_active ===
def infer_metadata(activity, category, subcategory, online):
    name = activity["name"].lower()
    desc = activity["description"].lower()
    tags = set(activity.get("tags", []))

    # --- Возраст ---
    if any(word in name or word in desc for word in ["poker", "casino", "hold'em"]):
        age_group = "18+"
    elif any(word in name or word in desc for word in ["anime", "attack on titan", "superbad"]):
        age_group = "16+"
    elif "family" in tags or "go fish" in name:
        age_group = "6+"
    else:
        age_group = "All ages"

    # --- Активность ---
    active_keywords = {"active", "sports", "frisbee", "workout", "walk", "run", "exercise"}
    calm_keywords = {"relax", "meditation", "reading", "puzzle", "calm", "chill", "leisure"}
    is_active = 1 if (active_keywords & tags) or any(k in name for k in active_keywords) else 0
    if (calm_keywords & tags) or any(k in name for k in calm_keywords):
        is_active = 0

    return age_group, is_active

# === Парсинг players → min/max ===
def parse_players(players_str):
    if players_str is None:
        return 1, 1
    players_str = str(players_str).strip()
    if '-' in players_str:
        try:
            min_p, max_p = map(int, players_str.split('-'))
            return min_p, max_p
        except:
            return 1, 1
    else:
        try:
            n = int(players_str)
            return n, n
        except:
            return 1, 1

# === Импорт ===
def import_activities():
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"JSON файл не найден: {JSON_PATH}")

    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    conn = sqlite3.connect(DB_PATH)
    create_table(conn)
    cursor = conn.cursor()

    activities_inserted = 0

    for online_status, categories in data.items():
        is_online = 1 if online_status == "online" else 0

        for category, subcategories in categories.items():
            for subcategory, activity_list in subcategories.items():
                for activity in activity_list:
                    # --- Массивы в строки ---
                    tags_str = ",".join(activity.get("tags", []))
                    props_list = activity["requirements"].get("props", [])
                    props_str = ",".join(props_list) if props_list else ""

                    # --- requirements ---
                    req = activity["requirements"]
                    players_str = req.get("players", "1")
                    players_min, players_max = parse_players(players_str)
                    time = req.get("time", 30)

                    # --- Метаданные ---
                    age_group, is_active = infer_metadata(activity, category, subcategory, is_online)
                    gender_score = infer_gender_score(activity, category, subcategory)

                    # --- Вставка ---
                    cursor.execute('''
                        INSERT INTO activities 
                        (name, description, category, subcategory, online, tags, props,
                         players_min, players_max, time, age_group, gender, is_active)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        activity["name"],
                        activity["description"],
                        category,
                        subcategory,
                        is_online,
                        tags_str,
                        props_str,
                        players_min,
                        players_max,
                        time,
                        age_group,
                        gender_score,
                        is_active
                    ))
                    activities_inserted += 1

    # === Создание индексов для быстрой фильтрации ===
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_players ON activities(players_min, players_max)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_online ON activities(online)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_gender ON activities(gender)')

    conn.commit()
    conn.close()
    print(f"Импорт завершён: {activities_inserted} активностей в {DB_PATH}")
    print("   • players → players_min и players_max (INTEGER)")
    print("   • Добавлены индексы для быстрой фильтрации")

# === Запуск ===
if __name__ == "__main__":
    import_activities()