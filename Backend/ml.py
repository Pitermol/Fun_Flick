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
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "embeddings.pkl"), "rb") as f:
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
                    free_hours, place, budget, vibe, exploration_noise=0.0):
	"""Compute a unified score for an activity item.
	
	All criteria are soft scoring factors, EXCEPT company size and budget are pre-filtered.
	"""
	
	# 1. Cosine similarity with user hobbies (0..1)
	cosine_score = float(similarities[i])
	
	# 2. MAB (Thompson Sampling) score by subcategory (0..1)
	mab_score = float(tag_scores.get(item["subcategory"], np.random.beta(1, 1)))
	
	# 3. Mood/vibe match (0..1) - ENHANCED: now matches tags, category and subcategory
	vibe_tags = [tag.strip() for tag in item["tags"].split(",") if tag.strip()]
	vibe_tags.append(item["category"])
	vibe_tags.append(item["subcategory"])
	
	match_res = process.extractOne(vibe.lower(), [t.lower() for t in vibe_tags], scorer=fuzz.token_sort_ratio)
	# Increased weight and leniency for vibe
	mood_score = (match_res[1] / 100) if match_res else 0.0
	
	# 4. Place preference: online/offline (soft, not hard filter)
	preferred_online = int(place == "online")
	place_score = 1.0 if item["online"] == preferred_online else 0.3
	
	# 5. Sport preference (like_sport)
	if like_sport == 1:
		sport_score = 1.0  # loves sport — all good
	else:
		sport_score = 0.3 if item["is_active"] == 1 else 1.0  # demote sport, keep rest
	
	# 6. Time fit (smooth penalty) - MADE SOFTER
	target_minutes = free_hours * 60
	if target_minutes > 0:
		time_ratio = item["time"] / target_minutes
		if time_ratio <= 1.0:
			time_score = 1.0 - 0.1 * abs(1.0 - time_ratio) # tiny penalty for shorter
		else:
			time_score = max(0.2, 1.0 - 0.25 * (time_ratio - 1.0)) # softer penalty for slightly longer
	else:
		time_score = 0.5
	
	# 7. Age appropriateness (soft)
	item_age = AGE_MAP.get(item["age_group"], 0)
	age_score = 1.0 if age >= item_age else 0.3
	
	# 8. Gender affinity (0..1)
	gender_score = 1 - abs(sex * 100 - item["gender"]) / 100
	
	# Weighted sum (normalized to ~1.0)
	# Weight distribution updated (props removed, vibe increased, hobbies increased)
	score = (
		0.28 * cosine_score +    # hobby match (increased)
		0.20 * mab_score +       # learned preferences (Thompson sampling)
		0.20 * mood_score +      # vibe/mood match (increased)
		0.10 * place_score +     # online/offline preference
		0.08 * sport_score +     # sport preference
		0.06 * time_score +      # time fit 
		0.04 * age_score +       # age appropriateness
		0.04 * gender_score      # gender affinity
	)
	
	# Optional exploration noise for initial batch diversity
	if exploration_noise > 0:
		score += random.uniform(0, exploration_noise)
	
	return score


def _get_available_activities(company, budget=None):
	"""Get all activities that fit the company size and strict budget filter."""
	query = f"""SELECT * FROM activities 
	            WHERE players_min <= {company + 1} 
	            AND players_max >= {max(1, company)}"""
	
	# Apply strict budget filter if budget is specified and not -1 (unlimited)
	if budget is not None and budget >= 0 and budget != 99999: # let's assume 99999 or -1 is unlimited
		query += f" AND cost <= {budget}"
		
	available_items = cur.execute(query)
	available_items = available_items.fetchall()
	return list(map(lambda x: dict(x), available_items))


def _mmr_sort(scored_items, items_embeds_dict, similarities, budget_size=7, lambda_param=0.7):
	"""
	Maximal Marginal Relevance (MMR) for diversity.
	lambda_param: 1.0 means purely score-based, 0.0 means purely diversity-based.
	"""
	if not scored_items:
		return []
		
	# Sort initially by score
	scored_items.sort(key=lambda x: x[1], reverse=True)
	
	selected = []
	selected_embeds = []
	
	# First item is always the one with the highest score
	first_item = scored_items.pop(0)
	selected.append(first_item[0])
	selected_embeds.append(items_embeds_dict[first_item[0]["id"]])
	
	while len(selected) < budget_size and scored_items:
		best_mmr = -float('inf')
		best_idx = 0
		
		# Compute similarity between candidates and already selected items
		# We want to MINIMIZE the maximum similarity to existing items
		for idx, (item, score) in enumerate(scored_items):
			item_embed = items_embeds_dict[item["id"]]
			
			# if no embeds initialized yet (like placeholders), just fallback to score
			if np.sum(np.abs(item_embed)) == 0:
				sim_to_selected = 0
			else:
				# How similar is this item to the ones we already selected?
				sims = cosine_similarity([item_embed], selected_embeds)[0]
				sim_to_selected = max(sims)
				
			mmr_score = lambda_param * score - (1 - lambda_param) * sim_to_selected
			
			if mmr_score > best_mmr:
				best_mmr = mmr_score
				best_idx = idx
				
		winner = scored_items.pop(best_idx)
		selected.append(winner[0])
		selected_embeds.append(items_embeds_dict[winner[0]["id"]])
		
	return selected


