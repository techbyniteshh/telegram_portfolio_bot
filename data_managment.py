import os
import requests
from dotenv import load_dotenv

load_dotenv()

sheets_url = os.getenv("SHEETS_URL")


def push_to_sheet(time_stamp:str,first_name:str,last_name:str,chat_id:int,):

    payload = {
        "token": "",  # Match SHARED_SECRET if enabled
        "sheet": "Sheet1",
        "rows": [
            [f"{time_stamp}", f"{first_name}", f"{last_name}", f"{chat_id}"]
        ],
    }

    resp = requests.post(sheets_url, json=payload, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(f"Apps Script error: {data}")
    print("Appended:", data)

def get_from_sheet():
    

    sheets_url = os.getenv("SHEETS_URL")
    token = os.getenv("SHEETS_TOKEN", "")

    if not sheets_url:
        raise ValueError("SHEETS_URL is missing in .env or environment.")

    params = {
        "sheet": "Sheet1",
        "format": "objects",  # Use "raw" for list-of-lists
        "limit": 20,
        "offset": 0,
    }
    if token:
        params["token"] = token

    resp = requests.get(sheets_url, params=params, timeout=15)
    print("Status:", resp.status_code, "Content-Type:", resp.headers.get("Content-Type"))
    resp.raise_for_status()

    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(f"Apps Script error: {data}")

    print(f"Sheet: {data['sheet']} | Returned {data['count']} of {data['totalRows']} rows")
    for row in data["rows"]:
        print(row)

def get_social_links():
    return f""