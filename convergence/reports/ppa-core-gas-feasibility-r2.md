# PPA Core Gas Feasibility R2 — Task 1 Attempt Ledger

## Current disposition

**BLOCKED.** The user-authorized complete rerun attempted all four exact
matrix rows through the guarded provider path with one quote and a shared
transaction template. Three rows returned gas results, while the
integer-chainId row was `INCONCLUSIVE` with sanitized error type
`GenLayerError`. Every gas result is above R1's fixed cap, and the matrix does
not establish an eligible validation-factoring candidate. No Core or test
source was changed.

The first partial attempt below remains separate evidence and is not combined
with the authorized rerun.

## Attempt 1 — Partial initial run (commit `9e99baad186a26160d0c8ab244ac185d2f350f1d`)

### Attempt 1 disposition

**BLOCKED — the approved four-request matrix did not complete.** The Core-only
harness successfully sent the row 1 estimate request, then stopped at a local
guard because it did not capture exactly one latest-block base-fee value.
Rows 2–4 were not sent. No additional estimate request was made to recover
the discarded in-memory transaction template or fee quote.

This is partial diagnostic evidence, not an acceptance or deployment receipt.
It does not support selecting a new semantics-preserving Core candidate. No
Core source or test change was made.

### Provenance and preflight

- Work Contract: `WORK-PPA-CORE-GAS-FEASIBILITY-2026-12-08-R2`, state
  `FROZEN`; freeze commit `4cfa0b033ac8fc312635cbcd1aae2399b50c4d31`.
- R2 source base: `2e690e76082a5b8bcb3bef5f6e40e68dbeb8ad2f`; dispatch HEAD was
  the metadata-only freeze commit above.
- The source base is an ancestor of HEAD; the Core source diff from that base
  was empty.
- Current Core: 19,961 bytes,
  SHA-256
  `a50ccb39191be35770a5daecb34c3afbe67acb7736af21f3f61b3a8439ccdecc`.
- `python tools/nomos_converge.py fingerprint ppa-core`:
  `sha256:4543a62c7afc4778a3b9d89be69e16a1b37fb7a5ccc3902e7d9711d0ee7a3a8e`,
  matching the frozen R2 authority fingerprint.
- Before the first estimate, the harness loaded only
  `ppa_core.py` from commit
  `b3caae90ae09130e6009e13140afbf2ab7362ae6` in memory and verified its
  expected SHA-256
  `be5da4910c502c03070c7dd55dc74f97842da930cff428f4278cc6cdcb77a37b`
  and 20,167-byte size. That comparison source was **not** submitted because
  matrix row 3 was not reached.

### Approved profile and safety

- SDK: `genlayer-py==0.19.2`.
- Preset: current `testnet_bradbury`, chain ID `4221`.
- Endpoint: `https://rpc.testnet-chain.genlayer.com`.
- Sender: `0x8311BfD717708d6E9c4933e80762cc4901F836BF`.
- Runner in the Core source: `kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`.
- Fee-manager inputs: leader allocation `100`, validator allocation `200`,
  appeal rounds `0`, rotations `[0]`. One fresh quote was obtained and used
  for row 1; its numeric value was held in memory but was not printed before
  the harness stopped.
- The harness blocked all `eth_send*` calls before provider dispatch. It did
  not sign, broadcast, deploy, or change remote state. No calldata was
  printed or logged. Only the current Core source was included in an estimate
  request; no Adapter or pre-helper source was sent.

The harness selected one `valid_until` and `_prepare_transaction` read the
nonce and latest block while preparing row 1. The harness stopped before its
summary output, so the quote value, `valid_until`, nonce, base fee, and fee
fields are not preserved in this report. The row 1 transaction template was
only in process memory and was discarded on exit. Reconstructing it would
require additional RPC reads and another estimate, so no retry was made.

### Matrix results

R1's unchanged gas cap is **16,773,925**.

| Row | Source | Transport `chainId` | Result |
|---|---|---|---|
| 1 | Current Core, 19,961 bytes, SHA-256 `a50ccb39191be35770a5daecb34c3afbe67acb7736af21f3f61b3a8439ccdecc` | Hex `0x107d` | **17,806,394 gas**; above cap by 1,032,469 |
| 2 | Same current source and intended identical prepared transaction | Integer `4221` | **NOT RUN** |
| 3 | Pre-helper Core, 20,167 bytes, SHA-256 `be5da4910c502c03070c7dd55dc74f97842da930cff428f4278cc6cdcb77a37b` | Hex `0x107d` | **NOT RUN** |
| 4 | Repeat of row 1 using the same prepared transaction and quote | Hex `0x107d` | **NOT RUN** |

