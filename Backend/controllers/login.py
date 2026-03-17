# from pathlib import Path
# import sys
# parent_dir = Path(__file__).parent.parent
# sys.path.append(str(parent_dir))
# from DB.db_interaction import DBInteractor

def login(db_interactor, mail=None, phone=None):
	try:
		if type(mail) != str:
			mail = None
		if type(phone) != str:
			phone = None

		res = db_interactor.create_user_log_in(mail=mail, phone=phone)
		return res
	except Exception as e:
		return {"status": 1, "error_def": str(e)}

