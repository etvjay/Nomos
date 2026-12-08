# PPA Core — GenLayer v0.4 Implementation

`PPACore` is the final deterministic consequence and sole balance/settlement
authority in the PPA composition. The implementation pins GenVM runner v0.4.0
(`py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`) and uses
explicit `genlayer` contract, storage, types, message, and error APIs.

## Public methods

| Method | Inputs | Output |
| --- | --- | --- |
| `initialize` | `owner: address` | status string |
| `register_adapter` / `revoke_adapter` / `get_adapter` | `adapter_address: address` | adapter registry result / record |
| `register_adapter_window` | `adapter_address: address`, `expires_at: ISO timestamp` | renewal result |
| `create_account` | `account_id: string`, `rules_json: JSON string` | status string |
| `update_rules` | `account_id: string`, `rules_json: JSON string` | status string |
| `get_account` | `account_id: string` | account record |
| `deposit` / `withdraw` | `account_id: string`, `amount: uint string` | status string |
| `send` | `account_id`, `payment_id`, `to`, `amount`, optional `evidence_hash`, optional `memo` | settlement result |
| `get_payment` | `payment_id: string` | payment record |
| `register_attestation` | `attestation_id: string`, `attestation_json: fixed-schema JSON string` | status string |
| `revoke_attestation` / `get_attestation` | `attestation_id: string` | status string / attestation record |
| `execute_proposal` | `proposal_json: JSON string` | consequence record (`EXECUTED`, `DENIED`, or `REJECTED`) |
| `get_consequence` | `proposal_id: string` | persisted consequence record |

The exact public method signatures are also listed in
`primitives/ppa-core/CAPABILITY.json`.

## State, dependencies, and boundaries

Core owns the sub-account ledger (balance, commitments, daily windows), payment
records, technical compliance attestations, Adapter registry, and consequence
audit records (identifiers and hashes only). It does not own receipts,
adjudication, or external token custody. The Receipt / Proposal Adapter is the
composition dependency.

At the Core boundary, `gl.message.sender_address` is the calling contract. The
caller is authenticated against Core's Adapter registry; a JSON caller/source
field is never provenance. Core independently revalidates account status,
policy, recipient, amount, attestation, expiry, replay, and available capital.
Only Core can update balances or settle/refund. Its execution remains
asynchronous: Adapter emits with `on="decided"` and Core's stored consequence
record is authoritative.

Business refusals return auditable consequence records; they do not raise,
because reverting the async execution would leave no observable refusal.
Unexpected/invalid-call errors use `gl.vm.UserError` with the existing message
as its `.data` payload.

## Expected errors and security assumptions

`REJECTED_CALLER_NOT_REGISTERED_ADAPTER`, `REJECTED_ADAPTER_REVOKED`,
`REJECTED_PROPOSAL_REPLAY`, `REJECTED_POLICY`, `REJECTED_AMOUNT`,
`REJECTED_RECIPIENT`, `REJECTED_CAPITAL`, `REJECTED_ATTESTATION`, and
`REJECTED_EXPIRED` are consequence reasons. An Adapter is trusted for identity
only, never correctness; it cannot widen amount, recipient, or policy.

## Tests and vectors

The task toolchain is `genlayer-test==0.30.2`, `genlayer-py==0.19.2`, and
`genvm-linter==0.11.1rc2` in `/tmp/ppa-genlayer-v04`. From the repository root:

```sh
/tmp/ppa-genlayer-v04/bin/genvm-lint check primitives/ppa-core/implementations/genlayer/ppa_core.py
/tmp/ppa-genlayer-v04/bin/python tools/nomos_run_vectors.py primitives/ppa-core/implementations/genlayer/ppa_core.py --vectors primitives/ppa-core/vectors/v0.1.json --base "$PWD"
```

Direct tests and the cross-contract test use the task's localnet-only scratch
config, so run them from its directory without changing or restarting GLSim:

```sh
ROOT=/home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08
SCRATCH="$ROOT/.superpowers/sdd/2026-12-08-ppa-extensions-implementation-r1/scratch"
cd "$SCRATCH"
PYTHONPATH="$ROOT" /tmp/ppa-genlayer-v04/bin/python -m pytest "$ROOT/primitives/ppa-core/implementations/genlayer/tests/test_runtime_migration.py" -q
PYTHONPATH="$ROOT" /tmp/ppa-genlayer-v04/bin/python -m pytest "$ROOT/tests/split/test_ppa_split_cross_contract.py" -q
```

The cross-contract test requires the existing local GLSim at `127.0.0.1:4000`.
The v0.2 historical evidence does not prove v0.4 behavior. Any future Bradbury
Phase 3 use requires fresh Core and Adapter deployments and fresh Adapter
registration in Core; configure/register all other component addresses anew.
No live deployment or remote state change is authorized by this implementation.

## Unsupported

Adjudication, external token settlement, invoice/dispute/delegation extensions,
bridges, and frontend integration remain unsupported.
