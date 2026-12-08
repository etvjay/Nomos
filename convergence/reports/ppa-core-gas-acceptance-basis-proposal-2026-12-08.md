# PPA Core Gas Acceptance-Basis Proposal

**Record type:** records-only proposal; not an acceptance decision
**Work Contract:** `WORK-PPA-CORE-GAS-ACCEPTANCE-BASIS-2026-12-08`
**Target:** `ppa-core`, capability version `0.1.0`
**Contract state:** `FROZEN`, dated `2026-12-08`
**Authority fingerprint:** `sha256:4543a62c7afc4778a3b9d89be69e16a1b37fb7a5ccc3902e7d9711d0ee7a3a8e`
Sources: `convergence/work/WORK-PPA-CORE-GAS-ACCEPTANCE-BASIS-2026-12-08.json` fields `workId`, `status`, `targets`, `capabilityVersion`, and `authorityFingerprint`.

## Scope and disposition

This report organizes existing repository records to inform a future decision
about the gas acceptance basis. It does not change the frozen R1 gas gate, make
an acceptance claim, authorize an estimate, or permit implementation or
deployment. R1's fixed estimate gate remains **16,773,925 gas**;
R2 is **BLOCKED** and has no final gas estimate. Sources:
`convergence/work/WORK-PPA-EXTENSIONS-2026-12-08-R1.json`,
`acceptanceGates` entry requiring separate estimates `<= 16,773,925`;
`convergence/reports/ppa-core-gas-feasibility-r2.md`, sections
“Current disposition” and “Task 3 — Final verification and disposition”.

No RPC call, estimate, source disclosure, signing, transaction submission,
deployment, or remote-state action was performed for this report. This is a
records-only task: the evidence below is read from the cited repository
records, and the local commands are repository checks only. The frozen
acceptance-basis Work Contract `acceptanceGates` explicitly prohibits those
live actions.

## Evidence register

