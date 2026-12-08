# PPA Core Gas Feasibility R2 — Task 1 Diagnostic

## Disposition

**BLOCKED — the approved four-request matrix did not complete.** The Core-only
harness successfully sent the row 1 estimate request, then stopped at a local
guard because it did not capture exactly one latest-block base-fee value.
Rows 2–4 were not sent. No additional estimate request was made to recover
the discarded in-memory transaction template or fee quote.

This is partial diagnostic evidence, not an acceptance or deployment receipt.
It does not support selecting a new semantics-preserving Core candidate. No
Core source or test change was made.

## Provenance and preflight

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

## Approved profile and safety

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

## Matrix results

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

## Prior evidence and limits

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

## Commands and change scope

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
