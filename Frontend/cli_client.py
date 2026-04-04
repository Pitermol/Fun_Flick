import requests


url = "http://127.0.0.1:5000"

mail_phone = input("Почта или телефон: ")
ans = requests.post(f"{url}/api/login", {"mail": mail_phone})
print(ans.text)
ans = ans.json()
print(ans)
uid = ans["id"]
print(f"Пользователь с ID = {uid}")

if ans["core"]["status"] == 1:
	print("Создание core анкеты")
	sex = int(input("Ваш пол: м - 0, ж - 1: "))
	age = int(input("Возраст: "))
	hobbies = input("3 хобби через запятую без пробелов: ")
	sport = int(input("Любите ли спорт: нет - 0, да - 1: "))
	core = {"uid": uid, "sex": sex, "age": age, "hobbies": hobbies, "like_sport": sport}
	ans = requests.post(f"{url}/api/fill_core_form", core)
	ans = ans.json()
	if ans["status"] == 0:
		print("успешно")
	else:
		print(f"Ошибка: {ans['error_def']}")
		quit(1)
else:
	print(f"Core анкета: {ans['core']['core']}")
	core = ans["core"]["core"]

print("Создание сессии")
free_hours = float(input("Сколько свободных часов? Можно нецелое число: "))
company = int(input("Размер компании: "))
place = input("Вам нужны онлайн активности или офлайн? Введите online / offline: ")
props = input("Введите через запятую без пробелов реквизит, который у вас есть: ")
vibe = input("Какого типа активности предпочтительнее сейчас? Например, повеселиться / подумать / поспокойнее: ")
session_quest = {"uid": uid, "free_hours": free_hours, "company": company, "place": place, "props": props, "vibe": vibe}
ans = requests.post(f"{url}/api/create_session", session_quest)
ans = ans.json()
if ans["status"] == 0:
	print("успешно\n")
	sid = ans["id"]
	batch = ans["batch"]
else:
	print(f"Ошибка: {ans['error_def']}")
	quit(1)

j = 0
while True:
	j += 1
	print("-" * 20)
	print(j, "батч")
	if not batch:
		print("Больше нет подходящих активностей!")
		break
	for i in range(len(batch)):
		activity = batch[i]
		act_id = activity["id"]
		subcat = activity["subcategory"]
		name = activity["name"]
		desc = activity["description"]
		props = activity["props"]
		players_max = activity["players_max"]
		time = activity["time"]
		print(name, "\n", desc, "\n", "Что необходимо:", props, "\n", "Максимум человек:", players_max, "\n", "Время в минутах:", time)
		like = int(input("нравится - 1, не нравится - 0: "))
		ans = requests.post(f"{url}/api/swipe", {"sid": sid, "activity_id": act_id, "activity_subcat": subcat, "like": like})
		ans = ans.json()
		print()
	ans = requests.post(f"{url}/api/generate_batch", {"sid": sid})
	ans = ans.json()
	batch = ans["batch"]
