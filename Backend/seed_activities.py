"""
Seed script to expand the Fun Flick activities database.
Adds ~70 new activities across diverse categories to ensure
8+ batches (56+ cards) for any user configuration.

Run: python seed_activities.py
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.db")

NEW_ACTIVITIES = [
    # ==================== GAMES ====================
    # Online solo/small group games
    ("Wordle Challenge", "Play the daily word puzzle game alone or compete with friends for the best score.", "games", "word", 1, "intellectual,word,solo,fun", "internet,device", 1, 1, 15, "All ages", 50, 0),
    ("Online Crossword", "Solve a themed crossword puzzle online. Great for vocabulary and relaxation.", "games", "word", 1, "intellectual,word,solo,calm", "internet,device", 1, 2, 20, "All ages", 50, 0),
    ("Gartic Phone", "Hilarious online drawing and guessing game combining Pictionary with Telephone.", "games", "digital", 1, "fun,social,creative,digital", "internet,device", 3, 10, 30, "All ages", 50, 0),
    ("GeoGuessr", "Explore random places on Google Street View and guess where in the world you are.", "games", "digital", 1, "intellectual,exploration,fun,solo", "internet,device", 1, 5, 30, "All ages", 50, 0),
    ("Online Mafia", "Classic social deduction game played over voice chat with friends.", "games", "digital", 1, "social,strategy,fun,team", "internet,device,voice_chat", 5, 10, 40, "16+", 50, 0),
    
    # Offline games
    ("Jenga", "Classic block-stacking tower game. Steady hands win!", "games", "board", 0, "fun,social,casual,dexterity", "jenga_set", 2, 6, 20, "All ages", 50, 0),
    ("Twister", "Physical board game where players stretch across a colorful mat.", "games", "board", 0, "fun,social,active,party", "twister_mat", 2, 4, 20, "All ages", 50, 1),
    ("Mafia Card Game", "Social deduction card game. Bluff, accuse, and survive the night.", "games", "card", 0, "social,strategy,fun,team", "card_deck", 5, 10, 40, "16+", 50, 0),
    ("Dominoes", "Classic tile matching game, easy to learn, strategic to master.", "games", "board", 0, "strategy,calm,casual,social", "dominoes_set", 2, 4, 30, "All ages", 50, 0),
    
    # ==================== COOKING ====================
    ("Bake Cookies Together", "Follow a simple recipe and bake delicious cookies from scratch.", "cooking", "baking", 0, "creative,fun,social,food", "kitchen,oven,ingredients", 1, 4, 90, "All ages", 80, 0),
    ("Make Homemade Pizza", "Prepare pizza dough, pick your toppings, and bake your own creation.", "cooking", "recipes", 0, "creative,fun,social,food", "kitchen,oven,ingredients", 1, 6, 75, "All ages", 50, 0),
    ("Cocktail Mixing", "Learn to mix classic cocktails: mojito, margarita, or a mocktail version.", "cooking", "cocktails", 0, "fun,social,creative,relax", "glasses,mixer,ingredients", 1, 4, 45, "18+", 50, 0),
    ("Online Cooking Class", "Join a live streaming cooking class and learn a new dish together.", "cooking", "recipes", 1, "creative,social,food,learning", "internet,device,kitchen", 1, 4, 60, "All ages", 80, 0),
    ("Sushi Rolling Workshop", "Learn the art of making sushi rolls at home with simple ingredients.", "cooking", "recipes", 0, "creative,food,calm,learning", "kitchen,rice,nori,fish", 1, 4, 90, "All ages", 50, 0),
    ("Smoothie Bar", "Create custom smoothie recipes with fruits, veggies, and superfoods.", "cooking", "recipes", 0, "fun,food,creative,relax", "blender,fruits", 1, 3, 20, "All ages", 70, 0),
    
    # ==================== SPORT & FITNESS ====================
    ("Yoga Session", "Follow a guided yoga flow for flexibility, strength, and mindfulness.", "sport", "fitness", 0, "relax,active,solo,health", "", 1, 1, 30, "All ages", 80, 1),
    ("Online Yoga Class", "Join a live or recorded yoga session from home.", "sport", "fitness", 1, "relax,active,solo,health", "internet,device,yoga_mat", 1, 1, 30, "All ages", 80, 1),
    ("Jogging in the Park", "Go for a refreshing run outdoors. Great for mood and fitness.", "sport", "outdoor", 0, "active,outdoor,solo,fitness", "running_shoes", 1, 3, 40, "All ages", 50, 1),
    ("Cycling", "Ride a bike through your neighborhood or a scenic trail.", "sport", "outdoor", 0, "active,outdoor,fun,fitness", "bicycle", 1, 4, 60, "All ages", 50, 1),
    ("Badminton", "Quick and fun racket sport, easy to set up in a park.", "sport", "outdoor", 0, "active,outdoor,fun,social", "badminton_set", 2, 4, 45, "All ages", 50, 1),
    ("Table Tennis", "Fast-paced indoor sport. Great for reflexes and fun.", "sport", "indoor", 0, "active,fun,competitive,social", "table_tennis_set", 2, 4, 30, "All ages", 50, 1),
    ("Dance Workout", "Follow a dance fitness video at home. Fun way to exercise!", "sport", "fitness", 1, "active,fun,dance,solo", "internet,device", 1, 1, 30, "All ages", 80, 1),
    ("Stretching Routine", "Simple 15-minute stretching session to release tension.", "sport", "fitness", 0, "relax,active,solo,health", "", 1, 1, 15, "All ages", 60, 1),
    ("Basketball Shooting", "Practice basketball shots at a local court.", "sport", "outdoor", 0, "active,outdoor,competitive,fun", "basketball", 1, 6, 45, "All ages", 30, 1),
    ("Hiking", "Explore a nature trail or local hiking path.", "sport", "outdoor", 0, "active,outdoor,nature,exploration", "hiking_shoes", 1, 6, 120, "All ages", 50, 1),
    
    # ==================== CREATIVITY ====================
    ("Watercolor Painting", "Paint with watercolors — landscapes, abstracts, or follow a tutorial.", "creativity", "crafts", 0, "creative,art,solo,calm", "watercolor_set,paper,brushes", 1, 2, 60, "All ages", 70, 0),
    ("Write a Short Story", "Write a creative short story, poem, or journal entry.", "creativity", "writing", 0, "creative,solo,calm,intellectual", "paper,pen", 1, 1, 45, "All ages", 50, 0),
    ("Online Drawing Tutorial", "Follow a YouTube drawing tutorial and create artwork step by step.", "creativity", "digital_art", 1, "creative,art,solo,learning", "internet,device", 1, 1, 40, "All ages", 50, 0),
    ("Candle Making", "Create homemade candles with different scents and colors.", "creativity", "crafts", 0, "creative,craft,calm,home", "wax,wicks,scent_oils", 1, 3, 60, "All ages", 80, 0),
    ("Coloring Book Session", "Relax with adult coloring books — meditative and creative.", "creativity", "crafts", 0, "creative,relax,solo,calm", "coloring_book,pencils", 1, 1, 30, "All ages", 60, 0),
    ("Podcast Recording", "Record a fun podcast episode on any topic with friends.", "creativity", "writing", 1, "creative,social,fun,digital", "internet,device,microphone", 1, 4, 45, "16+", 50, 0),
    ("Calligraphy Practice", "Learn beautiful handwriting with pen and ink.", "creativity", "crafts", 0, "creative,calm,solo,art", "calligraphy_pen,ink,paper", 1, 1, 40, "All ages", 60, 0),
    ("TikTok Video Creation", "Plan and film a creative short-form video for social media.", "creativity", "digital_art", 1, "creative,fun,social,digital", "internet,device", 1, 4, 30, "16+", 60, 0),
    
    # ==================== BRAIN & LEARNING ====================
    ("Learn a New Language", "Spend time on Duolingo or another app to learn a language.", "brain", "learning", 1, "intellectual,learning,solo,calm", "internet,device", 1, 1, 30, "All ages", 50, 0),
    ("Watch a Documentary", "Watch an educational documentary about science, history, or nature.", "brain", "learning", 1, "intellectual,learning,relax,movies", "internet,device,streaming_service", 1, 4, 90, "All ages", 50, 0),
    ("Ted Talk Marathon", "Watch inspiring TED talks on various topics and discuss.", "brain", "learning", 1, "intellectual,learning,social,inspiration", "internet,device", 1, 6, 60, "All ages", 50, 0),
    ("Brain Teasers", "Solve creative brain teasers and lateral thinking puzzles.", "brain", "puzzles", 1, "intellectual,puzzle,fun,solo", "internet,device", 1, 4, 20, "All ages", 50, 0),
    ("Chess Tournament", "Organize a mini chess tournament with time controls.", "brain", "puzzles", 0, "intellectual,strategy,competitive,social", "chess_set,timer", 2, 8, 90, "All ages", 20, 0),
    ("Escape Room (Online)", "Solve an online virtual escape room together.", "brain", "puzzles", 1, "intellectual,social,fun,team", "internet,device", 2, 6, 60, "16+", 50, 0),
    ("Solve a Rubik's Cube", "Learn algorithms to solve a Rubik's cube from scratch.", "brain", "puzzles", 0, "intellectual,solo,challenge,fun", "rubiks_cube", 1, 1, 30, "All ages", 40, 0),
    
    # ==================== RELAX ====================
    ("ASMR Session", "Listen to ASMR videos for deep relaxation and sleep.", "relax", "meditation", 1, "relax,solo,calm,sleep", "internet,device,headphones", 1, 1, 20, "All ages", 60, 0),
    ("Stargazing", "Go outside at night and watch the stars, identify constellations.", "relax", "nature", 0, "relax,outdoor,nature,calm", "", 1, 4, 45, "All ages", 50, 0),
    ("Bubble Bath", "Prepare a luxurious bubble bath with candles and music.", "relax", "spa", 0, "relax,solo,calm,self_care", "bath,candles", 1, 1, 40, "All ages", 80, 0),
    ("Picnic in a Park", "Pack some food and enjoy a relaxing outdoor picnic.", "relax", "nature", 0, "relax,outdoor,social,food", "blanket,food", 1, 6, 90, "All ages", 60, 0),
    ("Ambient Music & Tea", "Brew tea and listen to ambient/lo-fi music for relaxation.", "relax", "leisure", 1, "relax,solo,calm,music", "internet,device,tea", 1, 1, 30, "All ages", 60, 0),
    ("Aromatherapy Session", "Use essential oils and a diffuser for a calming experience.", "relax", "spa", 0, "relax,solo,calm,self_care", "essential_oils,diffuser", 1, 1, 30, "All ages", 80, 0),
    ("Sunset Watching", "Find a good spot and watch the sunset. Simple and beautiful.", "relax", "nature", 0, "relax,outdoor,nature,calm", "", 1, 4, 30, "All ages", 50, 0),
    
    # ==================== MOVIES & ENTERTAINMENT ====================
    ("Horror Movie Night", "Watch a horror or thriller movie for an adrenaline rush.", "movies", "streaming", 1, "movies,fun,thrilling,social", "internet,device,streaming_service", 1, 6, 120, "18+", 50, 0),
    ("Stand-Up Comedy Show", "Watch a stand-up special on Netflix, YouTube, or live.", "movies", "streaming", 1, "movies,fun,comedy,relax", "internet,device", 1, 6, 60, "16+", 50, 0),
    ("YouTube Binge", "Explore interesting YouTube channels: science, comedy, travel.", "movies", "streaming", 1, "fun,relax,solo,digital", "internet,device", 1, 2, 45, "All ages", 50, 0),
    ("TV Series Episode", "Watch an episode of a currently popular TV series.", "movies", "streaming", 1, "movies,relax,fun,social", "internet,device,streaming_service", 1, 4, 45, "16+", 50, 0),
    ("Home Cinema", "Set up a cozy home cinema with projector or big screen.", "movies", "home_viewing", 0, "movies,relax,social,fun", "projector,blankets,snacks", 1, 6, 120, "All ages", 50, 0),
    
    # ==================== SOCIAL ====================
    ("Karaoke Night", "Sing favorite songs together — online via apps or with a karaoke machine.", "social", "events", 0, "fun,social,music,party", "karaoke_app,device", 2, 8, 60, "All ages", 50, 0),
    ("Online Karaoke", "Virtual karaoke using apps like Smule or SingSnap.", "social", "events", 1, "fun,social,music,party", "internet,device,microphone", 2, 8, 45, "All ages", 50, 0),
    ("Truth or Dare", "Classic party game — take turns choosing truth or dare.", "social", "conversation", 0, "fun,social,party,casual", "", 3, 10, 30, "16+", 50, 0),
    ("20 Questions", "Think of something and let others ask 20 yes/no questions to guess.", "social", "conversation", 0, "fun,social,intellectual,casual", "", 2, 10, 20, "All ages", 50, 0),
    ("Book Club Discussion", "Read a book and then discuss it together online or in person.", "social", "discussion", 1, "intellectual,social,reading,calm", "internet,device,book", 2, 6, 60, "16+", 50, 0),
    ("Photo Walk", "Go on a walk with friends, taking photos of interesting things.", "social", "events", 0, "creative,social,outdoor,fun", "camera,phone", 2, 6, 60, "All ages", 50, 0),
    ("Virtual Quiz Night", "Host or join an online quiz competition with friends.", "social", "events", 1, "fun,social,intellectual,competitive", "internet,device", 2, 10, 45, "All ages", 50, 0),
    
    # ==================== ADVENTURE & EXPLORATION ====================
    ("Visit a Museum", "Explore a local museum — art, history, science, or technology.", "adventure", "exploration", 0, "intellectual,exploration,calm,culture", "", 1, 4, 120, "All ages", 50, 0),
    ("Virtual Museum Tour", "Take a free virtual tour of famous museums around the world.", "adventure", "exploration", 1, "intellectual,exploration,calm,culture", "internet,device", 1, 4, 45, "All ages", 50, 0),
    ("Explore a New Neighborhood", "Walk through an unfamiliar area of your city and discover new places.", "adventure", "exploration", 0, "exploration,outdoor,fun,social", "comfortable_shoes", 1, 4, 90, "All ages", 50, 0),
    ("Geocaching", "Use GPS to find hidden caches in real world locations.", "adventure", "quests", 0, "exploration,outdoor,fun,active", "phone,internet", 1, 4, 60, "All ages", 50, 0),
    ("Online Escape Room", "Solve puzzles and mysteries in a collaborative online escape room.", "adventure", "quests", 1, "intellectual,social,fun,team", "internet,device", 2, 6, 60, "16+", 50, 0),
    ("City Scavenger Hunt", "Create a list of things to find/photograph around the city.", "adventure", "quests", 0, "fun,outdoor,social,exploration", "phone,list", 2, 8, 90, "All ages", 50, 0),
    ("Try a New Cafe", "Discover a new coffee shop or cafe you've never been to.", "adventure", "exploration", 0, "relax,social,exploration,food", "", 1, 4, 60, "All ages", 50, 0),
    
    # ==================== MUSIC ====================
    ("Learn Guitar Chords", "Practice basic guitar chords — great for beginners.", "music", "playing", 0, "creative,music,solo,learning", "guitar", 1, 1, 30, "All ages", 50, 0),
    ("Music Discovery Session", "Explore new artists and genres on Spotify or YouTube Music.", "music", "listening", 1, "music,relax,solo,fun", "internet,device", 1, 2, 30, "All ages", 50, 0),
    ("Create a Playlist", "Curate the perfect playlist for a mood, event, or season.", "music", "listening", 1, "music,creative,solo,fun", "internet,device", 1, 1, 20, "All ages", 50, 0),
    ("Jam Session", "Play instruments together, improvise, and have fun making music.", "music", "playing", 0, "creative,music,social,fun", "instruments", 2, 6, 60, "All ages", 50, 0),
    ("Learn a Song on Piano", "Pick a song and learn to play it on piano/keyboard.", "music", "playing", 0, "creative,music,solo,learning", "piano,keyboard", 1, 1, 45, "All ages", 50, 0),
    
    # ==================== TECH & DIY ====================
    ("Build a Simple Website", "Create a personal website or blog using free tools.", "tech", "coding", 1, "creative,intellectual,solo,digital", "internet,device", 1, 1, 60, "16+", 30, 0),
    ("Arduino/Raspberry Pi Project", "Build a small electronics project — LED controller, weather station.", "tech", "diy", 0, "creative,intellectual,solo,tech", "arduino,components", 1, 2, 120, "16+", 20, 0),
    ("Learn Typing Speed", "Practice touch typing and improve your words-per-minute.", "tech", "coding", 1, "intellectual,solo,fun,digital", "internet,device", 1, 1, 20, "All ages", 50, 0),
    ("Phone Photogrpahy Tips", "Learn mobile photography techniques and practice them.", "tech", "diy", 1, "creative,learning,solo,digital", "internet,device,phone", 1, 1, 30, "All ages", 50, 0),
]

def seed_database():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    
    # Check existing count
    existing = cur.execute("SELECT COUNT(*) FROM activities").fetchone()[0]
    print(f"Existing activities: {existing}")
    
    inserted = 0
    for act in NEW_ACTIVITIES:
        name, desc, cat, subcat, online, tags, props, pmin, pmax, time, age, gender, is_active = act
        
        # Check for duplicate names
        dup = cur.execute("SELECT id FROM activities WHERE name = ?", (name,)).fetchone()
        if dup:
            print(f"  SKIP (duplicate): {name}")
            continue
        
        cur.execute("""
            INSERT INTO activities (name, description, category, subcategory, online, tags, props, 
                                    players_min, players_max, time, age_group, gender, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, desc, cat, subcat, online, tags, props, pmin, pmax, time, age, gender, is_active))
        inserted += 1
    
    con.commit()
    
    # Final stats
    total = cur.execute("SELECT COUNT(*) FROM activities").fetchone()[0]
    online = cur.execute("SELECT COUNT(*) FROM activities WHERE online=1").fetchone()[0]
    offline = cur.execute("SELECT COUNT(*) FROM activities WHERE online=0").fetchone()[0]
    active = cur.execute("SELECT COUNT(*) FROM activities WHERE is_active=1").fetchone()[0]
    solo = cur.execute("SELECT COUNT(*) FROM activities WHERE players_min<=1 AND players_max>=1").fetchone()[0]
    
    print(f"\nInserted: {inserted}")
    print(f"Total: {total}")
    print(f"Online: {online}, Offline: {offline}")
    print(f"Active/Sport: {active}, Passive: {total - active}")
    print(f"Solo-compatible: {solo}")
    
    # Distribution by category
    cats = cur.execute("SELECT category, COUNT(*) as cnt FROM activities GROUP BY category ORDER BY cnt DESC").fetchall()
    print("\nBy category:")
    for c in cats:
        print(f"  {c[0]}: {c[1]}")
    
    # Target check: online+solo, offline+solo
    os_ = cur.execute("SELECT COUNT(*) FROM activities WHERE online=1 AND players_min<=1 AND players_max>=1").fetchone()[0]
    ofs = cur.execute("SELECT COUNT(*) FROM activities WHERE online=0 AND players_min<=1 AND players_max>=1").fetchone()[0]
    print(f"\nOnline+Solo: {os_}, Offline+Solo: {ofs}")
    print(f"Batches available (online+solo, soft filter): {total // 7}")
    
    con.close()

if __name__ == "__main__":
    seed_database()
