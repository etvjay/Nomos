# PPA Delegation — Decision Boundary

`JUDGMENT_BOUNDARY = NONE`.

## Deterministic preconditions

- Owner initialization is one-time and binds the sender to the declared owner.
- Grant and revoke calls require that owner.
- Addresses, IDs, limit strings, and expiry timestamps are validated before
  state changes.
- A grant ID cannot be reused.

## Intelligent question

None. Grant authority, revocation, expiry, and limit aggregation are
deterministic. Validators do not interpret grant intent.

## Admissible evidence

Only stored grant records, the transaction sender, method inputs, and
`gl.message.datetime` are used. Caller-provided time or off-chain judgment is
not evidence for current authority.

## Equivalence / consensus condition

EXACT: equal canonical inputs and state produce the same return value and
observable record. Active means `now < expires_at` and not revoked. Component
limits equal the independent minima across all active grants for a principal;
active `grant_ids` are lexically sorted.

## Structured decision and undetermined path

`get_delegation` returns status `ACTIVE`, `REVOKED`, or `EXPIRED`.
`get_effective_limits` returns `ACTIVE` with normalized principal, string
limits, and sorted IDs; otherwise it returns `INACTIVE` with only the
normalized principal. There is no judgment or undetermined result. Invalid or
unavailable data raises/rejects; it never grants authority.

## Deterministic postconditions

Grant changes are owner-only. Revocation changes future effective reads
immediately. Expiry removes authority at equality. The component makes no
payment, balance, usage, account, or Core state transition.

## Invariants judgment cannot override

No judgment can override owner authorization, uniqueness, expiry, revocation,
limit minima, or Core's independent authority to accept or deny a spend.
