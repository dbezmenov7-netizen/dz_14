import os
import subprocess
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOLUTION_SCRIPT = os.path.join(BASE_DIR, "..", "ДЗ_13", "homework_solution.py")
RESULT_FILE = os.path.join(BASE_DIR, "..", "ДЗ_13", "clean_result.xlsx")
FOLDER_NAME = "ДЗ_14"

CLIENT_SECRET = os.path.join(BASE_DIR, "env", "oauth_client.json")
GDRIVE_TOKEN_FILE = os.path.join(BASE_DIR, "env", "token.json")
SCOPES = ["https://www.googleapis.com/auth/drive"]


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


if __name__ == "__main__":
    print("1. Запускаем homework_solution.py...")
    print("=" * 60)
    subprocess.run(["python3", SOLUTION_SCRIPT], check=True, cwd=os.path.dirname(SOLUTION_SCRIPT))
    print("=" * 60)

    upload_to_gdrive()