def compute_initial_batch(core, session):
	context = session["context"]
	company = int(context["company"])
	budget = int(context.get("budget", 0))
	available_items = _get_available_activities(company, budget)
	
	if not available_items:
		return []
	
	sex = int(core.get("sex", 50))
	age = int(core.get("age", 25))
	hobbies = core.get("hobbies", "")
	like_sport = int(core.get("like_sport", 0))
	free_hours = float(context.get("free_hours", 2))
	place = context.get("place", "online")
	vibe = context.get("vibe", "")
	
	items_embeds = []
	items_embeds_dict = {}
	for act in available_items:
		if act["id"] not in EMBEDDINGS_CACHE:
			embed = np.zeros(384)
		else:
			embed = EMBEDDINGS_CACHE[act["id"]]
		items_embeds.append(embed)
		items_embeds_dict[act["id"]] = embed
	
	if isinstance(hobbies, str):
		similarities = np.zeros(len(available_items))
	else:
		similarities = cosine_similarity([hobbies], items_embeds)[0]
	
	tag_scores = {}
	scored = []
	for i, item in enumerate(available_items):
		score = _score_activity(
			item, i, similarities, tag_scores,
			sex, age, like_sport, free_hours, place, budget, vibe,
			exploration_noise=0.10
		)
		scored.append((item, score))
		
	# Apply MMR instead of naive top-N sort
	batch_size = min(7, len(scored))
	batch = _mmr_sort(scored, items_embeds_dict, similarities, budget_size=batch_size, lambda_param=0.6)
	
	return batch


def compute_new_batch(session, model, batch_size=7):
	sex = int(session.core["sex"])
	age = int(session.core["age"])
	hobbies = session.core["hobbies"]
	like_sport = int(session.core["like_sport"])

	free_hours = float(session.context["free_hours"])
	company = int(session.context["company"])
	budget = int(session.context.get("budget", 0))
	place = session.context["place"]
	vibe = session.context["vibe"]
	mab_state = session.mab_state

	available_items = _get_available_activities(company, budget)
	if not available_items:
		return []
	
	items_embeds = []
	items_embeds_dict = {}
	for act in available_items:
		if act["id"] not in EMBEDDINGS_CACHE:
			EMBEDDINGS_CACHE[act["id"]] = model.encode(act["description"] + ". " + act["tags"])
		embed = EMBEDDINGS_CACHE[act["id"]]
		items_embeds.append(embed)
		items_embeds_dict[act["id"]] = embed
	
	similarities = cosine_similarity([hobbies], items_embeds)[0]
	
	tag_scores = {}
	for tag, state in mab_state.items():
		tag_scores[tag] = np.random.beta(state["likes"] + 1, state["dislikes"] + 1)

	scored = []
	shown_activities_ids = set(session.shown_activity_ids)
	
	for i, item in enumerate(available_items):
		if item["id"] in shown_activities_ids:
			continue
			
		score = _score_activity(
			item, i, similarities, tag_scores,
			sex, age, like_sport, free_hours, place, budget, vibe,
			exploration_noise=0.05
		)
		scored.append((item, score))

	batch = _mmr_sort(scored, items_embeds_dict, similarities, budget_size=batch_size, lambda_param=0.7)
	return batch


def get_top_ranked(good_ids, sid, sessions, db_interactor, model):
	"""Returns the top 3-5 recommendations from the pool of liked items based on pure match (no noise)."""
	if not good_ids:
		return []
	
	# Reconstruct session context
	if sid in sessions:
		session = sessions[sid]
		core = session.core
		context = session.context
	else:
		sess_res = db_interactor.get_session_by_id(sid)
		core_res = db_interactor.get_core_by_uid(sess_res["session"]["user_id"])
		if sess_res["status"] != 0 or core_res["status"] != 0:
			return []
		core = core_res["core"]
		core["hobbies"] = model.encode(core["hobbies"])
		sess_data = sess_res["session"]
		context = {
			"free_hours": float(sess_data.get("free_hours", 2)),
			"company": int(sess_data.get("company", 1)),
			"place": str(sess_data.get("place", "online")),
			"budget": int(sess_data.get("budget", 0) or 0),
			"vibe": str(sess_data.get("vibe", ""))
		}
		
	sex = int(core.get("sex", 50))
	age = int(core.get("age", 25))
	hobbies = core.get("hobbies", "")
	like_sport = int(core.get("like_sport", 0))
	free_hours = float(context.get("free_hours", 2))
	place = context.get("place", "online")
	vibe = context.get("vibe", "")
	budget = int(context.get("budget", 0))
	
	# Fetch the items
	in_clause = ','.join(map(str, good_ids))
	query = f"SELECT * FROM activities WHERE id IN ({in_clause})"
	res = cur.execute(query).fetchall()
	liked_items = list(map(lambda x: dict(x), res))
	
	if not liked_items:
		return []
		
	# Score them
	items_embeds = []
	for act in liked_items:
		if act["id"] not in EMBEDDINGS_CACHE:
			EMBEDDINGS_CACHE[act["id"]] = model.encode(act["description"] + ". " + act["tags"])
		items_embeds.append(EMBEDDINGS_CACHE[act["id"]])
		
	similarities = cosine_similarity([hobbies], items_embeds)[0]
	
	scored = []
	for i, item in enumerate(liked_items):
		# tag_scores is empty because we just want pure feature match, not MAB bias here
		score = _score_activity(
			item, i, similarities, {},
			sex, age, like_sport, free_hours, place, budget, vibe,
			exploration_noise=0.0  # ZERO noise
		)
		scored.append((item, score))
		
	scored.sort(key=lambda x: x[1], reverse=True)
	
	# Return up to 5 items
	top_count = min(5, len(scored))
	return [s[0] for s in scored[:top_count]]
