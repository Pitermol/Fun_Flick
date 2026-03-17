import json
from sentence_transformers import SentenceTransformer
import copy
import sqlite3
import random
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import os

DBPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.db")
def create_connection(db_path="../items.db"):
	con = sqlite3.connect(db_path, check_same_thread=False)
	con.row_factory = sqlite3.Row
	cur = con.cursor()

	return con, cur

con, cur = create_connection(DBPATH)

def compute_initial_batch(core, session):
	context = session["context"]
	query = f"SELECT * FROM activities WHERE online = {context["place"] == "online"} AND players_min <= {context['company']} AND players_max >= {context['company']}"
	available_items = cur.execute(query)
	available_items = available_items.fetchall()
	available_items = list(map(lambda x: dict(x), available_items))
	batch = random.sample(available_items, 7)
	return batch

def compute_new_batch(session, model, batch_size=7):
	sex = int(session.core["sex"])
	age = int(session.core["age"])
	hobbies = session.core["hobbies"]
	like_sport = int(session.core["like_sport"])

	free_hours = float(session.context["free_hours"])
	company = int(session.context["company"])
	place = session.context["place"]
	props = session.context["props"].split(",")
	vibe = session.context["vibe"]
	likes = session.likes.split(",")
	dislikes = session.dislikes.split(",")
	mab_state = session.mab_state

	query = f"SELECT * FROM activities WHERE online = {place == "online"} AND players_min <= {company} AND players_max >= {company} AND time <= {free_hours*60*1.2} AND CAST(age_group as INT) <= {age} AND is_active = {like_sport}"
	available_items = cur.execute(query)
	available_items = available_items.fetchall()
	items_embeds = []
	for act in available_items:
		embed = model.encode(act["description"] + ". " + act["tags"])
		items_embeds.append(embed)
	similarities = cosine_similarity([hobbies], items_embeds)[0]
	tag_scores = {}
	for tag, state in mab_tags.items():
		tag_scores[tag] = np.random.beta(state["likes"] + 1, state["dislikes"] + 1)

	activities_scores = {}
	for i, item in enumerate(available_items):
		time_score = 1 - abs(item["time"] - free_hours * 60) / 500 * 1
		if item["time"] > free_hours * 60:
			time_score *= 0.7
		gender_score = 1 - abs(sex * 100 - item["gender"]) / 100
		props_score = 1
		needed_props = item["props"].split(",")
		for prop in needed_props:
			best_match, score = process.extractOne(prop.lower(), [up.lower() for up in props])
			if score < 80:
				props_score /= 3
		best_match, score = process.extractOne(vibe.lower(), [tag.lower() for tag in item["tags"].split(",")])
		mood_score = score / 100
		mab_score = tag_scores[item["subcatagory"]]
		cosine_score = similarities[i]
		activities_scores[item["id"]] = 0.3 * cosine_score + 0.3 * mab_score + 0.2 * mood_score + 0.2 * props_score + 0.2 * gender_score + 0.2 * time_score

	shown_activities = set(session.batch)
	top_activities = sorted(
		[(aid, score) for aid, score in activities_scores.items() if aid not in shown_activities],
		key=lambda x: x[1],
		reverse=True
	)[:batch_size]
	
	return [aid for aid, _ in top_activities]
