import sqlite3
import datetime
import os

DBPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.db")
# print(DBPATH)

def create_connection(db_path="./db.db"):
	con = sqlite3.connect(db_path)
	con.row_factory = sqlite3.Row
	cur = con.cursor()

	return con, cur

def close_connection(con):
	con.close()


class DBInteractor:  # return core form after login if present, alarm otherwise
	def __init__(self):
		# self.con, self.cur = create_connection(DBPATH)
		self.con, self.cur = None, None

	def create_user_log_in(self, mail=None, phone=None):
		self.con, self.cur = create_connection(DBPATH)
		if mail is None and phone is None:
			close_connection(self.con)
			return {"status": 1, "error_def": "Mail and phone not defined"}
		if mail == None:
			query = "SELECT * FROM Users WHERE phone = ?"
			res = self.cur.execute(query, (phone,))
			res = res.fetchall()
			if len(res) > 0:
				close_connection(self.con)
				core = self.get_core_by_uid(res[0][0])
				return {"status": 0, "id": res[0][0], "core": core}
			query = "INSERT INTO Users (phone) VALUES (?)"
			self.cur.execute(query, (phone,))
		else:
			query = "SELECT * FROM Users WHERE mail = ?"
			res = self.cur.execute(query, (mail,))
			res = res.fetchall()
			if len(res) > 0:
				close_connection(self.con)
				core = self.get_core_by_uid(res[0][0])
				return {"status": 0, "id": res[0][0], "core": core}
			query = "INSERT INTO Users (mail) VALUES (?)"
			self.cur.execute(query, (mail,))
		self.con.commit()

		if mail == None:
			query = "SELECT * FROM Users WHERE phone = ?"
			res = self.cur.execute(query, (phone,))
			res = res.fetchall()
			if len(res) > 0:
				close_connection(self.con)
				core = self.get_core_by_uid(res[0][0])
				return {"status": 0, "id": res[0][0], "core": core}
		else:
			query = "SELECT * FROM Users WHERE mail = ?"
			res = self.cur.execute(query, (mail,))
			res = res.fetchall()
			if len(res) > 0:
				close_connection(self.con)
				core = self.get_core_by_uid(res[0][0])
				return {"status": 0, "id": res[0][0], "core": core}
		close_connection(self.con)
		return {"status": 1, "error_def": "Unknown error"}

	def fill_core_form(self, uid, sex=None, age=None, hobbies=None, like_sport=None):
		self.con, self.cur = create_connection(DBPATH)
		query = "INSERT INTO Core_form (user_id, sex, age, hobbies, like_sport) VALUES (?, ?, ?, ?, ?)"
		try:
			self.cur.execute(query, (uid, sex, age, hobbies, like_sport))
			self.con.commit()
			close_connection(self.con)
			return {"status": 0}
		except Exception as e:
			close_connection(self.con)
			return {"status": 1, "error_def": str(e)}

	def create_session(self, uid, free_hours=None, company=None, place=None, props=None, vibe=None, good_swipes="", bad_swipes=""):
		self.con, self.cur = create_connection(DBPATH)
		try:
			time = datetime.datetime.now().strftime('%Y-%m-%d_%H:%M:%S')
			query = "INSERT INTO Sessions (user_id, free_hours, company, place, props, vibe, good_swipes, bad_swipes, date_of_creation) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
			self.cur.execute(query, (uid, free_hours, company, place, props, vibe, good_swipes, bad_swipes, time))
			self.con.commit()

			query = "SELECT id FROM Sessions WHERE user_id = ? AND date_of_creation = ?"
			res = self.cur.execute(query, (uid, time))
			res = res.fetchall()
			close_connection(self.con)
			return {"status": 0, "id": res[0][0]}
		except Exception as e:
			close_connection(self.con)
			return {"status": 1, "error_def": str(e)}

	def add_swipe(self, sid, swipe_type, activity_id):
		self.con, self.cur = create_connection(DBPATH)
		try:
			assert int(swipe_type) in [0, 1]
			if int(swipe_type) == 0:
				query = "UPDATE Sessions SET bad_swipes = bad_swipes || ? WHERE id = ?"
			else:
				query = "UPDATE Sessions SET good_swipes = good_swipes || ? WHERE id = ?"
			self.cur.execute(query, (str(activity_id), sid))
			self.con.commit()
			close_connection(self.con)
			return {"status": 0}
		except Exception as e:
			close_connection(self.con)
			return {"status": 1, "error_def": str(e)}

	def get_core_by_uid(self, uid):
		self.con, self.cur = create_connection(DBPATH)
		try:
			query = "SELECT * FROM Core_form WHERE user_id = ?"
			res = self.cur.execute(query, (uid,))
			res = dict(res.fetchall()[0])
			close_connection(self.con)
			return {"status": 0, "core": res}
		except Exception as e:
			close_connection(self.con)
			return {"status": 1, "error_def": str(e)}

# interactor = DBInteractor()
# a = interactor.create_user_log_in(mail="a@mail.ru")
# print(a)
