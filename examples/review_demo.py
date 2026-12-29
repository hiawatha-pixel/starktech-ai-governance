"""Run with python -m examples.review_demo."""
from dataclasses import asdict
from datetime import datetime, timezone
import json
from stark_governance import Proposal, Review, evaluate, fingerprint

def main() -> None:
    now = datetime.now(timezone.utc)
    proposal = Proposal("demo-001", "agent-a", "high",
                        {"operation": "update_fictional_config", "dry_run": True})
    digest = fingerprint(proposal)
    review = Review("agent-b", "reviewer", digest, True, now)
    human = Review("operator-c", "human", digest, True, now)
    for records in ([review], [review, human]):
        print(json.dumps(asdict(evaluate(proposal, records, now=now)), indent=2))

if __name__ == "__main__":
    main()
