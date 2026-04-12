from flask import Flask, request
from flask import jsonify
from controllers.login import login
from controllers.fill_core_form import fill_core_form
from controllers.create_session import create_session
from controllers.add_swipe import add_swipe
from DB.db_interaction import DBInteractor
from pydantic import BaseModel
import torch
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import logging
import json
from ml import *
# from mangum import Mangum

app = Flask(__name__)
db_interactor = DBInteractor()
sessions = {}

# Автоматически загружать модель в видеокарту, если доступна
device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device=device)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.before_request
def log_request_info():
    logger.info(f"Запрос: {request.method} {request.url} от {request.remote_addr}")

class Session(BaseModel):
	session_id: int
	user_id: int
	core: dict
	context: dict
	likes: list[int] = []
	dislikes: list[int] = []
	mab_state: dict[str, dict] = {}  # {activity_subcategory: {likes, dislikes}}
	batch: list[dict] = []
	next_batch: list[dict] = []
	shown_activity_ids: list[int] = []
	current_batch_swipes: int = 0

@app.route("/")
def index():
	return {}

@app.route("/api/login", methods=['POST'])
def api_login():
	payload = request.form
	if "mail" in payload:
		res = login(db_interactor, payload["mail"])
	else:
		res = login(db_interactor, payload["phone"])
	ans = jsonify(res)
	return ans

@app.route("/api/fill_core_form", methods=['POST'])
def api_fill_core_form():
	payload = request.form
	res = fill_core_form(db_interactor, int(payload["uid"]), int(payload["sex"]), int(payload["age"]), payload["hobbies"], int(payload["like_sport"]))
	ans = jsonify(res)
	return ans

@app.route("/api/create_session", methods=['POST'])
def api_create_session():
	payload = request.form
	res = create_session(db_interactor, int(payload["uid"]), float(payload["free_hours"]), int(payload["company"]), payload["place"], int(payload["budget"] if "budget" in payload else 0), payload["vibe"])
	sid = int(res["id"])
	res1 = db_interactor.get_core_by_uid(int(payload["uid"]))["core"]
	res1["hobbies"] = model.encode(res1["hobbies"])
	batch = compute_initial_batch(res1, {"context": {"free_hours": float(payload["free_hours"]), "company": int(payload["company"]), "place": payload["place"], "budget": int(payload.get("budget", 0)), "vibe": payload["vibe"]}})	
	cur_session = Session(session_id=sid, user_id=payload["uid"], core=res1, context={"free_hours": float(payload["free_hours"]), "company": int(payload["company"]), "place": payload["place"], "budget": int(payload.get("budget", 0)), "vibe": payload["vibe"]}, batch=batch)
	cur_session.shown_activity_ids.extend([item["id"] for item in batch])
	sessions[sid] = cur_session
	res["batch"] = batch
	ans = jsonify(res)
	return ans

@app.route("/api/swipe", methods=['POST'])
def api_swipe():
	payload = request.form
	session = sessions.get(int(payload["sid"]))
	if session:
		activity_id = int(payload["activity_id"])
		activity_subcategory = payload["activity_subcat"]
		like = int(payload["like"])
		if like:
			session.likes.append(activity_id)
		else:
			session.dislikes.append(activity_id)
		session.mab_state[activity_subcategory] = session.mab_state.get(activity_subcategory, {"likes": 0, "dislikes": 0})
		session.mab_state[activity_subcategory]["likes" if like else "dislikes"] += 1
		add_swipe(db_interactor, int(payload["sid"]), like, activity_id)
		
		session.current_batch_swipes += 1
		# Pre-compute next batch when 2 items are remaining
		if session.current_batch_swipes == len(session.batch) - 2 and len(session.next_batch) == 0:
			session.next_batch = compute_new_batch(session, model)
			
		sessions[int(payload["sid"])] = session
		return {"status": 0}
	return {"status": 1}

