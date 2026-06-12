"""
Support ticket yaratish - GitHub Issues yoki local fayl.
"""
import json
import os
import requests
from datetime import datetime
from config import GITHUB_TOKEN, GITHUB_REPO_OWNER, GITHUB_REPO_NAME


def create_github_ticket(name: str, email: str, summary: str, description: str) -> dict:
    """GitHub Issues'ga ticket yaratadi."""
    url = f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/issues"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
    }
    body = f"**Mijoz:** {name}\n**Email:** {email}\n\n---\n\n{description}"
    payload = {
        "title": f"[Support] {summary}",
        "body": body,
        "labels": ["support"],
    }
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=10)
        if r.status_code == 201:
            data = r.json()
            return {"success": True, "id": f"#{data['number']}", "url": data["html_url"], "system": "GitHub"}
        return {"success": False, "error": f"GitHub xatosi: {r.status_code}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def create_local_ticket(name: str, email: str, summary: str, description: str) -> dict:
    """Ticketni lokal JSON faylga saqlaydi."""
    ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    ticket = {
        "id": ticket_id,
        "name": name,
        "email": email,
        "summary": summary,
        "description": description,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "ochiq",
    }
    os.makedirs("./data", exist_ok=True)
    file_path = "./data/tickets.json"
    tickets = []
    if os.path.exists(file_path):
        with open(file_path) as f:
            try:
                tickets = json.load(f)
            except Exception:
                tickets = []
    tickets.append(ticket)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(tickets, f, ensure_ascii=False, indent=2)
    return {"success": True, "id": ticket_id, "url": f"tickets.json faylida saqlandi", "system": "Lokal"}


def create_ticket(name: str, email: str, summary: str, description: str) -> dict:
    """GitHub yoki lokal - avtomatik tanlaydi."""
    if GITHUB_TOKEN and GITHUB_REPO_OWNER and GITHUB_REPO_NAME:
        return create_github_ticket(name, email, summary, description)
    return create_local_ticket(name, email, summary, description)
