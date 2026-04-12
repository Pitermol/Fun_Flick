import json
from sentence_transformers import SentenceTransformer
import copy
import sqlite3
import random
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import os
import pickle
from rapidfuzz import process, fuzz

EMBEDDINGS_CACHE = {}

try:
	with open("embeddings.pkl", "rb") as f:
		EMBEDDINGS_CACHE = pickle.load(f)
except FileNotFoundError:
	pass

DBPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.db")

def create_connection(db_path=DBPATH):
	con = sqlite3.connect(db_path, check_same_thread=False)
	con.row_factory = sqlite3.Row
	cur = con.cursor()
	return con, cur

con, cur = create_connection(DBPATH)

# Age group mapping for soft scoring
AGE_MAP = {"6+": 6, "12+": 12, "16+": 16, "18+": 18, "All ages": 0}


def _score_activity(item, i, similarities, tag_scores, sex, age, like_sport,
                    free_hours, place, props, vibe, exploration_noise=0.0):
	"""Compute a unified score for an activity item.
	
	All criteria are soft scoring factors — nothing is hard-filtered.
	This ensures maximum pool of activities for batch generation.
	"""
	
	# 1. Cosine similarity with user hobbies (0..1)
	cosine_score = float(similarities[i])
	
	# 2. MAB (Thompson Sampling) score by subcategory (0..1)
	mab_score = float(tag_scores.get(item["subcategory"], np.random.beta(1, 1)))
	
	# 3. Mood/vibe match (0..1)
	vibe_tags = [tag.strip() for tag in item["tags"].split(",") if tag.strip()]
	match_res = process.extractOne(vibe.lower(), [t.lower() for t in vibe_tags], scorer=fuzz.token_sort_ratio)
	mood_score = (match_res[1] / 100) if match_res else 0.0
	
	# 4. Place preference: online/offline (soft, not hard filter)
	preferred_online = int(place == "online")
	place_score = 1.0 if item["online"] == preferred_online else 0.3
	
	# 5. Sport preference (like_sport)
	#    like_sport=1: show everything equally
	#    like_sport=0: demote active/sport items but don't remove them
	if like_sport == 1:
		sport_score = 1.0  # loves sport — all good
	else:
		sport_score = 0.3 if item["is_active"] == 1 else 1.0  # demote sport, keep rest
	
	# 6. Time fit (smooth penalty)
	target_minutes = free_hours * 60
	if target_minutes > 0:
		time_ratio = item["time"] / target_minutes
		if time_ratio <= 1.0:
			time_score = 1.0 - 0.3 * abs(1.0 - time_ratio)
		else:
			time_score = max(0.1, 1.0 - 0.4 * (time_ratio - 1.0))
	else:
		time_score = 0.5
	
	# 7. Age appropriateness (soft)
	item_age = AGE_MAP.get(item["age_group"], 0)
	age_score = 1.0 if age >= item_age else 0.5
	
	# 8. Gender affinity (0..1)
	gender_score = 1 - abs(sex * 100 - item["gender"]) / 100
	
	# 9. Props availability (0..1)
	props_score = 1.0
	needed_props = [p.strip() for p in item["props"].split(",") if p.strip()]
	for prop in needed_props:
		user_props_lower = [up.lower() for up in props if up.strip()]
		if user_props_lower:
			match_res = process.extractOne(prop.lower(), user_props_lower, scorer=fuzz.token_sort_ratio)
			if not (match_res and match_res[1] >= 80):
				props_score /= 2.5
		else:
			props_score /= 2.5
	
	# Weighted sum (normalized to ~1.0)
	score = (
		0.25 * cosine_score +    # hobby match
		0.20 * mab_score +       # learned preferences (Thompson sampling)
		0.15 * mood_score +      # vibe/mood match
		0.10 * place_score +     # online/offline preference
		0.10 * sport_score +     # sport preference
		0.08 * time_score +      # time fit
		0.05 * age_score +       # age appropriateness
		0.05 * gender_score +    # gender affinity
		0.02 * props_score       # props availability
	)
	
	# Optional exploration noise for initial batch diversity
	if exploration_noise > 0:
		score += random.uniform(0, exploration_noise)
	
	return score


