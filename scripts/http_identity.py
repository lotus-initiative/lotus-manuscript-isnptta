"""User-Agent string for requests to public APIs (Wikidata, QLever, IDSM, Crossref, PubChem, ChEMBL).

Several of these services ask automated clients to identify themselves, and
Crossref routes requests that carry a contact address to its faster "polite"
pool. The contact address is read from the LOTUS_CONTACT environment variable
so that it is never stored in the repository. Without it, requests carry only
the project name and URL.
"""

from __future__ import annotations

import os

REPO_URL = "https://github.com/lotus-initiative/lotus-manuscript-isnptta"


def user_agent() -> str:
    contact = os.environ.get("LOTUS_CONTACT", "").strip()
    suffix = f"; mailto:{contact}" if contact else ""
    return f"lotus-manuscript-isnptta/0.1 ({REPO_URL}{suffix})"


USER_AGENT = user_agent()
