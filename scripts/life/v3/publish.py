"""Upload only the reviewed V3 audio ZIPs. No checkout or catalogue edits."""

import argparse
import hashlib
import json
import subprocess
import time
from pack import DATA, PACKS, TAG, read, validate_archive

REPO = "ganeshapp/teum-assets"
GH = ["gh", "--repo", REPO]
NOTES = """15 hours of everyday Korean in 30 individually downloadable lessons for Teum 1.7 and later.

Start with an introduction over coffee. Ask for directions, find a home, meet colleagues, make plans, handle a repair and see a friend off. Earlier language comes back in new conversations, with space to answer before you hear the speaker.

Open **Life in Korea → V3 · Everyday** in Teum. Each download contains a 30-minute recording with chapters, reference notes and individual clips. Conversation rehearsal and short review use the same audio. You can remove a recording and keep your place.

Made by [gapp](https://www.gapp.in)."""


def release(current=None, *, wait_for_assets=False, wait_for_public=False, wait_for_draft=False):
    base = "repos/" + REPO + "/releases"
    for delay in (0, 2, 4, 8, 16):
        time.sleep(delay)
        target = base + ("/" + str(current["id"]) if current else "?per_page=100")
        data = json.loads(
            subprocess.check_output(["gh", "api", target, "-H", "Cache-Control: no-cache"])
        )
        entry = data if current else next((r for r in data if r["tag_name"] == TAG), None)
        if not entry:
            if wait_for_draft:
                continue
            return None
        assert entry["tag_name"] == TAG
        if wait_for_public and entry["draft"]:
            continue
        if len(entry["assets"]) < wait_for_assets:
            continue
        return entry
    raise RuntimeError("GitHub has not returned the expected release state")


def check(local, item, draft):
    assert item["state"] == "uploaded" and item["size"] == local["downloadBytes"]
    assert item["digest"] == "sha256:" + local["sha256"], item["name"]
    if not draft:
        assert item["browser_download_url"] == local["url"]


def anonymous(p):
    data = subprocess.check_output(
        [
            "/usr/bin/curl",
            "--disable",
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--connect-timeout",
            "20",
            "--max-time",
            "180",
            "--retry",
            "3",
            "--user-agent",
            "Teum-archive-check",
            p["url"],
        ]
    )
    assert len(data) == p["downloadBytes"] and hashlib.sha256(data).hexdigest() == p["sha256"]
    print("Anonymous download verified", p["id"], len(data), flush=True)


def main(action, through=30):
    assert 1 <= through <= 30
    if through < 30:
        assert action == "upload"
        from release_checks import audio_check

        packs = []
        for n in range(1, through + 1):
            audio_check(n)
            packs.append(read(PACKS / f"v3-{n:02}.json")["pack"])
    else:
        packs = read(DATA / "life_course_v3.json")["packs"][:30]
    assert [p["id"] for p in packs] == [f"v3-{n:02}" for n in range(1, through + 1)]
    expected = {p["id"] + "-r1.zip": p for p in packs}
    if action in ("upload", "publish"):
        for name, p in expected.items():
            validate_archive(p, PACKS / name)
    r = release()
    if r is None and action == "upload":
        subprocess.run(
            GH
            + [
                "release",
                "create",
                TAG,
                "--title",
                "Life in Korea V3 · Everyday",
                "--draft",
                "--notes",
                NOTES,
            ],
            check=True,
        )
        r = release(wait_for_draft=True)
    assert r, "Missing V3 release"
    existing = {a["name"]: a for a in r["assets"]}
    assert existing.keys() <= expected.keys()
    for name, p in expected.items():
        if name in existing:
            check(p, existing[name], r["draft"])
        else:
            assert action == "upload" and r["draft"], name
            print("Uploading", name, flush=True)
            subprocess.run(GH + ["release", "upload", TAG, str(PACKS / name)], check=True)
    r = release(r, wait_for_assets=len(expected))
    assert len(r["assets"]) == len(expected)
    for item in r["assets"]:
        check(expected[item["name"]], item, r["draft"])
    print(len(expected), "GitHub archive digests verified", flush=True)
    if action == "publish" and r["draft"]:
        subprocess.run(GH + ["release", "edit", TAG, "--draft=false"], check=True)
        r = release(r, wait_for_public=True)
    if action in ("publish", "verify"):
        assert not r["draft"]
        for item in r["assets"]:
            check(expected[item["name"]], item, False)
        for p in (packs[0], packs[1], packs[17], packs[29]):
            anonymous(p)
        print(r["html_url"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("upload", "publish", "verify"))
    parser.add_argument("--through", type=int, default=30, help="Stage a partial draft only")
    args = parser.parse_args()
    main(args.action, args.through)
