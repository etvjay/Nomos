# PPA Delegation — Invariants

- Only the address bound as `owner` during one-time initialization may grant or
  revoke delegations.
- Initialization must be sent by the same address supplied as `owner`.
- A delegation ID is unique for the lifetime of the contract and cannot be
  reused after revocation or expiry.
- A grant binds exactly one normalized principal, one per-transaction limit,
  one daily limit, and one expiry.
- `now >= expires_at` is inactive; expiry is evaluated against
  `gl.message.datetime` and never depends on caller-supplied time.
- A revoked grant is inactive immediately and remains `REVOKED` in its record.
- Effective limits are the minimum component-wise values across every active
  grant for the principal; extra grants cannot increase either effective limit.
- Returned active grant IDs are lexically sorted; insertion order cannot alter
  observable effective limits.
- No method tracks spend usage, alters Core state, settles payments, or moves
  funds. Core retains all spending and capacity accounting.
- Invalid address, ID, limit, or expiry input cannot create an active grant.