The local guard failure was the requirement that exactly one
`eth_getBlockByNumber("latest")` response with `baseFeePerGas` be captured.
Its observed count was not included in the sanitized output; no provider
rejection was reported for row 1. The harness terminated before issuing
rows 2–4. This measurement therefore cannot establish chain-ID transport
effects, source effects, or same-profile variation.

### Prior evidence and limits

- R1's existing fresh estimate for the same current Core source is
  **17,806,268 gas**, 126 gas below this row 1 result. That prior estimate
  used a different fresh quote and transaction context. With no repeat row,
  the 126-gas difference is not evidence of same-profile variation or of a
  source effect.
- The R1 pre-helper estimate of **17,946,865 gas** was made in a separate
  request with a different quote and transaction context. It is not a
  substitute for the unrun, controlled row 3.
- No gas result is inferred from source or payload byte counts. Row 1 being
  above the fixed cap does not establish whether the network would reject a
  deployment.
- No evidence from this incomplete matrix justifies the one eligible
  validation-factoring candidate. The next task must not edit Core based on
  this partial run; a new, safely instrumented diagnostic authorization is
  required before any additional estimate request.

### Commands and change scope

Preflight and harness checks:

```sh
git -C /home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08 merge-base --is-ancestor 2e690e76082a5b8bcb3bef5f6e40e68dbeb8ad2f HEAD
git -C /home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08 diff --exit-code 2e690e76082a5b8bcb3bef5f6e40e68dbeb8ad2f -- primitives/ppa-core/implementations/genlayer/ppa_core.py
sha256sum /home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08/primitives/ppa-core/implementations/genlayer/ppa_core.py
wc -c </home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08/primitives/ppa-core/implementations/genlayer/ppa_core.py
python /home/ubuntu/nomos/.worktrees/ppa-extensions-2026-12-08/tools/nomos_converge.py fingerprint ppa-core
python3 -c 'from pathlib import Path; p=Path("/tmp/ppa-r2-core-gas-estimate.py"); compile(p.read_text(), str(p), "exec"); print("syntax=PASS")'
/tmp/ppa-genlayer-v04/bin/python /tmp/ppa-r2-core-gas-estimate.py
```

The harness command returned exit code 2 after row 1 and before rows 2–4,
with sanitized error type `HarnessGuardError`. No Core tests, vectors, or
convergence acceptance gates were run; no source change was made. The
temporary harness was removed after recording this report. The R1 workspace
and Work Contract, the frozen R2 Work Contract, the approved plan, and all
Core source/tests remain unchanged.

## Attempt 2 — Complete user-authorized rerun

### Safety and instrumentation

- Dispatch base: `9e99baad186a26160d0c8ab244ac185d2f350f1d`; this attempt used
  a new fee quote and transaction template. No result from Attempt 1 was
  reused.
- Before any configured-RPC estimate, the local mocked guard self-test
  returned `self_test=PASS network_calls=0`. It verified row transport
  transformations, send blocking before forwarding, rejection of an
  unapproved fifth estimate, pre-forward rejection when base-fee capture is
  absent, and sanitized provider exceptions.
- An offline probe against the pinned SDK object verified provider identity
  and the installed `get_block` hook without making a configured-RPC call.
- For the live run, the harness wrapped `client.w3.eth.get_block` while
  `_prepare_transaction` was armed. It captured `baseFeePerGas` from the
  returned `"latest"` block before the SDK could issue `eth_estimateGas`.
  Before forwarding row 1, the provider wrapper required exactly one captured
  latest-block read, a present base-fee value, fee fields matching that base
  fee, the expected row/source/chain form, and no `gas` field. A failed check
  would stop before forwarding that estimate.
- The provider wrapper blocks every `eth_send*` before forwarding and enforces
  a hard maximum of four estimate calls. Request `data` and full params stayed
  in memory only; neither was printed, logged, or persisted. No Adapter
  source, signing, broadcast, deployment, or remote state change was involved.

### Rerun profile and shared transaction fields

- SDK: `genlayer-py==0.19.2`; preset: `testnet_bradbury`; chain ID `4221`;
  endpoint `https://rpc.testnet-chain.genlayer.com`.
- Runner: `kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0`.
- Sender: `0x8311BfD717708d6E9c4933e80762cc4901F836BF`; recipient:
  `0x0f4F0e05475723790E4a2ed0598370783C300926`.
- One fresh fee quote used leader allocation `100`, validator allocation
  `200`, appeal rounds `0`, and rotations `[0]`; `feeValue` was
  `1000000000002588`.
- Shared prepared fields: transaction `value=1000000000002588`; nonce `0x0`;
  base fee `10000000`;
  `maxFeePerGas=0x77ce2a80`;
  `maxPriorityFeePerGas=0x77359400`; `valid_until=1796766495`.
