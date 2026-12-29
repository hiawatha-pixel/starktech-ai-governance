# Design and threat model

## Separation of duties

1. A proposing agent submits an action envelope.
2. A trusted orchestration layer assigns risk and validates identity.
3. An independent reviewer evaluates the exact action fingerprint.
4. A distinct trusted human reviews high-risk actions.
5. The policy function returns a decision; an external executor is responsible for enforcing it.

| Risk | Required approval |
| --- | --- |
| Low or medium | At least one independent reviewer |
| High | Independent reviewer and separate human |

Every explicit rejection or malformed review denies the action. A material action change invalidates previous approvals. Review timestamps are checked against a configurable window.

## Security boundary

The toolkit is intentionally a pure policy evaluator. Actor strings and role labels are **not authentication**. Review records must come from a trusted identity service; never accept role claims from model output or arbitrary JSON. Risk must be assigned by the application, not by the proposing agent. Normalize identity aliases before evaluation. Use a shared canonical JSON contract for all producers; constrain payloads to string-keyed JSON objects.

At execution, atomically recheck the bound payload, authorization, review validity and one-time action ID. Store decisions and signed or otherwise authenticated evidence in a protected, append-only audit system. Protect logs against secret leakage and define retention. This repository does not provide signing, identity management, persistent audit storage, concurrency control, review collection completeness, replay protection, policy administration, or production deployment.

Do not interpret a positive decision as legal, regulatory, financial or security certification. An integration must fail closed on malformed data and unexpected exceptions.

## Scope

The implementation is intentionally provider-neutral and uses fictional examples. It contains no production credentials, customer information, deployment endpoints, private agent prompts, datasets, or proprietary project implementation.
