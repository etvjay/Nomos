"""Behavioral coverage for Core's rejected-proposal consequence paths."""

import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[5]
CONTRACT = str(ROOT / "primitives/ppa-core/implementations/genlayer/ppa_core.py")
SOURCE = ROOT / "primitives/ppa-core/implementations/genlayer/ppa_core.py"
RECIPIENT = "0x9f6aa7364d20cf25f054ea83f3cb950317fd34b6"
OTHER = "0x1111111111111111111111111111111111111111"
FAR = "2099-01-01T00:00:00+00:00"
PAST = "2020-01-01T00:00:00+00:00"


def _hex(address):
    if isinstance(address, (bytes, bytearray)):
        raw = bytes(address).hex()
    else:
        raw = address.as_hex if hasattr(address, "as_hex") else str(address)
    raw = raw.lower()
    return raw if raw.startswith("0x") else "0x" + raw


def _warp(direct_vm, iso):
    direct_vm.warp(iso)
    gl_module = sys.modules.get("genlayer.gl")
    if gl_module is not None and isinstance(
        getattr(gl_module, "message_raw", None), dict
    ):
        gl_module.message_raw["datetime"] = iso


def _proposal(**overrides):
    proposal = {
        "proposal_id": "PR1",
        "decision_id": "DEC1",
        "payment_id": "PAY1",
        "account_id": "ACC1",
        "to": RECIPIENT,
        "amount": "10",
        "policy_version": "POLICY-1",
        "evidence_hash": "sha256:evidence",
        "expires_at": FAR,
    }
    proposal.update(overrides)
    return proposal


CASES = [
    ("unregistered_adapter", "REJECTED_CALLER_NOT_REGISTERED_ADAPTER", None),
    ("revoked_adapter", "REJECTED_ADAPTER_REVOKED", None),
    ("expired_adapter", "REJECTED_EXPIRED", None),
    ("invalid_ids", "REJECTED_PROPOSAL_REPLAY", None),
    ("expired_proposal", "REJECTED_EXPIRED", None),
    ("invalid_recipient", "REJECTED_RECIPIENT", None),
    ("invalid_amount", "REJECTED_AMOUNT", None),
    ("missing_account", "REJECTED_POLICY", "NO_ACCOUNT"),
    ("inactive_account", "REJECTED_POLICY", "ACCOUNT_NOT_ACTIVE"),
    ("policy_version_drift", "REJECTED_POLICY", "POLICY_VERSION_DRIFT"),
    ("recipient_not_allowlisted", "REJECTED_RECIPIENT", "NOT_ALLOWLISTED"),
    ("per_tx_limit", "REJECTED_AMOUNT", "PER_TX_LIMIT"),
    ("payment_replay", "REJECTED_REPLAY", "PAYMENT_ID_EXISTS"),
    ("attestation_failure", "REJECTED_ATTESTATION", "ATTESTATION_MISSING"),
    ("insufficient_capital", "REJECTED_CAPITAL", "INSUFFICIENT_UNCOMMITTED"),
]


def _setup_case(direct_vm, direct_deploy, owner, adapter, case):
    direct_vm.sender = owner
    contract = direct_deploy(CONTRACT)
    contract.initialize(_hex(owner))

    rules = {
        "daily_limit": "1000",
        "per_tx_limit": "100",
        "currency": "USDC",
    }
    balance = "100"
    if case == "recipient_not_allowlisted":
        rules["allowlist"] = [OTHER]
    elif case == "policy_version_drift":
        rules["policy_version"] = "POLICY-OLD"
    elif case == "attestation_failure":
        rules["require_attestation"] = True
        rules["attestation_policy_version"] = "POLICY-1"
        rules["attestation_issuers"] = ["0x2222222222222222222222222222222222222222"]
    elif case == "insufficient_capital":
        balance = "1"

    contract.create_account("ACC1", json.dumps(rules))
    if balance != "0":
        contract.deposit("ACC1", balance)

    if case != "unregistered_adapter":
        contract.register_adapter(_hex(adapter))
    if case == "revoked_adapter":
        contract.revoke_adapter(_hex(adapter))
    elif case == "expired_adapter":
        contract.register_adapter_window(
            _hex(adapter), "2030-01-01T00:00:00+00:00"
        )
        _warp(direct_vm, "2031-01-01T00:00:00+00:00")
    elif case == "inactive_account":
        account = contract.get_account("ACC1")
        account["status"] = "SUSPENDED"
        contract.accounts["ACC1"] = json.dumps(account)
    elif case == "payment_replay":
        contract.send("ACC1", "PAY1", RECIPIENT, "10")

    proposal_overrides = {}
    if case == "invalid_ids":
        proposal_overrides["proposal_id"] = ""
    elif case == "expired_proposal":
        proposal_overrides["expires_at"] = PAST
    elif case == "invalid_recipient":
        proposal_overrides["to"] = "not-an-address"
    elif case == "invalid_amount":
        proposal_overrides["amount"] = "0"
    elif case == "missing_account":
        proposal_overrides["account_id"] = "MISSING"
    elif case == "per_tx_limit":
        proposal_overrides["amount"] = "101"
    elif case == "insufficient_capital":
        proposal_overrides["amount"] = "10"

    direct_vm.sender = adapter
    return contract, _proposal(**proposal_overrides)


@pytest.mark.parametrize(("case", "reason", "detail"), CASES, ids=[c[0] for c in CASES])
def test_rejected_proposal_preserves_consequence_and_storage(
    direct_vm,
    direct_deploy,
    direct_alice,
    direct_bob,
    case,
    reason,
    detail,
):
    contract, proposal = _setup_case(
        direct_vm, direct_deploy, direct_alice, direct_bob, case
    )
    caller = _hex(direct_bob).removeprefix("0x")
    proposal_id = proposal["proposal_id"]
    payment_id = proposal["payment_id"]
    account_id = "ACC1"
    account_before = contract.get_account(account_id)
    payment_before = contract.payments.get(payment_id)

    result = contract.execute_proposal(json.dumps(proposal))
    stored = contract.get_consequence(proposal_id)

    assert result == stored
    assert result == {
        "proposal_id": proposal_id,
        "decision_id": proposal["decision_id"],
        "payment_id": payment_id,
        "adapter_caller": caller,
        "reason_code": reason,
        "requested_amount": proposal["amount"],
        "requested_recipient": proposal["to"],
        "policy_version": proposal["policy_version"],
        "created_at": result["created_at"],
        "status": "REJECTED",
        **({"detail": detail} if detail is not None else {}),
        **(
            {"expires_at": proposal["expires_at"]}
            if case == "expired_proposal"
            else {}
        ),
    }
    assert isinstance(result["created_at"], str)
    assert contract.get_account(account_id) == account_before
    if case == "payment_replay":
        assert contract.payments.get(payment_id) == payment_before
        assert contract.get_payment(payment_id)["status"] == "SETTLED"
    else:
        assert contract.payments.get(payment_id) == payment_before is None


def test_rejected_call_sites_share_proposal_context_helper():
    source = SOURCE.read_text()

    assert "def _reject_proposal(" in source
    assert source.count("self._reject_proposal(") == len(CASES)
