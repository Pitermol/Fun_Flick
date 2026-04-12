def create_session(db_interactor, uid, free_hours=None, company=None, place=None, budget=None, vibe=None):
	try:
		res = db_interactor.create_session(uid=uid, free_hours=float(free_hours), company=int(company), place=str(place), budget=int(budget), vibe=str(vibe))
		return res
	except Exception as e:
		return {"status": 1, "error_def": str(e)}
