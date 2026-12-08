# PPA Receipt / Proposal Adapter — GenLayer v0.4 Implementation

`PPAReceiptAdapter` is the deterministic adjudication/proposal boundary. It
keeps capability version `0.1.0` and pins GenVM runner v0.4.0
(`py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`).

## Public methods

| Method | Inputs | Output |
| --- | --- | --- |
| `initialize` | `owner: address`, `core_address: address` | initialization result |
| `register_adjudicator` | `adjudicator_json` with source, fingerprint, policy version, creation and expiry | registration result |
| `revoke_adjudicator` / `get_adjudicator` | `source_contract: address` | revocation result / adjudicator record |
| `submit_decision_receipt` | `receipt_json` with decision, source, authority fingerprint, question/evidence hashes, status, equivalence mode, policy version, and creation/expiry | admission result; stores actionability and origin |
| `get_receipt` | `decision_id: string` | receipt record |
| `admit_proposal` | `proposal_json` with proposal/decision/account/payment IDs, recipient, amount, and policy version | admission result |
| `get_proposal` | `proposal_id: string` | proposal record |
| `dispatch_proposal` | `proposal_id: string` | dispatch result |

The exact public signatures and canonical fields are in
`primitives/ppa-receipt-adapter/CAPABILITY.json`; its capability version is
unchanged at `0.1.0`.

## State, dependencies, and boundaries

The Adapter owns only the adjudicator registry, origin-bound receipts, and
admitted proposals. It has no balance authority, account policy, ledger, or
settlement/refund authority. Its composition dependency is PPA Core.

At the Adapter, `gl.message.sender_address` is the calling adjudicator.
Registration binds that actual caller to an authority fingerprint; a JSON
`source_contract` value is never provenance. An `UNDETERMINED`, expired,
unregistered, revoked, or fingerprint-mismatched receipt remains
non-actionable. Duplicate decision IDs remain single-use.

`dispatch_proposal` emits to Core with v0.4 `on="decided"`. This is
asynchronous and non-atomic: Core executes later and independently revalidates
all economic gates. Core's persisted consequence is authoritative; the Adapter
does not gain a balance or outcome authority. Invalid-call failures use
`gl.vm.UserError`; their payload is available through `UserError.data`.

## Expected errors and security assumptions

Stable refusal reasons include `REJECTED_SOURCE_NOT_REGISTERED`,
`REJECTED_SOURCE_FINGERPRINT_MISMATCH`, `REJECTED_UNDETERMINED`,
`REJECTED_EXPIRED`, `REJECTED_PROPOSAL_REPLAY`, `REJECTED_POLICY`,
`REJECTED_AMOUNT`, and `REJECTED_RECIPIENT`.

Origin binding proves attribution, not correctness. A registered but
compromised adjudicator can still report a false `ACCEPTED` decision. The
Adapter cannot settle funds and cannot widen account policy, amount, or
recipient.

## Tests and vectors

The task toolchain is `genlayer-test==0.30.2`, `genlayer-py==0.19.2`, and
`genvm-linter==0.11.1rc2` in `/tmp/ppa-genlayer-v04`. From the repository root:

```sh
/tmp/ppa-genlayer-v04/bin/genvm-lint check primitives/ppa-receipt-adapter/implementations/genlayer/ppa_receipt_adapter.py
/tmp/ppa-genlayer-v04/bin/python tools/nomos_run_vectors.py primitives/ppa-receipt-adapter/implementations/genlayer/ppa_receipt_adapter.py --vectors primitives/ppa-receipt-adapter/vectors/v0.1.json --base "$PWD"
```

Run direct tests and cross-contract tests from the existing localnet-only
scratch config directory:

```sh
ROOT=/home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08
SCRATCH="$ROOT/.superpowers/sdd/2026-12-08-ppa-extensions-implementation-r1/scratch"
cd "$SCRATCH"
PYTHONPATH="$ROOT" /tmp/ppa-genlayer-v04/bin/python -m pytest "$ROOT/primitives/ppa-core/implementations/genlayer/tests/test_runtime_migration.py" "$ROOT/primitives/ppa-receipt-adapter/implementations/genlayer/tests/test_ppa_receipt_adapter.py" -q
PYTHONPATH="$ROOT" /tmp/ppa-genlayer-v04/bin/python -m pytest "$ROOT/tests/split/test_ppa_split_cross_contract.py" -q
```

Cross-contract tests require the already-running local GLSim at
`127.0.0.1:4000`. Historical v0.2 evidence does not prove v0.4 behavior.
Future Bradbury Phase 3 use requires fresh Core and Adapter deployments, fresh
Adapter registration in Core, and fresh adjudicator registration in the
Adapter. No live deployment or remote state change is authorized by this
implementation.

## Unsupported

The real web/LLM adjudication producer, external token custody, bridges, and
frontend integration remain unsupported.
