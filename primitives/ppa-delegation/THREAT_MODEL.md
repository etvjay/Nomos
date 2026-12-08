# PPA Delegation — Threat Model

## Threats and controls

- **Unauthorized grant or revocation:** every grant-management method checks
  the actual `gl.message.sender_address` against the stored owner.
- **Owner spoofing at initialization:** `initialize(owner)` requires the
  transaction sender to equal the supplied owner.
- **Replay / ID substitution:** grant IDs are unique and cannot be reused,
  including after a grant is revoked or expired.
- **Overlapping-grant limit multiplication:** effective transaction and daily
  limits are independently reduced to their respective minima; grant IDs are
  sorted before returning.
- **Stale authority:** each read evaluates expiry against the on-chain message
  datetime. Equality is expired (`now >= expires_at`), and revoked records are
  excluded immediately.
- **Malformed authority:** address shape, canonical uint256 strings, timezone
  presence, and ID length are validated; failures raise rather than producing
  permissive values.
- **Unexpected spend side effects:** no spend usage, balance, payment, or Core
  fields exist in this component.

## Security assumptions

The owner key is trusted to grant and revoke principals intentionally. Any
consumer using this read interface must fail closed if the module is
unavailable, returns malformed data, or is not the registered module. This
component records authority; it is not itself a final settlement gate.

The contract has no LLM, web, or other nondeterministic dependency. No live
deployment or remote state is implied by local test or vector evidence.

## Known limits

This module alone does not enforce a shared PPA-wide daily usage window; that
accounting belongs to Core. It does not authenticate the consumer or register
itself with Core, and is not a payment execution or custody component.
