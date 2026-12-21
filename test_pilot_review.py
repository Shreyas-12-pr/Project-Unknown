"""Supervised exercise, evidence limits, revisions and separation of exports."""
from io import BytesIO
import json
import unittest
from zipfile import ZipFile

import test_workspace_ui as ui
from test_commercial import F4
from workspace_ui import validation

PLAN = {"accuracy": 100, "time": 100}


class Exercise(unittest.TestCase):
    def setUp(self):
        self.fixture = ui.CustomerWorkspace()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.call, self.error = self.fixture.call, self.fixture.error
        self.rows = json.loads((ui.ROOT / "challenge.json").read_text(encoding="utf8"))

    def session(self, local=False, fresh=False, **options):
        if fresh:
            # Separate artificial values solely to exercise operator-declared independence in a unit test.
            for case in self.rows:
                case[-1] = "test-" + case[-1]
            self.fixture.files["challenge"] = ui.encode(json.dumps(self.rows).encode())
        body = dict(self.fixture.ready(local), protocol=PLAN, **options)
        if local:
            for row in self.rows:
                row[0] = "blind-" + row[0]
                row[-1] = "separate-" + row[-1]
            body.update(review_set=ui.encode(json.dumps(self.rows).encode()), operator="operator-5")
        run = self.call("run", body)["receipt"]["run"]
        view = self.call("exercises", body)
        sheets = [[[view["choices"].index(self.rows[j][1]), 1000 - 100 * arm]
                   for j in validation.order(run, arm, len(self.rows))] for arm in range(2)]
        return dict(body, run=run, answers=sheets, attested=True, alerts=True, revision=0,
                    reviewer="reviewer-7", independent=True), view

    def test_relabeling_sample_ids_is_still_a_rehearsal(self):
        for i, case in enumerate(self.rows):
            case[0] = str(250 + i)
        self.assertTrue(validation.bundled(self.rows[::-1]))

    def test_blind_view_and_disclosure(self):
        body, view = self.session()
        self.assertEqual(set(view), {"rounds", "choices"})
        for sheet, count in zip(view["rounds"], [8, 4]):
            self.assertEqual(set(sheet), {"fields", "cases"})
            self.assertEqual(len(sheet["fields"]), count)
            self.assertEqual(len(sheet["cases"]), 4)
            self.assertTrue(all(len(row) == count for row in sheet["cases"]))
        self.assertEqual(view["rounds"][1]["fields"], ui.MANUAL)
        self.assertIn('"edge"', str(view))
        self.assertNotIn('10', [x for row in view["rounds"][0]["cases"] for x in row])
        self.call("review", dict(body, decision="Retain baseline", reason="pending supervisor"))
        self.error("revision", "score", body)
        body["revision"] = 1
        saved = self.call("score", body)
        self.assertIsNone(saved["decision"])
        self.assertEqual(saved["validation"]["candidate"], dict(correct=4, unknown=0, median_ms=900))
        self.assertEqual(saved["validation"]["status"], "Hold")
        self.error("already_scored", "score", body)
        self.error("revision", "export", body)
        body["validation_revision"] = 1
        self.error("permission", "export", dict(body, include_scores=True))
        for include in (False, True):
            payload = self.call("export", dict(body, include_scores=include, scores_approved=include))
            with ZipFile(BytesIO(payload)) as report:
                doc = json.loads(report.read("report.json"))
                self.assertEqual("validation" in doc, include)
                self.assertEqual(b"Supervised review" in report.read("report.html"), include)
                self.assertNotIn("answers", json.dumps(doc))
        self.call("remove", dict(body, confirm=body["scope"][:8]))
        with self.fixture.desk.spaces["demo"]._connection() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM ui_validation").fetchone()[0], 0)

    def test_thresholds_and_inputs(self):
        body = self.fixture.ready()
        for plan in ([], {}, dict(PLAN, time=True), dict(PLAN, accuracy=101), dict(PLAN, time=0)):
            self.error("thresholds", "run", dict(body, protocol=plan))
        self.error("no_protocol", "run", dict(body, protocol=PLAN, manual=None))
        self.call("run", body)
        self.error("no_protocol", "exercises", body)
        local, _ = self.session(local=True)
        for action in ("exercises", "score"):
            self.error("changed", action, dict(local, challenge=ui.encode(b"[]")))
        for change in [dict(attested=False), dict(run="wrong")]:
            self.error("exercise_attest", "score", dict(local, **change))
        for change in [dict(answers=[[], []]), dict(alerts=1)]:
            self.error("answers", "score", dict(local, **change))
        for invalid in [[True, 100], [-2, 50], [0, 0], [1, 86400001]]:
            local["answers"][1][0] = invalid
            self.error("answers", "score", local)
        self.assertEqual(self.call("open", local)["declaration"]["evidence"], "Retrospective")
        self.call("withdraw", dict(local, confirm=local["scope"][:8]))
        self.error("access_ended", "score", local)

    def test_deterioration_and_unresolved_checks(self):
        body, _ = self.session(local=True, fresh=True, limit="50")
        body["answers"][1] = [[-1, 1500]] * 4
        result = self.call("score", dict(body, alerts=False))["validation"]
        self.assertEqual(result["status"], "Hold")
        self.assertEqual(result["candidate"]["unknown"], 4)
        self.assertEqual(len(result["reasons"]), 4)

    def test_independent_window_and_reviewer(self):
        original = dict(self.fixture.ready(True), protocol=PLAN, operator="operator")
        self.error("review_file", "run", original)
        self.error("duplicate_id", "run", dict(original, review_set=original["challenge"]))
        body, view = self.session(local=True, fresh=True)
        self.assertIn("separate-", str(view))
        self.error("used_cases", "run", dict(original, review_set=body["review_set"]))
        changed = dict(body, review_set=ui.encode(json.dumps(self.rows[::-1]).encode()))
        self.error("changed", "exercises", changed)
        self.error("changed", "score", changed)
        self.error("same_reviewer", "score", dict(body, reviewer=" OPERATOR-5 "))
        result = self.call("score", dict(body, independent=False))
        self.assertEqual(result["validation"]["status"], "Hold")
        self.assertFalse(result["can_investigate"])

    def test_investigation_requires_validated_manual_and_latest_confirmed_terms(self):
        body, _ = self.session(local=True, fresh=True)
        decision = dict(mode="local", scope=body["scope"], revision=0, reason="Review",
                        decision="Investigate further")
        self.error("investigation", "review", decision)
        self.call("score", body)
        decision.update(validation_revision=1)
        self.error("investigation", "review", decision)
        bill = dict(F4, mode="local", scope=body["scope"], revision=0, policy="manual",
                    validation_revision=1)
        for revision, changes in enumerate([{}, {"source":"Invoice evidence","policy":"repair"},
                                             {"source":"Invoice evidence","candidate":"120"},
                                             {"source":"Customer-confirmed"}]):
            response = self.call("billing", dict(bill, billing_revision=revision, **changes))
            decision.update(billing_revision=revision+1)
            self.assertEqual(response["can_investigate"], revision==3)
            if revision != 3:
                self.error("investigation", "review", decision)
        self.assertEqual(self.call("review", decision)["decision"], "Investigate further")
        payload = self.call("export", dict(decision, revision=1, include_scores=True, scores_approved=True))
        with ZipFile(BytesIO(payload)) as package:
            for filename in package.namelist():
                self.assertNotIn(b"reviewer-7", package.read(filename))
                self.assertNotIn(b"operator-5", package.read(filename))
        after = self.call("billing", dict(bill, revision=1, billing_revision=4))
        self.assertIsNone(after["decision"])
        self.assertFalse(after["can_investigate"])

    def test_best_outcome_only_permits_review(self):
        body, _ = self.session(local=True, fresh=True)
        self.assertEqual(self.call("score", body)["validation"]["status"], "Review only")