- The same prepared transaction, sender, recipient, value, fee fields, quote,
  nonce, base fee, and `valid_until` were used for all rows. Rows 1, 3, and 4
  transported `chainId` as `0x107d`; row 2 transported it as integer `4221`.
  Row 3 changed only the embedded Core source. Row 4 repeated row 1.

### Four-request matrix

The R1 cap remains **16,773,925 gas**.

| Row | Source | Transport `chainId` | Result |
|---|---|---|---|
| 1 | Current Core, 19,961 bytes, SHA-256 `a50ccb39191be35770a5daecb34c3afbe67acb7736af21f3f61b3a8439ccdecc` | Hex `0x107d` | **17,806,310 gas**; above cap by 1,032,385 |
| 2 | Same current source and same prepared transaction as row 1 | Integer `4221` | **INCONCLUSIVE**; sanitized error type `GenLayerError`; no gas result used |
| 3 | Pre-helper Core, 20,167 bytes, SHA-256 `be5da4910c502c03070c7dd55dc74f97842da930cff428f4278cc6cdcb77a37b` | Hex `0x107d` | **17,946,109 gas**; above cap by 1,172,184 |
| 4 | Exact repeat of row 1 with the same prepared transaction and quote | Hex `0x107d` | **17,806,086 gas**; above cap by 1,032,161 |

The provider/SDK error detail for row 2 was deliberately withheld; retained
evidence does not establish whether the integer transport form was rejected
by the endpoint or failed earlier in the provider path. It is not interpreted
as a gas result.

### Interpretation and limits

- Rows 1 and 4 differ by 224 gas for the same source, quote, and prepared
  transaction. This is observed same-profile variation; it does not clear the
  cap.
- The existing R1 baseline for current Core is `17,806,268`: row 1 is 42 gas
  higher and row 4 is 182 gas lower. That baseline used a separate fresh
  quote/transaction context and is not merged into this matrix.
- Controlled row 3 is 139,799 gas above row 1. The older R1 pre-helper
  estimate `17,946,865` is from a separate quote/transaction context and is
  not substituted for row 3.
- No gas result is inferred from source or payload byte counts. These results
  do not establish deployment acceptance or rejection.
- The matrix does not estimate the eligible factoring of validation shared
  by `execute_proposal` and `_settle`; the source comparison is the historical
  pre-helper Core, not that candidate. No Core edit is justified by this
  evidence. Core gas feasibility remains **BLOCKED** above the frozen cap.

### Commands and change scope

Local-only safety checks:

```sh
/tmp/ppa-genlayer-v04/bin/python /tmp/ppa-r2-core-gas-estimate.py --self-test-only
```

Output: `self_test=PASS network_calls=0`. An additional pinned-SDK probe used
a stubbed `get_block("latest")`, verified provider identity and capture-hook
behavior, and made no configured-RPC calls.

Exact offline hook probe:

```sh
PYTHONDONTWRITEBYTECODE=1 /tmp/ppa-genlayer-v04/bin/python - <<'PY'
import importlib.util, sys
path='/tmp/ppa-r2-core-gas-estimate.py'
spec=importlib.util.spec_from_file_location('ppa_r2_local_probe', path)
module=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=module
spec.loader.exec_module(module)
module.run_preflight()
client=module.GenLayerClient(module.testnet_bradbury)
assert client.provider is client.w3.provider
client.w3.eth.get_block=lambda block_identifier,*args,**kwargs: {'baseFeePerGas':'0x64'}
capture=module.BaseFeeCapture()
capture.armed=True
capture.install(client.w3.eth)
client.w3.eth.get_block('latest')
capture.require_ready()
assert capture.base_fee == 100
print('preflight=PASS sdk_provider_identity=PASS sdk_get_block_hook=PASS configured_rpc_calls=0')
PY
```

Rerun preflight also repeated the R2 source-base ancestry check, empty Core
diff, current source hash/size, and `ppa-core` authority fingerprint check
recorded under Attempt 1. The temporary harness separately validated both
the current and pre-helper source identities before entering the RPC path.

Authorized complete rerun:

```sh
/tmp/ppa-genlayer-v04/bin/python /tmp/ppa-r2-core-gas-estimate.py
```

Output: four estimate calls; row 2 `INCONCLUSIVE`; rows 1, 3, and 4 returned
the results above. No Core lint, tests, vectors, or acceptance gates were
run because source and tests were unchanged. The temporary harness was
removed after updating this report. The Work Contracts, approved plan, Core
source/tests, R1 workspace, and `docs/superpowers/` were not modified.

## Task 2 — Candidate support decision

**BLOCKED.** The authorized matrix does not support the only eligible
validation-factoring candidate: row 3 estimates the historical pre-helper
Core, not that candidate; rows 1, 3, and 4 are above the frozen cap, and row
2 is inconclusive. The required characterization test and Core edits were
therefore not started. No Core or test change, candidate estimate, or
additional RPC request was made. No gas result is inferred from source size.
