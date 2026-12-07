import os
import requests
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = os.urandom(24)

CLIENT_ID = "67019e8f49fc49a6b71cda848ea097a2"
CLIENT_SECRET = "8d88849ce8c74ecea4098b9f4a38ad82"

# Автоматический выбор Redirect URI в зависимости от того, где запущен проект
if "RENDER" in os.environ:
    REDIRECT_URI = "https://portfolio-rryb.onrender.com/callback"
else:
    REDIRECT_URI = "http://127.0.0.1:8080/callback"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/magic")
def magic():
    user = session.get("user")
    return render_template("magic.html", user=user)


@app.route("/login")
def login():
    auth_url = (
        f"https://oauth.yandex.ru/authorize?response_type=code"
        f"&client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}"
    )
    return redirect(auth_url)


@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "Ошибка авторизации: код не получен", 400

    token_res = requests.post(
        "https://oauth.yandex.ru/token",
        data={
            "grant_type": "authorization_code",
            "code": code,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": REDIRECT_URI,
        },
    ).json()

    access_token = token_res.get("access_token")
    if not access_token:
        return f"Ошибка получения токена: {token_res}", 400

    user_info = requests.get(
        "https://login.yandex.ru/info?format=json",
        headers={"Authorization": f"OAuth {access_token}"},
    ).json()

    avatar_id = user_info.get("default_avatar_id")
    avatar_url = (
        f"https://avatars.yandex.net/get-yapic/{avatar_id}/islands-200"
        if avatar_id and not user_info.get("is_avatar_empty")
        else ""
    )

    session["user"] = {
        "name": user_info.get("first_name", "Гость"),
        "full_name": user_info.get("real_name", ""),
        "login": user_info.get("login", ""),
        "avatar": avatar_url,
    }

    return redirect(url_for("magic"))


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("magic"))


if __name__ == "__main__":
    app.run(debug=True, port=8080)