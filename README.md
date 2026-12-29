# Stark Tech AI Governance

A small, model-agnostic Python reference toolkit for reviewing proposed AI-agent actions before an application executes them. The principle is simple: **an agent cannot approve its own work**.

## What it does

- Binds reviews to the exact canonical JSON action using SHA-256.
- Requires an independent reviewer for every action.
- Requires a separate human approval for high-risk actions.
- Rejects duplicate identities, stale reviews, invalid roles, mismatched action hashes, and explicit rejections.
- Defaults to denying actions that are not supported by sufficient evidence.
- Produces structured, inspectable decisions without calling an AI provider or executing any action.

## Quick start

Python 3.10 or newer; no third-party runtime dependencies.

```sh
python -m unittest discover -s tests -v
python -m examples.review_demo
```

The example shows a fictional change request reviewed by a second actor and a human. It does not connect to any service.

## Integration

Create a proposal, compute its fingerprint, and receive authenticated review records through your application's trusted identity layer. Then call `evaluate`. If a decision is allowed, the application must independently verify authorization, expiry, replay prevention, and the exact action at execution time.

See [integration and threat model](docs/design.md) for boundaries. This is an educational reference implementation, not a full authorization service, compliance certification, or production-ready security boundary.

## Contributing

Bug reports, security improvements, tests, and documentation are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
