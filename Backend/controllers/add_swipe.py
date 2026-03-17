def add_swipe(db_interactor, sid, swipe_type, activity_id):
	try:
		res = db_interactor.add_swipe(sid=sid, swipe_type=swipe_type, activity_id=activity_id)
		return res
	except Exception as e:
		return {"status": 1, "error_def": str(e)}