@app.route("/api/generate_batch", methods=['POST'])
def api_get_new_batch():
	payload = request.form
	sid = int(payload["sid"])
	session = sessions.get(sid)
	if session:
		if len(session.next_batch) == 0:
			session.next_batch = compute_new_batch(session, model)
		session.batch = session.next_batch
		session.next_batch = []
		session.current_batch_swipes = 0
		session.shown_activity_ids.extend([item["id"] for item in session.batch])
		return {"status": 0, "batch": session.batch}
	else:
		return {"status": 1}

@app.route("/api/user_sessions", methods=['POST'])
def api_user_sessions():
	payload = request.form
	uid = int(payload["uid"])
	res = db_interactor.get_sessions_by_uid(uid)
	return jsonify(res)

@app.route("/api/resume_session", methods=['POST'])
def api_resume_session():
	payload = request.form
	sid = int(payload["sid"])
	uid = int(payload["uid"])
	
	# If session is already in memory, return its current batch
	if sid in sessions:
		session = sessions[sid]
		return jsonify({"status": 0, "id": sid, "batch": session.batch})
	
	# Otherwise, reload from DB and recreate in-memory session
	sess_res = db_interactor.get_session_by_id(sid)
	if sess_res["status"] != 0:
		return jsonify({"status": 1, "error_def": "Session not found"})
	
	sess_data = sess_res["session"]
	core_res = db_interactor.get_core_by_uid(uid)
	if core_res["status"] != 0:
		return jsonify({"status": 1, "error_def": "Core not found"})
	
	core = core_res["core"]
	core["hobbies"] = model.encode(core["hobbies"])
	
	context = {
		"free_hours": float(sess_data.get("free_hours", 2)),
		"company": int(sess_data.get("company", 1)),
		"place": str(sess_data.get("place", "online")),
		"budget": int(sess_data.get("budget", 0) or 0),
		"vibe": str(sess_data.get("vibe", ""))
	}
	
	# Parse existing swipes
	good_str = sess_data.get("good_swipes", "")
	bad_str = sess_data.get("bad_swipes", "")
	good_ids = [int(x) for x in good_str.split(",") if x.strip()]
	bad_ids = [int(x) for x in bad_str.split(",") if x.strip()]
	shown_ids = good_ids + bad_ids
	
	# Generate a fresh batch for the resumed session
	batch = compute_initial_batch(core, {"context": context})
	# Filter out already shown activities
	batch = [item for item in batch if item["id"] not in shown_ids]
	if not batch:
		# try compute_new_batch  
		cur_session = Session(
			session_id=sid, user_id=uid, core=core, context=context,
			likes=good_ids, dislikes=bad_ids, shown_activity_ids=shown_ids
		)
		sessions[sid] = cur_session
		batch = compute_new_batch(cur_session, model)
		cur_session.batch = batch
	else:
		cur_session = Session(
			session_id=sid, user_id=uid, core=core, context=context,
			likes=good_ids, dislikes=bad_ids, shown_activity_ids=shown_ids,
			batch=batch
		)
		cur_session.shown_activity_ids.extend([item["id"] for item in batch])
		sessions[sid] = cur_session
	
	return jsonify({"status": 0, "id": sid, "batch": batch, "likes": good_ids, "dislikes": bad_ids})

@app.route("/api/top_recommendations", methods=['POST'])
def api_top_recommendations():
	payload = request.form
	sid = int(payload["sid"])
	
	if sid in sessions:
		session = sessions[sid]
		good_ids = session.likes
	else:
		sess_res = db_interactor.get_session_by_id(sid)
		if sess_res["status"] != 0:
			return jsonify({"status": 1, "error_def": "Session not found"})
		good_str = sess_res["session"].get("good_swipes", "")
		good_ids = [int(x) for x in good_str.split(",") if x.strip()]
		
	if not good_ids:
		return jsonify({"status": 0, "top": []})
		
	# Compute ranking among good_ids
	# To do this correctly, we will just call a ranking function from ml
	best_items = get_top_ranked(good_ids, sid, sessions, db_interactor, model)
	return jsonify({"status": 0, "top": best_items})


# handler = Mangum(app)

if __name__ == "__main__":
	print(1)
	app.run(host="0.0.0.0", port=5000)

