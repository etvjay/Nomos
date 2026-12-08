# PPA Delegation — GenLayer Implementation

`PPADelegation` is the deterministic grant/revocation/expiry component in the
PPA composition. It is pinned to the GenVM v0.4 runner:

```python
# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
```

## Public interface

- `initialize(owner: str) -> str`: one-time initialization, callable only when
  the actual sender matches `owner`; returns `initialized`.
- `delegate(delegation_id: str, principal: str, per_tx_limit: str,
  daily_limit: str, expires_at: str) -> typing.Any`: owner-only; returns
  `DELEGATED`.
- `revoke_delegation(delegation_id: str) -> typing.Any`: owner-only and
  immediate; returns `REVOKED`.
- `get_delegation(delegation_id: str) -> typing.Any`: returns
  `{delegation_id, principal, per_tx_limit, daily_limit, expires_at, status}`.
  The status is `ACTIVE`, `REVOKED`, or `EXPIRED`.
- `get_effective_limits(principal: str) -> typing.Any`: if active grants exist,
  returns `ACTIVE`, the lowercase prefix-free principal, the minimum
  `per_tx_limit` and `daily_limit` string values, and lexically sorted
  `grant_ids`. Otherwise returns exactly
  `{"status":"INACTIVE","principal":"<lowercase address without 0x>"}`.

Inputs use 20-byte `0x`-prefixed hex addresses, IDs of 1–64 characters,
canonical decimal uint256 strings, and timezone-qualified ISO-8601 expiry
timestamps. Zero is a valid limit. An already-expired grant may be recorded,
but is inactive immediately.

## State ownership

Only the owner identity, grant facts, revocation flag, and grant-ID index are
stored. No spend usage, daily windows, balances, payments, Core state, or
settlement calls exist in this implementation. `now >= expires_at` is inactive;
the contract reads time from `gl.message.datetime`.

PPA Core is responsible for authenticating the delegate action, applying these
limits together with account policy and all other payment gates, and tracking
any shared daily use. It must fail closed on unavailable or malformed reads.
Grant limits never cause this contract to execute a payment.

## Errors and security assumptions

Invalid calls raise `gl.vm.UserError` with a documented `PPA_DELEGATION:`
prefix (see `SPEC.md` and `CAPABILITY.json`). The owner controls grants;
initialization must be sent by that declared owner. Core must pin/register the
correct module address and independently check every spend. No fallback or
permissive result is returned when a grant cannot be read.

This component has no external or nondeterministic dependencies and declares
`JUDGMENT_BOUNDARY = NONE`.

## Reproduction

The repository root must be used for vectors. Direct tests use the isolated
v0.4 environment and, because the repository-wide gltest config contains a
legacy chain alias, run from the approved localnet-only scratch config:

```bash
genvm-lint check primitives/ppa-delegation/implementations/genlayer/ppa_delegation.py
python -m pytest primitives/ppa-delegation/implementations/genlayer/tests/test_ppa_delegation.py -q
GENVM_VERSION=v0.6.0-rc14 python tools/nomos_run_vectors.py \
  primitives/ppa-delegation/implementations/genlayer/ppa_delegation.py \
  --vectors primitives/ppa-delegation/vectors/v0.1.json
```

The tests cover sender authority, exact expiry boundary, immediate
revocation, invalid/duplicate grant rejection, strict minima, and
insertion-order independence. The vector runner has a single fixed sender;
the non-owner case is therefore exercised by the direct test rather than
represented by a vector that cannot change `msg.sender`.

## Unsupported

Usage accounting, shared rolling windows, payment execution, balances,
settlement/refund, invoices, disputes, account policy, and remote module
registration are unsupported here and remain outside this component.
