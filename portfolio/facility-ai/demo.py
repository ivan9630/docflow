"""Run one of two workflows, without dependencies, credentials or network."""
import argparse
import json
from dataclasses import asdict
from facility import AUDITOR, SUPERVISOR, REQUESTER, DEMO_TICKETS, Lab


def demo(mode, simulate_approval=False):
    if mode == "triage":
        lab = Lab()
        proposals = [asdict(lab.propose(REQUESTER.name, ticket)) for ticket in DEMO_TICKETS]
        if simulate_approval:
            lab.approve(SUPERVISOR.name, "T-01")
        return {"mode": mode, "proposals": proposals, **lab.report(AUDITOR.name)}

    lab = Lab(session_limit=1)
    lab.propose(REQUESTER.name, DEMO_TICKETS[0])
    for operation in (lambda: lab.propose(REQUESTER.name, DEMO_TICKETS[1]),
                      lambda: lab.approve(REQUESTER.name, "T-01"),
                      lambda: lab.report(REQUESTER.name)):
        try:
            operation()
        except PermissionError:
            pass
    return {"mode": mode, **lab.report(AUDITOR.name)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["triage", "governance"])
    parser.add_argument("--simulate-approval", action="store_true",
                        help="triage only: explicitly simulate supervisor approval")
    args = parser.parse_args()
    if args.simulate_approval and args.mode != "triage":
        parser.error("--simulate-approval requires triage mode")
    print(json.dumps(demo(args.mode, args.simulate_approval), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
