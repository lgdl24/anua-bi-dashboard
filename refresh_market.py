"""Run on a hosted runner. Only the aggregate release and a health receipt are public."""
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parent
FIELDS = {
    "product_performance": "channel product day brand name currency price regular rating review_count rank stock promotion price_d1 price_d7 price_d30 reviews_d1 reviews_d7 reviews_d30 rating_d1 previous_promotion previous_stock discount_pct",
    "customer_voice": "channel product review_date lang sentiment n comparable mismatch",
    "topics": "channel product review_date topic n",
    "promotion": "channel product day previous_promotion promotion price_d1 reviews_d1 rating_d1",
    "operations": "channel day status rows added ms at",
    "checks": "id status",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def validate_release(value):
    if set(value) != {"origin", "published_at", *FIELDS} or value["origin"] != "APPROVED_EXPORT":
        raise ValueError("Expected an approved aggregate release")
    stamp = datetime.fromisoformat(value["published_at"])
    if stamp.tzinfo is None or stamp > datetime.now(timezone.utc):
        raise ValueError("Invalid publication date")
    for key, names in FIELDS.items():
        allowed = set(names.split())
        if not isinstance(value[key], list):
            raise ValueError("Invalid table")
        for row in value[key]:
            if set(row) != allowed or any(isinstance(v, (list, dict)) for v in row.values()):
                raise ValueError("Invalid public columns")
    checks = value["checks"]
    if (not value["product_performance"] or
        len({r["id"] for r in checks if r["id"].startswith("test.")}) != 8 or
        any(r["status"] not in ("pass", "success") for r in checks)):
        raise ValueError("Incomplete or failed release")
    return stamp


def write_atomic(path, value):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as out:
        json.dump(value, out, ensure_ascii=False, allow_nan=False)
    os.replace(out.name, path)


def update(root):
    with tempfile.TemporaryDirectory() as work:
        with zipfile.ZipFile(root / "ANUA_Monitoring_Source.zip") as package:
            package.extractall(work)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s",
                        str(Path(work) / "step6/tests"), "-v"], check=True)
    now = datetime.now(timezone.utc).isoformat()
    status = "AWAITING_AUTHORIZED_FEED"
    url = os.environ.get("ANUA_APPROVED_RELEASE_URL")
    if url:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Expected approved HTTPS aggregate endpoint")
        try:
            with build_opener(NoRedirect()).open(Request(url), timeout=30) as response:
                data = response.read(16 * 1024 * 1024 + 1)
            if len(data) > 16 * 1024 * 1024:
                raise ValueError("Size limit")
            release = json.loads(data)
            stamp = validate_release(release)
            target = root / "market-release.json"
            previous = json.loads(target.read_text()) if target.exists() else {}
            if previous.get("origin") == "APPROVED_EXPORT":
                old = datetime.fromisoformat(previous["published_at"])
                if stamp < old or (stamp == old and release != previous):
                    raise ValueError("Stale or conflicting release")
            if release != previous:
                write_atomic(target, release)
            status = "VERIFIED_AGGREGATE"
        except Exception:
            write_atomic(root / "cloud-health.json", {"checked_at": now, "status": "FEED_FAILED", "ingestion_tests": "PASS"})
            return 1
    write_atomic(root / "cloud-health.json", {"checked_at": now, "status": status, "ingestion_tests": "PASS"})
    return 0


if __name__ == "__main__":
    sys.exit(update(ROOT))
