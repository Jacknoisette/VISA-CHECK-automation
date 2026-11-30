
import os
import json
import hashlib
import requests
from bs4 import BeautifulSoup
from pathlib import Path

URL = "https://www.fr.emb-japan.go.jp/itpr_fr/v0002b.html"
STATE = Path("pvt_state.json")

def get_page_text():
    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    return "\n".join(
        line.strip()
        for line in soup.get_text(separator="\n").splitlines()
        if line.strip()
    )

def send_slack(message):
    webhook = os.environ["SLACK_WEBHOOK_URL"]
    response = requests.post(
        webhook,
        json={"text": message},
        timeout=20
    )
    response.raise_for_status()

def main():
    text = get_page_text()
    current_hash = hashlib.sha256(text.encode()).hexdigest()

    previous_hash = None
    if STATE.exists():
        previous_hash = json.loads(
            STATE.read_text(encoding="utf-8")
        ).get("hash")

    if previous_hash is None:
        print("Première vérification : référence enregistrée.")
    elif current_hash != previous_hash:
        send_slack(
            "🚨 *La page PVT Japon a changé !*\n"
            "Vérifie si les rendez-vous 2027 sont ouverts :\n"
            + URL
        )
        print("Modification détectée : alerte Slack envoyée.")
    else:
        print("Aucun changement.")

    STATE.write_text(
        json.dumps({"hash": current_hash}, indent=2),
        encoding="utf-8"
    )

if __name__ == "__main__":
    main()
