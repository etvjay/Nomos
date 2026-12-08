# PPA Delegation — Specification

Status: IMPLEMENTING
Capability version: 0.1.0
Convergence: EXACT

## Primitive meaning

PPA Delegation records owner-issued spending authority for principals. A grant
binds one principal to a per-transaction limit, a daily limit, and an expiry.
The component exposes current grant state and the strictest effective limits
across all of a principal's active grants.

## Public interface

- `initialize(owner: str) -> str`: one-time initialization. The caller must be
  the same address as `owner`; returns `initialized`.
- `delegate(delegation_id, principal, per_tx_limit, daily_limit, expires_at)
  -> typing.Any`: owner-only grant; returns `DELEGATED`.
- `revoke_delegation(delegation_id) -> typing.Any`: owner-only immediate
  revocation; returns `REVOKED`.
- `get_delegation(delegation_id) -> typing.Any`: returns the full grant record
  with status `ACTIVE`, `REVOKED`, or `EXPIRED`.
- `get_effective_limits(principal) -> typing.Any`: returns the minimum
  `per_tx_limit` and `daily_limit` across that principal's active grants, plus
  lexically sorted `grant_ids`. With no active grant, returns exactly
  `{"status":"INACTIVE","principal":"<lowercase address without 0x>"}`.

Addresses are 20-byte `0x`-prefixed hex strings on input and lowercase,
prefix-free hex strings in records and outputs. Grant IDs are non-empty strings
of at most 64 characters. Limits are canonical base-10 uint256 strings
(`0` or a non-zero digit followed by digits). `expires_at` is an ISO-8601
timestamp with an explicit timezone. A past-dated grant may be recorded, but it
is immediately `EXPIRED` and contributes no effective authority.

## State ownership and boundary

The module owns only grant records, their revocation state, and an index of
grant IDs. It does not own or update balances, payment records, spending usage,
daily windows, account rules, or Core state. Grant records never execute
payments. PPA Core must independently read current effective limits and apply
them alongside all account policy, allowlist, attestation, capacity, and replay
gates before any settlement.

## Deterministic semantics

`gl.message.datetime` is the contract clock. A grant is inactive exactly when
`now >= expires_at`; expiry does not delete or rewrite its stored grant facts.
Revocation is immediate and takes precedence in the record's status. Effective
limits are the component-wise minimum over active grants, independent of grant
insertion order. The returned list of active `grant_ids` is lexically sorted.

## Errors

Deterministic rejections raise `gl.vm.UserError` with one of these exact
messages:

- `PPA_DELEGATION: already initialized`
- `PPA_DELEGATION: invalid address`
- `PPA_DELEGATION: initializer must be owner`
- `PPA_DELEGATION: not initialized`
- `PPA_DELEGATION: caller is not owner`
- `PPA_DELEGATION: invalid delegation id`
- `PPA_DELEGATION: delegation not found`
- `PPA_DELEGATION: duplicate delegation id`
- `PPA_DELEGATION: limits must be canonical uint256 strings`
- `PPA_DELEGATION: invalid expiry`
- `PPA_DELEGATION: expiry must include a timezone`
- `PPA_DELEGATION: delegation already revoked`

## Unsupported behavior

No spend authorization call-through, usage or payment accounting, account
management, funds movement, policy administration, delegated dispute
resolution, invoice lifecycle, recovery, or cross-contract writes are exposed.