| Datum and source record/field | Execution path and recorded context | What it establishes | What it does not establish |
|---|---|---|---|
| **Historical accepted submit gas: 16,773,925**. `convergence/deployment/ppa-split-bradbury-2026-10-17.json`, `consensusDeployCeiling.provenAccepted`; corroborated by `convergence/deployment/ppa-bradbury-spine-2026-10-17.json`, `submit_gas`. | Historical PPA Core deployment on `testnet-bradbury` (chain 4221); the split record identifies a consensus deploy through `eth_sendRawTransaction` / consensus `addTransaction`, while the spine record identifies the older `ppa.py` deployment. | A deployment with that submitted gas limit was recorded as accepted. | It is not an estimate, not `gasUsed`, and not an exact current network maximum or a current R1/R2 candidate result. The historical spine and split are distinct deployments/source variants. |
| **Historical rejected submit gas: 17,293,736**. `convergence/deployment/ppa-split-bradbury-2026-10-17.json`, `consensusDeployCeiling.rejectedAbove`. | Same recorded historical consensus-deploy path and Bradbury context as the preceding datum; error class is `eth_sendRawTransaction 'gas limit too high'` at `consensusDeployCeiling.errorClass`. | This particular higher submitted limit was rejected on that recorded attempt. | It does not prove every limit above 16,773,925 is rejected, does not define an exact network maximum, and is not an `eth_estimateGas` or `gasUsed` value. |
| **Plain-transfer path: conservative accepted gas limit 20,861,997**. `convergence/reports/BRADBURY-GAS-CEILING.json`, `method`, `result.conservativeAcceptedCeiling`, `result.measuredHighestAccepted`, `result.measuredLowestRejected`, and `result.fuzzinessNote`. | Zero-value self-transfer, explicit `gasLimit`, legacy type-0 transaction, fee above chain minimum; the report says the probe discriminates node rejection of the gas-limit field and deliberately excludes `gasUsed` as a ceiling signal. Its recorded boundary is soft/variable; 20,927,934 passed during binary search but failed confirmation. | The historical record reports 20,861,997 as a conservative accepted gas limit for this plain-transfer probe path. | It is not the PPA consensus deployment path result, an exact stable/current maximum, an estimate, or measured `gasUsed`; it does not settle PPA deployment acceptance. The ceiling report's `caveat` explicitly scopes the measurement to the plain EVM path. |
| **PPA Core deployment estimate: 16,470,225**. `convergence/deployment/ppa-split-bradbury-2026-10-17.json`, `deployments.ppaCore.estimate`. | Split Core deployment record on Bradbury, paired in the same object with `submitGas: 16,773,925`, `gasUsed: 15,251,280`, and `evmStatus: 1`. | The deployment record distinguishes the estimate used in that historical deployment from its submit limit and post-execution gas usage; it records successful EVM status for that deployment. | It does not estimate the current R1/R2 source in a current transaction context, prove the R1/R2 estimate gate, or establish a present-day acceptance threshold. |
| **PPA Core deployment submitted limit: 16,773,925; measured `gasUsed`: 15,251,280**. `convergence/deployment/ppa-split-bradbury-2026-10-17.json`, `deployments.ppaCore.submitGas` and `deployments.ppaCore.gasUsed`. | The same historical split Core deploy record as above; `submitGas` is the submitted transaction gas limit, whereas `gasUsed` is recorded separately after execution. | The record supplies distinct submitted-limit and consumed-gas values for that successful historical transaction. | `gasUsed` is not the estimate or submitted limit, and none of these values alone establishes a current network ceiling or R1/R2 acceptance. |
| **Older PPA spine deploy: estimate 16,470,433; submit limit 16,773,925; `gas_used` 15,251,472**. `convergence/deployment/ppa-bradbury-spine-2026-10-17.json`, fields `estimate_gas`, `submit_gas`, `gas_used`. | Historical `ppa.py` core+spine v0.2 deployment on Bradbury, as identified by `variant`, `contractFile`, `contractAddress`, and `evmTxHash`. | This separate record also differentiates estimate, submitted gas limit, and gas consumed for its recorded deployment. | It is a different historical source/deployment from split Core and does not supply a current R1/R2 estimate, maximum, or acceptance decision. |
| **Historical v0.3 monolith estimate: 18,719,528; recorded submit-at-5%-buffer: 19,655,504**. `convergence/deployment/ppa-v03-origin-gas-blocked-2026-10-17.json`, `gas.estimate_gas`, `gas.submit_at_plus_5pct`, and `estimator_provenance`. | Recorded read-only invocation of `genlayer_py.contracts.actions._prepare_transaction`, described as the same transaction-preparation function used by `deploy_contract()` to build and estimate, with no signing or broadcast. The record later marks the initial status superseded and not network-blocked. | It documents a historical estimator result and a separately computed proposed submit amount for the v0.3 monolith. | The submit-at-buffer value is not an observed submitted transaction or `gasUsed`; the estimate is not an R1/R2 candidate estimate or an acceptance result. |
| **Historical “observed accept ceiling” of 16,773,925 was a mistaken ceiling assumption.** `convergence/work/WORK-PPA-V03-ORIGIN-2026-10-17.json`, `gasGate.observedAcceptCeiling`, `gasGate.status`, and `gasGate.ceilingCorrection`; and `convergence/deployment/ppa-v03-origin-gas-blocked-2026-10-17.json`, `statusCorrection`. | The v0.3 Work Contract originally required stopping if estimate exceeded 16,773,925; the later ceiling-correction entries point to `convergence/reports/BRADBURY-GAS-CEILING.json`. | The repository records explicitly supersede the original network-blocked interpretation: 16,773,925 was a prior submit value, not a measured maximum. | The correction does not itself authorize changing R1's frozen cap, establish a replacement cap, or establish current PPA acceptance. |
| **R2 diagnostic matrix results: current-source rows 17,806,310 and 17,806,086; pre-helper row 17,946,109; integer `chainId` row inconclusive.** `convergence/reports/ppa-core-gas-feasibility-r2.md`, “Attempt 2 — Complete user-authorized rerun”, subsections “Four-request matrix” and “Interpretation and limits”. | Recorded four-request estimate matrix using `genlayer-py==0.19.2`, `testnet_bradbury`, chain ID 4221 and one shared prepared transaction/fee quote; rows used hex `0x107d` except the inconclusive integer `4221` row. The report says rows 1, 3, and 4 returned estimates, while row 2 had sanitized `GenLayerError`. | It preserves historical diagnostic estimates and documents their transaction/profile comparison. It says rows 1, 3, and 4 exceeded the unchanged 16,773,925 cap. | These diagnostic estimates do not constitute the final source-bound estimate; the inconclusive row is not a gas result; the results do not establish deployment acceptance/rejection or support inferring gas from source size. |
| **R2 final attempt: no final estimate result.** `convergence/reports/ppa-core-gas-feasibility-r2.md`, “Task 3 — Final verification and disposition”, subsection “Final binding estimate attempt”; also “Final checks”, `Final source-bound estimate` row. | The local guard stopped before forwarding `eth_estimateGas`; the recorded result is `final_estimate=BLOCKED exception_type=GuardError`. The report states no estimate result exists and no retry occurred. | R2 did not produce a final source-bound estimate; the forwarding guard blocked before the provider received `eth_estimateGas`. | It is not a zero estimate, a provider's rejection, or evidence that a gas value passed or failed the cap. |
| **R1 frozen estimate threshold: 16,773,925.** `convergence/work/WORK-PPA-EXTENSIONS-2026-12-08-R1.json`, `acceptanceGates` entry “Record fresh, separate eth_estimateGas results ... each result is <= 16,773,925”; R2 repeats the unchanged cap in `convergence/work/WORK-PPA-CORE-GAS-FEASIBILITY-2026-12-08-R2.json`, `notes` and `acceptanceGates`. | This is the current frozen acceptance rule for separate fresh estimates on each named R1 contract, not a measurement of node policy. | It establishes which threshold the existing R1/R2 Work Contracts prescribe. | It does not prove that the threshold equals a current network maximum or that R1/R2 passed. |

