from urllib.parse import unquote
import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("PORTAL_USERNAME")
PASSWORD = os.getenv("PORTAL_PASSWORD")

SSO_BASE = "https://ssolive.myclassboard.com"
PORTAL_BASE = "https://ryandbeta.myclassboard.com"
CLIENT_ID = "5WAOCBTNLRCWBWO0BECH"
CALLBACK_URL = PORTAL_BASE + "/sso/Callback"
STUDENT_ENROLLMENT_ID = "425295"


def login():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    })

    authorize_url = (
        SSO_BASE + "/connect/authorize/callback"
        "?client_id=" + CLIENT_ID +
        "&redirect_uri=" + CALLBACK_URL +
        "&response_type=code"
        "&scope=openid profile offline_access"
    )
    response = session.get(authorize_url)
    print("Login page status:", response.status_code)

    soup = BeautifulSoup(response.text, "html.parser")

    token_field = soup.find("input", {"name": "__RequestVerificationToken"})
    token = token_field["value"] if token_field else ""

    encrypted_field = soup.find("input", {"name": "encryptedData"})
    encrypted_data = encrypted_field["value"] if encrypted_field else ""

    print("Token found:", bool(token), "| encryptedData found:", bool(encrypted_data))

    payload = {
        "Username": USERNAME,
        "Password": PASSWORD,
        "RememberLogin": ["true", "false"],
        "__RequestVerificationToken": token,    
        "encryptedData": encrypted_data,
        "button": "login",
        "ReturnUrl": unquote(response.url.split("ReturnUrl=")[-1]) if "ReturnUrl=" in response.url else "",
    }

    # POST login - returns 302 if credentials accepted
    response = session.post(
        response.url,
        data=payload,
        allow_redirects=False,
        headers={
            "Referer": response.url,
            "Origin": SSO_BASE,
            "Content-Type": "application/x-www-form-urlencoded",
        }
    )
    print("POST status:", response.status_code)

    # Follow redirects automatically now
    response = session.get(PORTAL_BASE + "/StudentERP/", allow_redirects=True)
    print("Portal URL:", response.url[:90])
    print("Logged in?", "StudentERP" in response.url and "Error" not in response.url)

    return session

if __name__ == "__main__":
    session = login()