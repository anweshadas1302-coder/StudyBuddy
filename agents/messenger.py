import os
from datetime import datetime
from pathlib import Path

import requests

from agents.base import Agent

DIGESTS = Path(__file__).resolve().parent.parent / "digests"


class MessagingAgent(Agent):
    name = "messenger"

    def send(self, title, markdown):
        DIGESTS.mkdir(exist_ok=True)
        path = DIGESTS / f"{datetime.now():%Y%m%d-%H%M}.md"
        path.write_text(markdown, encoding="utf-8")
        token, user = os.getenv("PUSHOVER_TOKEN"), os.getenv("PUSHOVER_USER")
        if not (token and user):
            self.log(f"digest saved to digests/{path.name} (no Pushover keys, so no push sent)")
            return
        try:
            r = requests.post("https://api.pushover.net/1/messages.json",
                              data={"token": token, "user": user, "title": title,
                                    "message": markdown[:1000]}, timeout=15)
            r.raise_for_status()
            self.log("push notification sent")
        except Exception as e:
            self.log(f"push failed: {e}")
