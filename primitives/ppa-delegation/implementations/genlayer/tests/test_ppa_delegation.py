"""Direct tests for the deterministic PPA Delegation component."""

import json
import sys
from pathlib import Path

import pytest
from gltest.direct.loader import create_address


CONTRACT = str(
    Path(__file__).resolve().parents[5]
    / "primitives/ppa-delegation/implementations/genlayer/ppa_delegation.py"
)
OWNER = "0x2bd806c97f0e00af1a1fc3328fa763a9269723c8"
PRINCIPAL = "0x9f6aa7364d20cf25f054ea83f3cb950317fd34b6"
EXPIRES = "2099-01-01T00:00:00+00:00"


def _record(value):
    return json.loads(value) if isinstance(value, str) else dict(value)


def _setup(direct_vm, direct_deploy, direct_alice):
    direct_vm.sender = direct_alice
    contract = direct_deploy(CONTRACT)
    contract.initialize(OWNER)
    return contract


def _grant(contract, grant_id, principal=PRINCIPAL, per_tx="100", daily="500",
           expires_at=EXPIRES):
    return contract.delegate(grant_id, principal, per_tx, daily, expires_at)


def _warp(direct_vm, iso):
    direct_vm.warp(iso)
    gl_module = sys.modules.get("genlayer.gl")
    if gl_module is not None and isinstance(getattr(gl_module, "message_raw", None), dict):
        gl_module.message_raw["datetime"] = iso


def test_non_owner_cannot_grant_or_revoke(direct_vm, direct_deploy, direct_alice):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    _grant(contract, "grant-1")

    direct_vm.sender = create_address("mallory")
    with pytest.raises(Exception):
        _grant(contract, "grant-2")
    with pytest.raises(Exception):
        contract.revoke_delegation("grant-1")

    direct_vm.sender = direct_alice
    assert _record(contract.get_delegation("grant-1"))["status"] == "ACTIVE"
    with pytest.raises(Exception):
        contract.get_delegation("grant-2")


def test_expiry_at_boundary_is_inactive(direct_vm, direct_deploy, direct_alice):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    expiry = "2026-12-08T12:00:00+00:00"
    _grant(contract, "boundary", expires_at=expiry)

    _warp(direct_vm, "2026-12-08T11:59:59+00:00")
    assert _record(contract.get_delegation("boundary"))["status"] == "ACTIVE"
    assert _record(contract.get_effective_limits(PRINCIPAL))["status"] == "ACTIVE"

    _warp(direct_vm, expiry)
    assert _record(contract.get_delegation("boundary"))["status"] == "EXPIRED"
    assert _record(contract.get_effective_limits(PRINCIPAL)) == {
        "status": "INACTIVE",
        "principal": PRINCIPAL.removeprefix("0x").lower(),
    }


def test_revoke_takes_effect_immediately(direct_vm, direct_deploy, direct_alice):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    _grant(contract, "revoked")
    contract.revoke_delegation("revoked")

    assert _record(contract.get_delegation("revoked"))["status"] == "REVOKED"
    assert _record(contract.get_effective_limits(PRINCIPAL)) == {
        "status": "INACTIVE",
        "principal": PRINCIPAL.removeprefix("0x").lower(),
    }


def test_effective_limits_are_minimum_across_active_grants(
    direct_vm, direct_deploy, direct_alice
):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    _grant(contract, "wide", per_tx="900", daily="5000")
    _grant(contract, "narrow", per_tx="250", daily="1200")

    assert _record(contract.get_effective_limits(PRINCIPAL)) == {
        "status": "ACTIVE",
        "principal": PRINCIPAL.removeprefix("0x").lower(),
        "per_tx_limit": "250",
        "daily_limit": "1200",
        "grant_ids": ["narrow", "wide"],
    }


@pytest.mark.parametrize("grant_order", [("wide", "narrow"), ("narrow", "wide")])
def test_overlap_limit_result_is_insertion_order_independent(
    direct_vm, direct_deploy, direct_alice, grant_order
):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    grants = {
        "wide": ("900", "5000"),
        "narrow": ("250", "1200"),
    }
    for grant_id in grant_order:
        per_tx, daily = grants[grant_id]
        _grant(contract, grant_id, per_tx=per_tx, daily=daily)
    expected = {
        "status": "ACTIVE",
        "principal": PRINCIPAL.removeprefix("0x").lower(),
        "per_tx_limit": "250",
        "daily_limit": "1200",
        "grant_ids": ["narrow", "wide"],
    }
    assert _record(contract.get_effective_limits(PRINCIPAL)) == expected


def test_invalid_grant_is_rejected(direct_vm, direct_deploy, direct_alice):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    with pytest.raises(Exception):
        _grant(contract, "invalid", principal="not-an-address")


def test_duplicate_grant_id_is_rejected(direct_vm, direct_deploy, direct_alice):
    contract = _setup(direct_vm, direct_deploy, direct_alice)
    _grant(contract, "duplicate")
    with pytest.raises(Exception):
        _grant(contract, "duplicate", per_tx="50", daily="100")
