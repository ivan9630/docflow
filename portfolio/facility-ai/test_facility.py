import unittest

from demo import demo
from facility import AUDITOR, SUPERVISOR, REQUESTER, DEMO_TICKETS, Lab, Ticket


class FacilityLabTest(unittest.TestCase):
    def setUp(self):
        self.lab = Lab()

    def test_triage_explicable(self):
        p = self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        self.assertEqual(p.queue, "maintenance-plomberie")
        self.assertEqual(p.priority, "haute")
        self.assertIn("fuite", p.reason)

    def test_inconnu_est_transmis_au_triage_manuel(self):
        p = self.lab.propose(REQUESTER.name, DEMO_TICKETS[2])
        self.assertEqual((p.queue, p.priority), ("triage-manuel", "a-qualifier"))

    def test_aucun_effet_sans_validation(self):
        self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        self.assertEqual(self.lab.report(AUDITOR.name)["dispatches"], [])

    def test_validation_idempotente(self):
        self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        first = self.lab.approve(SUPERVISOR.name, "T-01")
        second = self.lab.approve(SUPERVISOR.name, "T-01")
        self.assertEqual(first, second)
        self.assertEqual(len(self.lab.report(AUDITOR.name)["dispatches"]), 1)

    def test_roles_et_journal_des_refus(self):
        with self.assertRaises(PermissionError):
            self.lab.approve(REQUESTER.name, "T-01")
        with self.assertRaises(PermissionError):
            self.lab.propose(AUDITOR.name, DEMO_TICKETS[0])
        with self.assertRaises(PermissionError):
            self.lab.report("intrus")
        events = [row["event"] for row in self.lab.report(AUDITOR.name)["audit"]]
        self.assertEqual(events, ["denied:approve", "denied:propose", "denied:report"])

    def test_quota_et_usage(self):
        lab = Lab(session_limit=1)
        lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        with self.assertRaises(PermissionError):
            lab.propose(REQUESTER.name, DEMO_TICKETS[1])
        report = lab.report(AUDITOR.name)
        self.assertEqual(report["usage"], {REQUESTER.name: 1})
        self.assertEqual(report["audit"][-1]["event"], "quota:exhausted")

    def test_description_non_presentee_dans_audit(self):
        self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        self.assertNotIn(DEMO_TICKETS[0].description, str(self.lab.report(AUDITOR.name)))

    def test_doublon_refuse(self):
        self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        with self.assertRaises(ValueError):
            self.lab.propose(REQUESTER.name, DEMO_TICKETS[0])
        self.assertEqual(self.lab.report(AUDITOR.name)["usage"], {REQUESTER.name: 1})

    def test_ticket_incomplet_refuse(self):
        with self.assertRaises(ValueError):
            self.lab.propose(REQUESTER.name, Ticket("T-11", "site-demo-a", "  "))

    def test_validation_ne_peut_pas_inventer_un_ticket(self):
        with self.assertRaises(KeyError):
            self.lab.approve(SUPERVISOR.name, "T-00")

    def test_scenarios_cli(self):
        self.assertEqual(len(demo("triage")["proposals"]), 3)
        self.assertFalse(demo("triage")["dispatches"])
        self.assertEqual(len(demo("triage", True)["dispatches"]), 1)
        self.assertFalse(demo("governance")["dispatches"])


if __name__ == "__main__":
    unittest.main()
