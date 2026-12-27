"""Try the real writer before going live:   ANTHROPIC_API_KEY=... python selftest.py [core|signature|deep]
Writes selftest-<tier>.pdf next to this file and prints what passed. Uses real place lookup and the real model."""
import os
import sys
import time
from datetime import date

os.environ.pop("WRITER_MODE", None)
if not os.environ.get("ANTHROPIC_API_KEY"):
    sys.exit("Set ANTHROPIC_API_KEY first.")
from app.facts import build_facts  # noqa: E402
from app.render import render_pdf  # noqa: E402
from app.tiers import check_narrative  # noqa: E402
from app.writer import write_reading  # noqa: E402

for tier in (sys.argv[1:] or ["core", "signature", "deep"]):
    t0 = time.time()
    built = build_facts(dict(tier=tier, name="Amara Grace Whitfield", dob="1990-05-17", gender="Female", timeKnown=True, birthTime="09:30", birthPlace="Nairobi, Kenya"))
    nar = write_reading(tier, built["facts"])
    assert check_narrative(tier, built["facts"], nar) == []
    pages = render_pdf(tier, built["facts"], built["render"], nar, f"selftest-{tier}.pdf", today=date.today())
    print(f"{tier}: {pages} pages in {time.time() - t0:.0f}s -> selftest-{tier}.pdf (place found: {built['facts']['place_found']})")
