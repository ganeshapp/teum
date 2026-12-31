"""Validate the actual content graph, including returns and both sides of the dialogue."""

import unittest
import tempfile
from pathlib import Path
from pack import ready
from catalog import pilot, info
from script import compose, study, LAGS
from voices import story
from practice import practice


class Learning(unittest.TestCase):
    def test_after_audio_cleanup(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            self.assertFalse(ready(3, folder))
            (folder / "v3-03.json").write_text("{}")
            self.assertFalse(ready(3, folder))

    def test_coverage(self):
        previous = {}
        pilot_outline, first, _ = pilot()
        previous[1] = {r["ko"] for r in first["references"]}
        self.assertEqual(len(practice(first)["exercises"]), 4)
        titles = {pilot_outline["title"]}
        transfers = set()
        for n in range(2, 31):
            meta, acts = story(n)
            self.assertNotIn(meta[0], titles)
            titles.add(meta[0])
            rows = [r for a in acts for r in a["rows"]]
            now = {r["ko"] for r in rows}
            self.assertEqual(len(now), 18)
            self.assertNotRegex(" ".join(now), "커피|카페")
            b, chains, returns = study(n)
            self.assertIn(b["reviewLesson"], previous)
            self.assertIn(b["word"], b["ko"])
            self.assertNotIn(b["ko"], now)
            self.assertNotIn(b["ko"], previous[b["reviewLesson"]])
            self.assertNotIn(b["ko"], transfers)
            transfers.add(b["ko"])
            for r in rows:
                self.assertIn(r["word"], r["ko"])
                if r["id"] in chains:
                    shorter, longer = [s for s, g in chains[r["id"]]]
                    self.assertTrue(r["ko"].endswith(" " + longer))
                    self.assertTrue(longer.endswith(" " + shorter))
            self.assertEqual(len({(int(s[1:]) - 1) // 6 for s in chains}), 2)
            self.assertEqual(len(returns), len({r["ko"] for r in returns}))
            for r in returns:
                self.assertIn(r["ko"], previous[r["reviewLesson"]])
            for lag, slot in LAGS:
                if n > lag:
                    sid = f"back-{n-lag:02}-{slot+1}"
                    self.assertIn(sid, [r["id"] for r in returns])
            previous[n] = now
        self.assertEqual(len(titles), 30)
        self.assertEqual(len(transfers), 29)

    def test_conversation_and_retrieval(self):
        for n in range(2, 31):
            bridge, _, returns = study(n)
            for version in (0, 12):
                events = compose(n, version)
                # Use a sample clock for checking IDs. Actual timing is
                # independently verified against the decoded release files.
                for i, e in enumerate(events):
                    e.update(start=44100 * i, end=44100 * i + 22050, pause=22050)
                events[-1]["pause"] = 44100 * 1800 - events[-1]["end"]
                _, c, a = info(n, events)
                self.assertEqual(len(c["references"]), len(a))
                self.assertEqual(len(practice(c)["exercises"]), 4)
                self.assertEqual(
                    sum(e["section"][0] == "listen" and e["tag"] == "?" for e in events), 9
                )
                for r in [bridge] + returns:
                    index = next(i for i, e in enumerate(events) if e["refId"] == r["id"])
                    cue = events[index]
                    self.assertEqual((cue["tag"], cue["lang"]), ("?", "en"))
                    self.assertGreaterEqual(cue["gap"], 4.5)
                    self.assertEqual(events[index + 1]["text"], r["ko"])
                    self.assertIn(r["reviewLesson"], c["reviewLessons"])
                for sid in (f"s{i:02}" for i in range(1, 19)):
                    self.assertTrue(
                        any(e["refId"] == sid and e["tag"] == "?" and e["lang"] == "en" for e in events)
                    )
                    speeds = {e["speed"] for e in events if e["refId"] == sid and e["lang"] == "ko"}
                    self.assertGreater(max(speeds) - min(speeds), 0.17)
                self.assertEqual(len({e["id"] for e in c["chapters"]}), len(c["chapters"]))
                self.assertTrue(
                    all(cue["korean"] == "" for cue in c["timeline"] if cue["role"] == "prompt")
                )


if __name__ == "__main__":
    unittest.main()
