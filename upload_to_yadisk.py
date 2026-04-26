import os
import subprocess
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOLUTION_SCRIPT = os.path.join(BASE_DIR, "..", "ДЗ_13", "homework_solution.py")
RESULT_FILE = os.path.join(BASE_DIR, "..", "ДЗ_13", "clean_result.xlsx")
FOLDER_NAME = "ДЗ_14"

YADISK_TOKEN_FILE = os.path.join(BASE_DIR, "env", "yadisk_token.txt")
YADISK_API_BASE = "https://cloud-api.yandex.net/v1/disk"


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


if __name__ == "__main__":
    print("1. Запускаем homework_solution.py...")
    print("=" * 60)
    subprocess.run(["python3", SOLUTION_SCRIPT], check=True, cwd=os.path.dirname(SOLUTION_SCRIPT))
    print("=" * 60)

    upload_to_yadisk()