def _get_available_activities(company):
	"""Get all activities that fit the company size (soft filter on players only)."""
	# Only hard filter: player count (can't play a 4-player game alone)
	# Allow +1 flexibility on min players
	query = f"""SELECT * FROM activities 
	            WHERE players_min <= {company + 1} 
	            AND players_max >= {max(1, company)}"""
	available_items = cur.execute(query)
	available_items = available_items.fetchall()
	return list(map(lambda x: dict(x), available_items))


def compute_initial_batch(core, session):
	"""Generate first batch using scoring with exploration noise.
	
	Unlike the old version (random sample), this uses the scoring system
	but adds noise for diversity so the first batch isn't always the same.
	"""
	context = session["context"]
	company = int(context["company"])
	available_items = _get_available_activities(company)
	
	if not available_items:
		return []
	
	# Extract user preferences
	sex = int(core.get("sex", 50))
	age = int(core.get("age", 25))
	hobbies = core.get("hobbies", "")
	like_sport = int(core.get("like_sport", 0))
	free_hours = float(context.get("free_hours", 2))
	place = context.get("place", "online")
	props = context.get("props", "").split(",")
	vibe = context.get("vibe", "")
	
	# Compute embeddings for scoring
	items_embeds = []
	for act in available_items:
		if act["id"] not in EMBEDDINGS_CACHE:
			# Will be filled by precalculate or on-the-fly by compute_new_batch
			items_embeds.append(np.zeros(384))  # placeholder
		else:
			items_embeds.append(EMBEDDINGS_CACHE[act["id"]])
	
	# If hobbies is a string (not yet encoded), use zero similarities
	if isinstance(hobbies, str):
		similarities = np.zeros(len(available_items))
	else:
		similarities = cosine_similarity([hobbies], items_embeds)[0]
	
	# Initial batch has no MAB state, use uniform priors
	tag_scores = {}
	
	# Score all activities with exploration noise for diversity
	scored = []
	for i, item in enumerate(available_items):
		score = _score_activity(
			item, i, similarities, tag_scores,
			sex, age, like_sport, free_hours, place, props, vibe,
			exploration_noise=0.15  # Higher noise for diversity in first batch
		)
		scored.append((item, score))
	
	# Sort by score descending, take top 7
	scored.sort(key=lambda x: x[1], reverse=True)
	batch_size = min(7, len(scored))
	batch = [s[0] for s in scored[:batch_size]]
	
	return batch


def compute_new_batch(session, model, batch_size=7):
	"""Generate next batch using full scoring with learned preferences."""
	sex = int(session.core["sex"])
	age = int(session.core["age"])
	hobbies = session.core["hobbies"]
	like_sport = int(session.core["like_sport"])

	free_hours = float(session.context["free_hours"])
	company = int(session.context["company"])
	place = session.context["place"]
	props = session.context["props"].split(",")
	vibe = session.context["vibe"]
	likes = session.likes
	dislikes = session.dislikes
	mab_state = session.mab_state

	available_items = _get_available_activities(company)
	if not available_items:
		return []
	
	# Compute/cache embeddings
	items_embeds = []
	for act in available_items:
		if act["id"] not in EMBEDDINGS_CACHE:
			EMBEDDINGS_CACHE[act["id"]] = model.encode(act["description"] + ". " + act["tags"])
		items_embeds.append(EMBEDDINGS_CACHE[act["id"]])
	
	similarities = cosine_similarity([hobbies], items_embeds)[0]
	
	# Thompson sampling scores for subcategories
	tag_scores = {}
	for tag, state in mab_state.items():
		tag_scores[tag] = np.random.beta(state["likes"] + 1, state["dislikes"] + 1)

	# Score all activities
	activities_scores = {}
	for i, item in enumerate(available_items):
		score = _score_activity(
			item, i, similarities, tag_scores,
			sex, age, like_sport, free_hours, place, props, vibe,
			exploration_noise=0.05  # Small noise for variety in later batches
		)
		activities_scores[item["id"]] = score

	# Filter out already shown activities
	shown_activities_ids = set(session.shown_activity_ids)
	top_activities = sorted(
		[(aid, score) for aid, score in activities_scores.items() if aid not in shown_activities_ids],
		key=lambda x: x[1],
		reverse=True
	)[:batch_size]
	top_activities = list(map(lambda x: x[0], top_activities))
	
	top_activities_details = [act for act in available_items if act["id"] in top_activities]
	sorted_top_activities = sorted(top_activities_details, key=lambda x: top_activities.index(x["id"]))
	return sorted_top_activities
