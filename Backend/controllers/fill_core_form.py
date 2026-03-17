def fill_core_form(db_interactor, uid, sex=None, age=None, hobbies=None, like_sport=None):
	try:
		# if type(sex) != int:
		# 	sex = None
		# if type(age) != int:
		# 	age = None
		# if type(hobbies) != str:
		# 	hobbies = None
		# if type(like_sport) != int:
		# 	like_sport = None
		res = db_interactor.fill_core_form(uid=int(uid), sex=int(sex), age=int(age), hobbies=hobbies, like_sport=int(like_sport))
		return res
	except Exception as e:
		return {"status": 1, "error_def": str(e)}
