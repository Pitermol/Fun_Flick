import sqlite3
import datetime
import os

DBPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "items.db")
# print(DBPATH)

def create_connection(db_path="./db.db"):
	con = sqlite3.connect(db_path)
	con.row_factory = sqlite3.Row
	cur = con.cursor()

	return con, cur

def close_connection(con):
	con.close()


class DBInteractor:
	def __init__(self):
		pass

	def create_user_log_in(self, mail=None, phone=None):
		con, cur = create_connection(DBPATH)
		try:
			if mail is None and phone is None:
				return {"status": 1, "error_def": "Mail and phone not defined"}
			if mail is None:
				query = "SELECT * FROM Users WHERE phone = ?"
				res = cur.execute(query, (phone,))
				res = res.fetchall()
				if len(res) > 0:
					uid = res[0][0]
					con.close()
					core = self.get_core_by_uid(uid)
					return {"status": 0, "id": uid, "core": core}
				query = "INSERT INTO Users (phone) VALUES (?)"
				cur.execute(query, (phone,))
			else:
				query = "SELECT * FROM Users WHERE mail = ?"
				res = cur.execute(query, (mail,))
				res = res.fetchall()
				if len(res) > 0:
					uid = res[0][0]
					con.close()
					core = self.get_core_by_uid(uid)
					return {"status": 0, "id": uid, "core": core}
				query = "INSERT INTO Users (mail) VALUES (?)"
				cur.execute(query, (mail,))
			con.commit()

			if mail is None:
				query = "SELECT * FROM Users WHERE phone = ?"
				res = cur.execute(query, (phone,))
				res = res.fetchall()
				if len(res) > 0:
					uid = res[0][0]
					con.close()
					core = self.get_core_by_uid(uid)
					return {"status": 0, "id": uid, "core": core}
			else:
				query = "SELECT * FROM Users WHERE mail = ?"
				res = cur.execute(query, (mail,))
				res = res.fetchall()
				if len(res) > 0:
					uid = res[0][0]
					con.close()
					core = self.get_core_by_uid(uid)
					return {"status": 0, "id": uid, "core": core}
			return {"status": 1, "error_def": "Unknown error"}
		finally:
			# Only close if it hasn't been closed already
			try:
				con.close()
			except:
				pass

	def fill_core_form(self, uid, sex=None, age=None, hobbies=None, like_sport=None):
		con, cur = create_connection(DBPATH)
		try:
			query = "INSERT INTO Core_form (user_id, sex, age, hobbies, like_sport) VALUES (?, ?, ?, ?, ?)"
			cur.execute(query, (uid, sex, age, hobbies, like_sport))
			con.commit()
			return {"status": 0}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

	def create_session(self, uid, free_hours=None, company=None, place=None, budget=None, vibe=None, good_swipes="", bad_swipes=""):
		con, cur = create_connection(DBPATH)
		try:
			time = datetime.datetime.now().strftime('%Y-%m-%d_%H:%M:%S')
			query = "INSERT INTO Sessions (user_id, free_hours, company, place, budget, vibe, good_swipes, bad_swipes, date_of_creation) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
			cur.execute(query, (uid, free_hours, company, place, budget, vibe, good_swipes, bad_swipes, time))
			con.commit()

			query = "SELECT id FROM Sessions WHERE user_id = ? AND date_of_creation = ?"
			res = cur.execute(query, (uid, time))
			res = res.fetchall()
			return {"status": 0, "id": res[0][0]}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

	def add_swipe(self, sid, swipe_type, activity_id):
		con, cur = create_connection(DBPATH)
		try:
			assert int(swipe_type) in [0, 1]
			if int(swipe_type) == 0:
				query = "UPDATE Sessions SET bad_swipes = bad_swipes || ? WHERE id = ?"
			else:
				query = "UPDATE Sessions SET good_swipes = good_swipes || ? WHERE id = ?"
			cur.execute(query, (str(activity_id), sid))
			con.commit()
			return {"status": 0}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

	def get_core_by_uid(self, uid):
		con, cur = create_connection(DBPATH)
		try:
			query = "SELECT * FROM Core_form WHERE user_id = ?"
			res = cur.execute(query, (uid,))
			all_res = res.fetchall()
			if not all_res:
				return {"status": 1, "error_def": "Core form not found"}
			core_dict = dict(all_res[0])
			return {"status": 0, "core": core_dict}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

	def get_sessions_by_uid(self, uid):
		con, cur = create_connection(DBPATH)
		try:
			query = "SELECT * FROM Sessions WHERE user_id = ? ORDER BY date_of_creation DESC"
			res = cur.execute(query, (uid,))
			all_res = res.fetchall()
			sessions = []
			for row in all_res:
				s = dict(row)
				# Count swipes
				good = s.get("good_swipes", "")
				bad = s.get("bad_swipes", "")
				s["likes_count"] = len(good.split(",")) if good else 0
				s["dislikes_count"] = len(bad.split(",")) if bad else 0
				sessions.append(s)
			return {"status": 0, "sessions": sessions}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

	def get_session_by_id(self, sid):
		con, cur = create_connection(DBPATH)
		try:
			query = "SELECT * FROM Sessions WHERE id = ?"
			res = cur.execute(query, (sid,))
			all_res = res.fetchall()
			if not all_res:
				return {"status": 1, "error_def": "Session not found"}
			return {"status": 0, "session": dict(all_res[0])}
		except Exception as e:
			return {"status": 1, "error_def": str(e)}
		finally:
			con.close()

# interactor = DBInteractor()
# a = interactor.create_user_log_in(mail="a@mail.ru")
# print(a)
