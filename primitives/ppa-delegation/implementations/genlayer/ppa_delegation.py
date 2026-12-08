# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

import json
import typing
from datetime import datetime, timezone

import genlayer as gl
from genlayer.storage import TreeMap


def _address(value: str) -> str:
    """Validate a 20-byte hex address and return lowercase bytes without 0x."""
    if not isinstance(value, str) or len(value) != 42 or value[:2].lower() != "0x":
        raise gl.vm.UserError("PPA_DELEGATION: invalid address")
    raw = value[2:]
    if any(char.lower() not in "0123456789abcdef" for char in raw):
        raise gl.vm.UserError("PPA_DELEGATION: invalid address")
    return raw.lower()


def _sender() -> str:
    raw = gl.message.sender_address.as_hex
    if not raw.startswith("0x"):
        raw = "0x" + raw
    return _address(raw)


def _parse_time(value: typing.Any) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise gl.vm.UserError("PPA_DELEGATION: invalid expiry")
    else:
        raise gl.vm.UserError("PPA_DELEGATION: invalid expiry")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise gl.vm.UserError("PPA_DELEGATION: expiry must include a timezone")
    return parsed.astimezone(timezone.utc)


def _now() -> datetime:
    return _parse_time(gl.message.datetime)


def _valid_id(value: str) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 64


def _valid_limit(value: str) -> bool:
    if not isinstance(value, str) or not value or len(value) > 78:
        return False
    if len(value) > 1 and value[0] == "0":
        return False
    if any(char not in "0123456789" for char in value):
        return False
    return int(value) <= (2**256 - 1)


class PPADelegation(gl.contract.Contract):
    """Owner-controlled grant and revocation records; no spend accounting."""

    meta: TreeMap[str, str]
    grants: TreeMap[str, str]

    def __init__(self) -> None:
        pass

    @gl.public.write
    def initialize(self, owner: str) -> str:
        if self.meta.get("owner"):
            raise gl.vm.UserError("PPA_DELEGATION: already initialized")
        normalized_owner = _address(owner)
        if _sender() != normalized_owner:
            raise gl.vm.UserError("PPA_DELEGATION: initializer must be owner")
        self.meta["owner"] = normalized_owner
        self.meta["grant_ids"] = "[]"
        return "initialized"

    def _assert_owner(self) -> None:
        if not self.meta.get("owner"):
            raise gl.vm.UserError("PPA_DELEGATION: not initialized")
        if _sender() != self.meta.get("owner"):
            raise gl.vm.UserError("PPA_DELEGATION: caller is not owner")

    def _load_grant(self, delegation_id: str) -> dict:
        if not _valid_id(delegation_id):
            raise gl.vm.UserError("PPA_DELEGATION: invalid delegation id")
        raw = self.grants.get(delegation_id)
        if not raw:
            raise gl.vm.UserError("PPA_DELEGATION: delegation not found")
        return json.loads(raw)

    def _status(self, record: dict, now: datetime) -> str:
        if record["revoked"]:
            return "REVOKED"
        if now >= _parse_time(record["expires_at"]):
            return "EXPIRED"
        return "ACTIVE"

    def _public_record(self, delegation_id: str, record: dict, now: datetime) -> dict:
        return {
            "delegation_id": delegation_id,
            "principal": record["principal"],
            "per_tx_limit": record["per_tx_limit"],
            "daily_limit": record["daily_limit"],
            "expires_at": record["expires_at"],
            "status": self._status(record, now),
        }

    @gl.public.write
    def delegate(
        self,
        delegation_id: str,
        principal: str,
        per_tx_limit: str,
        daily_limit: str,
        expires_at: str,
    ) -> typing.Any:
        self._assert_owner()
        if not _valid_id(delegation_id):
            raise gl.vm.UserError("PPA_DELEGATION: invalid delegation id")
        if self.grants.get(delegation_id):
            raise gl.vm.UserError("PPA_DELEGATION: duplicate delegation id")
        normalized_principal = _address(principal)
        if not _valid_limit(per_tx_limit) or not _valid_limit(daily_limit):
            raise gl.vm.UserError("PPA_DELEGATION: limits must be canonical uint256 strings")
        _parse_time(expires_at)

        record = {
            "principal": normalized_principal,
            "per_tx_limit": per_tx_limit,
            "daily_limit": daily_limit,
            "expires_at": expires_at,
            "revoked": False,
        }
        self.grants[delegation_id] = json.dumps(record, sort_keys=True)

        ids = json.loads(self.meta.get("grant_ids") or "[]")
        ids.append(delegation_id)
        self.meta["grant_ids"] = json.dumps(ids, separators=(",", ":"))
        return "DELEGATED"

    @gl.public.write
    def revoke_delegation(self, delegation_id: str) -> typing.Any:
        self._assert_owner()
        record = self._load_grant(delegation_id)
        if record["revoked"]:
            raise gl.vm.UserError("PPA_DELEGATION: delegation already revoked")
        record["revoked"] = True
        self.grants[delegation_id] = json.dumps(record, sort_keys=True)
        return "REVOKED"

    @gl.public.view
    def get_delegation(self, delegation_id: str) -> typing.Any:
        record = self._load_grant(delegation_id)
        return self._public_record(delegation_id, record, _now())

    @gl.public.view
    def get_effective_limits(self, principal: str) -> typing.Any:
        normalized_principal = _address(principal)
        now = _now()
        ids = json.loads(self.meta.get("grant_ids") or "[]")
        active_ids = []
        per_tx_values = []
        daily_values = []
        for delegation_id in ids:
            record = json.loads(self.grants[delegation_id])
            if (
                record["principal"] == normalized_principal
                and self._status(record, now) == "ACTIVE"
            ):
                active_ids.append(delegation_id)
                per_tx_values.append(int(record["per_tx_limit"]))
                daily_values.append(int(record["daily_limit"]))

        if not active_ids:
            return {"status": "INACTIVE", "principal": normalized_principal}
        active_ids.sort()
        return {
            "status": "ACTIVE",
            "principal": normalized_principal,
            "per_tx_limit": str(min(per_tx_values)),
            "daily_limit": str(min(daily_values)),
            "grant_ids": active_ids,
        }
