def create_session(db_interactor, uid, free_hours=None, company=None, place=None, props=None, vibe=None):
	try:
		# if type(free_hours) != float:
		# 	free_hours = None
		# if type(company) != int:
		# 	company = None
		# if type(place) != str:
		# 	place = None
		# if type(props) != str:
		# 	props = None
		# if type(vibe) != str:
		# 	vibe = None

		res = db_interactor.create_session(uid=uid, free_hours=float(free_hours), company=int(company), place=str(place), props=str(props), vibe=str(vibe))
		return res
	except Exception as e:
		return {"status": 1, "error_def": str(e)}
