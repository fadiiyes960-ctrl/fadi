import os
import requests
from flask import Flask, request

app = Flask(__name__)

CLIENT_ID = os.environ.get("CLIENT_ID")
CLIENT_SECRET = os.environ.get("CLIENT_SECRET")
BOT_TOKEN = os.environ.get("BOT_TOKEN")
GUILD_ID = os.environ.get("GUILD_ID")
REDIRECT_URI = os.environ.get("REDIRECT_URI")

DISCORD_API = "https://discord.com/api/v10"
DISCORD_OAUTH = "https://discord.com/oauth2/authorize"
@app.route("/")
def home():
    oauth_url = (
        f"{DISCORD_OAUTH}"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=identify%20guilds.join"
    )
    return f'<div style="text-align:center;margin-top:50px;font-family:sans-serif;"><a href="{oauth_url}" style="padding:15px 25px;background:#5865F2;color:white;text-decoration:none;border-radius:8px;font-size:18px;">اضغط هنا للدخول إلى السيرفر</a></div>'

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "لم يتم استلام رمز التفويض."

    token_res = requests.post(
        f"{DISCORD_API}/oauth2/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    ).json()

    access_token = token_res.get("access_token")
    if not access_token:
        return f"فشل التحقق: {token_res}"

    user_res = requests.get(
        f"{DISCORD_API}/users/@me",
        headers={"Authorization": f"Bearer {access_token}"},
    ).json()
    user_id = user_res.get("id")

    join_res = requests.put(
        f"{DISCORD_API}/guilds/{GUILD_ID}/members/{user_id}",
        headers={
            "Authorization": f"Bot {BOT_TOKEN}",
            "Content-Type": "application/json",
        },
        json={"access_token": access_token},
    )

    if join_res.status_code == 201 or join_res.status_code == 204:
        return "تم إدخالك إلى السيرفر بنجاح!"
    return f"حدث خطأ أثناء الإدخال: {join_res.text}"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
