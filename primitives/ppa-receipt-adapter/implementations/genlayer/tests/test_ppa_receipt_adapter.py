"""Direct-mode compatibility tests for the PPA Receipt / Proposal Adapter."""
import json
from pathlib import Path

import pytest


CONTRACT = str(
    Path(__file__).resolve().parents[5]
    / "primitives/ppa-receipt-adapter/implementations/genlayer/ppa_receipt_adapter.py"
)
FINGERPRINT = "sha256:adapter-v04-test"
FAR = "2099-01-01T00:00:00+00:00"
PAST = "2020-01-01T00:00:00+00:00"


def _hex(address):
    if isinstance(address, (bytes, bytearray)):
        raw = bytes(address).hex()
    else:
        raw = address.as_hex if hasattr(address, "as_hex") else str(address)
    raw = raw.lower()
    return raw if raw.startswith("0x") else "0x" + raw


def _setup(direct_vm, direct_deploy, owner, core, adjudicator):
    direct_vm.sender = owner
    contract = direct_deploy(CONTRACT)
    contract.initialize(_hex(owner), _hex(core))
    contract.register_adjudicator(json.dumps({
        "source_contract": _hex(adjudicator),
        "authority_fingerprint": FINGERPRINT,
        "policy_version": "POLICY-1",
        "created_at": PAST,
        "expires_at": FAR,
    }))
    return contract


def _receipt(decision_id, source_contract, status="ACCEPTED", evidence_hash="sha256:evidence"):
    return json.dumps({
        "decision_id": decision_id,
        "source_contract": source_contract,
        "authority_fingerprint": FINGERPRINT,
        "question_hash": "sha256:question",
        "evidence_hash": evidence_hash,
        "decision_status": status,
        "equivalence_mode": "comparative",
        "policy_version": "POLICY-1",
        "created_at": PAST,
        "expires_at": FAR,
    })


def test_registered_matching_origin_remains_actionable(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie
):
    contract = _setup(direct_vm, direct_deploy, direct_alice, direct_charlie, direct_bob)
    direct_vm.sender = direct_bob

    result = contract.submit_decision_receipt(_receipt("DEC-BOUND", _hex(direct_bob)))

    assert result["actionability"] == "ACTIONABLE"
    assert result["origin_status"] == "BOUND"
    assert result["reason_code"] == ""
    stored = contract.get_receipt("DEC-BOUND")
    assert stored["source_contract"] == _hex(direct_bob)


def test_undetermined_receipt_remains_non_actionable(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie
):
    contract = _setup(direct_vm, direct_deploy, direct_alice, direct_charlie, direct_bob)
    direct_vm.sender = direct_bob

    result = contract.submit_decision_receipt(
        _receipt("DEC-UNDETERMINED", _hex(direct_bob), "UNDETERMINED")
    )

    assert result["actionability"] == "NON_ACTIONABLE"
    assert result["reason_code"] == "REJECTED_UNDETERMINED"
    stored = contract.get_receipt("DEC-UNDETERMINED")
    assert stored["actionability"] == "NON_ACTIONABLE"
    assert stored["fail_reason"] == "REJECTED_UNDETERMINED"


def test_duplicate_decision_remains_single_use(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie
):
    contract = _setup(direct_vm, direct_deploy, direct_alice, direct_charlie, direct_bob)
    direct_vm.sender = direct_bob
    original = contract.submit_decision_receipt(_receipt("DEC-ONCE", _hex(direct_bob)))
    original_record = contract.get_receipt("DEC-ONCE")

    duplicate = contract.submit_decision_receipt(
        _receipt(
            "DEC-ONCE",
            _hex(direct_bob),
            status="UNDETERMINED",
            evidence_hash="sha256:replacement",
        )
    )

    assert original["actionability"] == "ACTIONABLE"
    assert duplicate == {
        "status": "REJECTED",
        "reason_code": "REJECTED_PROPOSAL_REPLAY",
        "decision_id": "DEC-ONCE",
    }
    assert contract.get_receipt("DEC-ONCE") == original_record


def test_v04_user_error_payload_preserves_message(
    direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie
):
    contract = _setup(direct_vm, direct_deploy, direct_alice, direct_charlie, direct_bob)

    with pytest.raises(Exception) as error:
        contract.initialize(_hex(direct_alice), _hex(direct_charlie))

    assert error.value.data == "PPA Adapter: already initialized"
