"""Offline tests for both consumers of the Chicago economic screen."""
import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

if __package__:
    from .screen_rows import REQUIRED, load_screen
    from .window_checks import replay
else:
    from screen_rows import REQUIRED, load_screen
    from window_checks import replay


def example():
    for cycle in range(20):
        for side in ("Y", "N"):
            for strike in range(72, 83):
                # Fictional prices and identifiers. Keep the archived dimensions.
                eligible = (cycle < 19 and ((side == "N" and 74 <= strike <= 78)
                            or (side == "Y" and strike in (79, 80))
                            or (side == "N" and strike == 73 and cycle < 10)))
                yield dict(session_id="example", cycle_id=str(cycle), conid=f"{side}{strike}",
                           response_received_utc="2026-10-08T01:20:00+00:00",
                           event_date="2026-10-07", local_time_block="18-24",
                           threshold_f=str(strike), side=side, quote_quality_ok="True",
                           supported=str(eligible), running_max_f="79", delta_f=str(strike - 79),
                           mu_f="0.0", scale_f="1", q_hat="0.5", q_L="0.4", q_U="0.6",
                           ask="0.30", verified_fee_and_reserve_cost="0.02",
                           economic_margin="0.08" if eligible else "")


class ScreenTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "screen.csv"
        self.rows = list(example())
        self.first = next(r for r in self.rows if r["supported"] == "True")

    def write(self, omit=()):
        with self.path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, sorted(REQUIRED.difference(omit)), extrasaction="ignore")
            writer.writeheader()
            writer.writerows(self.rows)

    def test_complete(self):
        self.write()
        total, valid = load_screen(self.path)
        self.assertEqual((total, len(valid)), (440, 143))
        output = io.StringIO()
        with redirect_stdout(output):
            replay(self.path)
        self.assertIn("condition 143 38", output.getvalue())

    def test_no_positive_margins(self):
        for row in self.rows:
            if row["supported"] == "True":
                row.update(ask="0.50", economic_margin="-0.12")
        self.write()
        output = io.StringIO()
        with redirect_stdout(output):
            replay(self.path)
        self.assertIn("condition 0 0", output.getvalue())

    def test_no_support(self):
        for row in self.rows:
            row.update(supported="False", economic_margin="")
        self.write(["economic_margin"])
        with self.assertRaisesRegex(ValueError, "No supported quotes"):
            load_screen(self.path)

    def test_missing_column(self):
        self.write(["economic_margin"])
        with self.assertRaisesRegex(ValueError, "Missing screen columns: economic_margin"):
            load_screen(self.path)

    def test_bad_state(self):
        for k, v in (("event_date", "2026-10-08"), ("session_id", "other"),
                     ("response_received_utc", "2026-10-08T03:20:00Z"),
                     ("supported", "False"), ("economic_margin", ""),
                     ("economic_margin", "0"), ("scale_f", "nan"), ("ask", "inf"),
                     ("threshold_f", "71"), ("q_U", "0.2"), ("side", "yes")):
            with self.subTest(k=k):
                original = self.first[k]
                self.first[k] = v
                self.write()
                with self.assertRaises(ValueError):
                    load_screen(self.path)
                self.first[k] = original

    def test_missing_and_duplicate(self):
        self.rows.pop()
        self.write()
        with self.assertRaises(ValueError):
            load_screen(self.path)
        self.rows.append(self.rows[0])
        self.write()
        with self.assertRaisesRegex(ValueError, "duplicate quote"):
            load_screen(self.path)


if __name__ == "__main__":
    unittest.main()
