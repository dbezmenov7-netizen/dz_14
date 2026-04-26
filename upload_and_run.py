import os
import subprocess
import argparse
import requests
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOLUTION_SCRIPT = os.path.join(BASE_DIR, "..", "ДЗ_13", "homework_solution.py")
RESULT_FILE = os.path.join(BASE_DIR, "..", "ДЗ_13", "clean_result.xlsx")
FOLDER_NAME = "ДЗ_14"

# Google Drive
CLIENT_SECRET = os.path.join(BASE_DIR, "env", "oauth_client.json")
GDRIVE_TOKEN_FILE = os.path.join(BASE_DIR, "env", "token.json")
SCOPES = ["https://www.googleapis.com/auth/drive"]

# Yandex Disk
YADISK_TOKEN_FILE = os.path.join(BASE_DIR, "env", "yadisk_token.txt")
YADISK_API_BASE = "https://cloud-api.yandex.net/v1/disk"


# ── Google Drive ──────────────────────────────────────────────────────────────

def get_drive_service():
    creds = None
    if os.path.exists(GDRIVE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(GDRIVE_TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(GDRIVE_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return build("drive", "v3", credentials=creds)


def gdrive_find_folder(service, name):
    result = service.files().list(
        q=f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id, name)"
    ).execute()
    files = result.get("files", [])
    return files[0]["id"] if files else None


def gdrive_upload(service, file_path, folder_id):
    file_name = os.path.basename(file_path)
    metadata = {"name": file_name, "parents": [folder_id]}
    media = MediaFileUpload(
        file_path,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    uploaded = service.files().create(
        body=metadata, media_body=media, fields="id, name"
    ).execute()
    return uploaded


def upload_to_gdrive():
    print("\n[Google Drive] Подключаемся...")
    service = get_drive_service()

    print(f"[Google Drive] Ищем папку '{FOLDER_NAME}'...")
    folder_id = gdrive_find_folder(service, FOLDER_NAME)
    if not folder_id:
        print(f"[Google Drive] Папка '{FOLDER_NAME}' не найдена!")
        return
    print(f"[Google Drive] Папка найдена, ID: {folder_id}")

    print("[Google Drive] Загружаем clean_result.xlsx...")
    result = gdrive_upload(service, RESULT_FILE, folder_id)
    print(f"[Google Drive] Файл '{result['name']}' загружен, ID: {result['id']}")
    print(f"[Google Drive] Готово! Файл доступен в папке {FOLDER_NAME} на Google Drive.")


# ── Yandex Disk ───────────────────────────────────────────────────────────────

def get_yadisk_token():
    if not os.path.exists(YADISK_TOKEN_FILE):
        raise FileNotFoundError(
            f"Файл с токеном не найден: {YADISK_TOKEN_FILE}\n"
            "Получите OAuth-токен на https://oauth.yandex.ru/ и сохраните его в env/yadisk_token.txt"
        )
    with open(YADISK_TOKEN_FILE) as f:
        return f.read().strip()


def yadisk_headers(token):
    return {"Authorization": f"OAuth {token}"}


def yadisk_create_folder(token, path):
    r = requests.put(
        f"{YADISK_API_BASE}/resources",
        headers=yadisk_headers(token),
        params={"path": path},
    )
    if r.status_code == 409:
        print(f"[Яндекс Диск] Папка '{path}' уже существует")
    elif r.status_code == 201:
        print(f"[Яндекс Диск] Папка '{path}' создана")
    else:
        r.raise_for_status()


def yadisk_upload_file(token, local_path, remote_path):
    r = requests.get(
        f"{YADISK_API_BASE}/resources/upload",
        headers=yadisk_headers(token),
        params={"path": remote_path, "overwrite": "true"},
    )
    r.raise_for_status()
    upload_url = r.json()["href"]

    with open(local_path, "rb") as f:
        resp = requests.put(upload_url, data=f)
    resp.raise_for_status()
    print(f"[Яндекс Диск] Файл '{os.path.basename(local_path)}' загружен → {remote_path}")


def upload_to_yadisk():
    print("\n[Яндекс Диск] Читаем токен...")
    token = get_yadisk_token()
    print("[Яндекс Диск] Токен загружен.")

    remote_folder = f"disk:/{FOLDER_NAME}"
    remote_file = f"{remote_folder}/clean_result.xlsx"

    print(f"[Яндекс Диск] Создаём папку '{FOLDER_NAME}'...")
    yadisk_create_folder(token, remote_folder)

    print("[Яндекс Диск] Загружаем clean_result.xlsx...")
    yadisk_upload_file(token, RESULT_FILE, remote_file)
    print(f"[Яндекс Диск] Готово! Файл доступен в папке {FOLDER_NAME} на Яндекс Диске.")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Запустить homework_solution.py и загрузить результат в облако"
    )
    parser.add_argument(
        "--target",
        choices=["gdrive", "yadisk", "both"],
        default="both",
        help="Куда загружать: gdrive, yadisk или both (по умолчанию: both)",
    )
    args = parser.parse_args()

    print("1. Запускаем homework_solution.py...")
    print("=" * 60)
    subprocess.run(["python3", SOLUTION_SCRIPT], check=True, cwd=os.path.dirname(SOLUTION_SCRIPT))
    print("=" * 60)

    if args.target in ("gdrive", "both"):
        upload_to_gdrive()

    if args.target in ("yadisk", "both"):
        upload_to_yadisk()