### Quantity distinctions

- **Estimate gas** is the result of an `eth_estimateGas`-style preparation/request, as in the historical `estimate`/`estimate_gas` fields and R2's diagnostic matrix.
- **Submitted gas limit** (`submitGas`, `submit_gas`, `submit_at_plus_5pct`, or a probe's `gasLimit`) is the limit supplied with a transaction. A previously accepted or rejected submitted value is not interchangeable with an estimate.
- **`gasUsed`** (`gasUsed`, `gas_used`) is the execution gas recorded after a transaction; the ceiling report explicitly excludes it as a ceiling signal.

Sources for these distinctions: `convergence/deployment/ppa-split-bradbury-2026-10-17.json`,
`deployments.ppaCore.estimate`, `submitGas`, and `gasUsed`;
`convergence/deployment/ppa-bradbury-spine-2026-10-17.json`,
`estimate_gas`, `submit_gas`, and `gas_used`;
`convergence/reports/BRADBURY-GAS-CEILING.json`,
`method`; and `convergence/deployment/ppa-v03-origin-gas-blocked-2026-10-17.json`,
`gas.estimate_gas`, `gas.submit_at_plus_5pct`, and
`gas_model.caveat`.

## Evidence gaps

The repository records do not provide an exact, current network gas maximum:
the accepted/rejected submission bracket is historical and path-specific, and
the separate plain-transfer measurement is explicitly soft/variable. Sources:
`convergence/deployment/ppa-split-bradbury-2026-10-17.json`,
`consensusDeployCeiling`; `convergence/reports/BRADBURY-GAS-CEILING.json`,
`result.fuzzinessNote` and `caveat`.

The records also do not supply an R2 final estimate: the final guarded request
was blocked before forwarding to `eth_estimateGas`. Source:
`convergence/reports/ppa-core-gas-feasibility-r2.md`, section
“Final binding estimate attempt”. Diagnostic matrix estimates cannot fill this
gap because the feasibility report identifies the matrix as diagnostic and
separates it from the final source-bound estimate, in
“Attempt 2 — Complete user-authorized rerun” and “Task 3 — Final verification
and disposition”.

## Future acceptance-basis decision (proposal only)

1. **Keep the frozen gate in force unless and until it is separately changed.**
   The operative R1/R2 gate remains separate fresh estimates at or below
   16,773,925; this report authorizes no threshold or cap change.
   Source: `convergence/work/WORK-PPA-EXTENSIONS-2026-12-08-R1.json`,
   `acceptanceGates`; `convergence/work/WORK-PPA-CORE-GAS-ACCEPTANCE-BASIS-2026-12-08.json`,
   `acceptanceGates`.
2. **If a different acceptance basis is desired, obtain an explicit user
   decision and a separate frozen Work Contract first.** That contract should
   name the evidence type that is normative (for example, a source-bound
   estimate versus an observed submission outcome), the exact execution path,
   transaction preparation/runtime profile, freshness requirements, and
   treatment of path-specific or variable observations. This is a proposed
   process, not a claim about the right numerical threshold.
3. **Any new estimate or network measurement requires separate authorization.**
   It should preserve the frozen R1/R2 constraints until the new contract
   explicitly supersedes them, record estimate gas, submitted gas limit and
   `gasUsed` separately where applicable, and not use plain-transfer evidence
   as a proxy for a PPA deploy. No such action is authorized by this report.
   The current contract forbids live actions and cap changes:
   `convergence/work/WORK-PPA-CORE-GAS-ACCEPTANCE-BASIS-2026-12-08.json`,
   `acceptanceGates` and `notes`.

## Local verification and integrity

Frozen baseline recorded before Task 2 in
`.superpowers/sdd/2026-12-08-ppa-gas-acceptance-basis/progress.md`:

- R1 Work Contract SHA-256:
  `0c289f6548b2aa90018276b3afe7abb2096f7f745d7e63921d809fb71cc1f035`.
- R2 Work Contract SHA-256:
  `7d3d2ac3270a4dc3b97d0a00c784bd69cdac70e01c74f19af27a190e2754c668`.
- `ppa-core` fingerprint:
  `sha256:4543a62c7afc4778a3b9d89be69e16a1b37fb7a5ccc3902e7d9711d0ee7a3a8e`.

The checks below are repository-consistency and integrity checks only. They
are **not PPA acceptance evidence** and do not establish that R1 or R2 passed
its acceptance gates. The recorded hashes and fingerprint match the frozen
baseline above.

| Check | Exact command | Observed result |
|---|---|---|
| Nomos lint | `python tools/nomos_lint.py` | **PASS**, exit 0 — `NOMOS-LINT PASS: constitutional, capability, convergence and GenLayer contracts are consistent` |
| Convergence consistency | `python tools/nomos_converge.py check` | **PASS**, exit 0 — `NOMOS-CONVERGE PASS: portable capability and convergence contracts are internally consistent` |
| Frozen acceptance-basis contract JSON | `python -m json.tool convergence/work/WORK-PPA-CORE-GAS-ACCEPTANCE-BASIS-2026-12-08.json` | **PASS**, exit 0 — valid JSON formatted to stdout |
| Whitespace check | `git diff --check` | **PASS**, exit 0 — no whitespace errors |
| R1/R2 Work Contract SHA-256 and `ppa-core` fingerprint | `sha256sum convergence/work/WORK-PPA-EXTENSIONS-2026-12-08-R1.json convergence/work/WORK-PPA-CORE-GAS-FEASIBILITY-2026-12-08-R2.json && python tools/nomos_converge.py fingerprint ppa-core` | **PASS**, exit 0 — R1 `0c289f6548b2aa90018276b3afe7abb2096f7f745d7e63921d809fb71cc1f035`; R2 `7d3d2ac3270a4dc3b97d0a00c784bd69cdac70e01c74f19af27a190e2754c668`; fingerprint `sha256:4543a62c7afc4778a3b9d89be69e16a1b37fb7a5ccc3902e7d9711d0ee7a3a8e` |
