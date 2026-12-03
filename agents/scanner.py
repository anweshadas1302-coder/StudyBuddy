import re
import xml.etree.ElementTree as ET

import requests

from agents import state
from agents.base import Agent
from agents.config import FEEDS

ATOM = "{http://www.w3.org/2005/Atom}"


def _clean(s):
    return " ".join(re.sub(r"<[^>]+>", " ", s or "").split())


def parse_feed(content):
    root = ET.fromstring(content)
    items = []
    for e in root.iter(ATOM + "entry"):
        items.append({"title": _clean(e.findtext(ATOM + "title")),
                      "link": (e.findtext(ATOM + "id") or "").strip(),
                      "text": _clean(e.findtext(ATOM + "summary"))})
    for e in root.iter("item"):
        items.append({"title": _clean(e.findtext("title")),
                      "link": (e.findtext("link") or "").strip(),
                      "text": _clean(e.findtext("description"))})
    return items


class ScannerAgent(Agent):
    name = "scanner"

    def run(self):
        seen = set(state.load("seen.json", []))
        found = {}
        for url in FEEDS:
            try:
                r = requests.get(url, headers={"User-Agent": "StudyBuddy/1.0"}, timeout=20)
                r.raise_for_status()
                items = parse_feed(r.content)
            except Exception as e:
                self.log(f"feed failed: {e}")
                continue
            new = [i for i in items if i["link"] and i["link"] not in seen and i["text"]]
            self.log(f"{len(new)} new of {len(items)} items")
            for i in new:
                found[i["link"]] = i
        return list(found.values())

    def mark_seen(self, links):
        seen = set(state.load("seen.json", []))
        seen.update(links)
        state.save("seen.json", sorted(seen))
