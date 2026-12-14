#!/usr/bin/env python3
"""HTTP-перевірки Identity та ролей; паролі і токени не записуються."""
import json
import os
import secrets
import urllib.error
import urllib.request
from pathlib import Path

BASE = os.environ.get("LAB5_BASE_URL", "http://127.0.0.1:5084").rstrip("/")
results = []
tokens = {}
secrets_to_hide = set()

def redact(value):
    if isinstance(value, dict):
        return {key: ("[приховано]" if key.lower() in
                       {"accesstoken", "refreshtoken", "password", "token"}
                       else redact(item)) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        for secret in secrets_to_hide:
            value = value.replace(secret, "[приховано]")
    return value

def check(label, method, path, expected, payload=None, role="Anonymous", token=None):
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token is None:
        token = tokens.get(role)
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path,
        data=json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None,
        headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            status, raw = response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read().decode()
    try:
        data = json.loads(raw) if raw else None
    except ValueError:
        data = raw
    if isinstance(data, dict):
        for key in ("accessToken", "refreshToken"):
            if data.get(key):
                secrets_to_hide.add(data[key])
    results.append({"test": label, "method": method, "path": path, "role": role,
                    "expected": expected, "status": status, "response": redact(data)})
    if status != expected:
        raise AssertionError(f"{label}: очікувався {expected}, отримано {status}")
    print(f"{method:6} {status} {role:13} {label}")
    return data

def login(role, email, password):
    secrets_to_hide.add(password)
    response = check("Вхід " + role, "POST", "/login?useCookies=false", 200,
                     {"email": email, "password": password})
    assert response["tokenType"] == "Bearer" and response["accessToken"] and response["refreshToken"]
    tokens[role] = response["accessToken"]
    me = check("Роль облікового запису", "GET", "/api/account/me", 200, role=role)
    assert set(me["roles"]) == {role}
    return response

email = "participant-" + secrets.token_hex(6) + "@example.test"
password = "Lab5!Aa9-" + secrets.token_hex(16)
secrets_to_hide.add(password)
song = {"title": "Тестова пісня", "originalArtist": "MusicContest",
        "durationSeconds": 200, "key": "до мажор"}
check("Публічний каталог", "GET", "/api/songs?page=1&amount=2", 200)
check("Запит без токена", "GET", "/api/performances", 401)
check("Запис без токена", "POST", "/api/songs", 401, song)
check("Реєстрація зі слабким паролем", "POST", "/register", 400,
      {"email": "weak-" + email, "password": "x"})
check("Реєстрація учасника", "POST", "/register", 200,
      {"email": email, "password": password, "role": "Administrator"})
check("Повторна реєстрація", "POST", "/register", 400,
      {"email": email, "password": password})
check("Невірний пароль", "POST", "/login?useCookies=false", 401,
      {"email": email, "password": "Wrong!Aa9-password"})
check("Некоректний Bearer", "GET", "/api/account/me", 401, token="invalid-token")
participant_login = login("Participant", email, password)
check("Виступи після входу", "GET", "/api/performances?page=1&amount=2", 200, role="Participant")
check("Учасник не редагує каталог", "POST", "/api/songs", 403, song, "Participant")
created = check("Учасник реєструє власний виступ", "POST", "/api/performances/submit", 201,
                {"stageName": "Навчальна учасниця", "songDatabaseId": 1,
                 "participantDatabaseId": 1, "score": 100, "isCompleted": True}, "Participant")
assert created["score"] == 0 and not created["isCompleted"]
assert created["participantDatabaseId"] != 1
path = "/api/performances/" + created["id"]
check("Учасник не виставляє оцінку", "PUT", path + "/score", 403,
      {"score": 90, "isCompleted": True}, "Participant")
check("Учасник не видаляє виступ", "DELETE", path, 403, role="Participant")
for role in ("Jury", "Administrator"):
    login(role, os.environ["IdentitySeed__" + role + "Email"],
          os.environ["IdentitySeed__" + role + "Password"])
check("Журі не створює пісні", "POST", "/api/songs", 403, song, "Jury")
check("Журі оцінює виступ", "PUT", path + "/score", 204,
      {"score": 91.5, "isCompleted": True}, "Jury")
rated = check("Перевірка оцінки", "GET", path, 200, role="Participant")
assert rated["score"] == 91.5 and rated["isCompleted"]
assert rated["participantDatabaseId"] == created["participantDatabaseId"]
assert rated["songDatabaseId"] == created["songDatabaseId"]
check("Журі не видаляє виступ", "DELETE", path, 403, role="Jury")
new_song = check("Адміністратор додає пісню", "POST", "/api/songs", 201, song, "Administrator")
song_path = "/api/songs/" + new_song["id"]
check("Адміністратор змінює пісню", "PUT", song_path, 204,
      dict(song, title="Оновлена тестова пісня"), "Administrator")
check("Адміністратор видаляє пісню", "DELETE", song_path, 204, role="Administrator")
check("Адміністратор видаляє виступ", "DELETE", path, 204, role="Administrator")
check("Видалений виступ", "GET", path, 404, role="Participant")
renewed = check("Оновлення токена", "POST", "/refresh", 200,
                {"refreshToken": participant_login["refreshToken"]})
assert renewed["accessToken"] and renewed["tokenType"] == "Bearer"
check("Доступ з оновленим токеном", "GET", "/api/account/me", 200,
      role="Participant", token=renewed["accessToken"])

root = Path(__file__).resolve().parents[1]
output = root / "docs/Lab5_http_results.json"
output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Перевірено {len(results)} HTTP-запитів. Результати: {output}")
