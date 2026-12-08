# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

import json
import typing
from datetime import datetime, timezone

import genlayer as gl
from genlayer.storage import TreeMap
from genlayer.types import *

def _now_iso() -> str:
    now = gl.message.datetime
    if isinstance(now, datetime):
        if now.tzinfo is None or now.utcoffset() is None:
            now = now.replace(tzinfo=timezone.utc)
        return now.astimezone(timezone.utc).isoformat()
    return str(now)

def _ts(iso: str) -> int:
    txt = iso.strip().replace('Z', '+00:00')
    return int(datetime.fromisoformat(txt).timestamp())

def _valid_addr(a):
    return isinstance(a, str) and a.startswith('0x') and (len(a) == 42)

def _valid_id(i):
    return isinstance(i, str) and 0 < len(i) <= 64


@gl.storage.allow
class _OriginStatus:
    status: str
    reason: str

    def __init__(self, status: str, reason: str) -> None:
        self.status = status
        self.reason = reason


class PPAReceiptAdapter(gl.contract.Contract):
    core: str
    meta: TreeMap[str, str]
    adjudicators: TreeMap[str, str]
    receipts: TreeMap[str, str]
    proposals: TreeMap[str, str]

    RECEIPT_FIELDS = ('decision_id', 'source_contract', 'authority_fingerprint', 'question_hash', 'evidence_hash', 'decision_status', 'equivalence_mode', 'policy_version', 'created_at', 'expires_at')
    TERMINAL = ('ACCEPTED', 'REJECTED', 'UNDETERMINED')
    EQ_MODES = ('comparative', 'non_comparative', 'custom', 'strict')
    ADJ_FIELDS = ('source_contract', 'authority_fingerprint', 'policy_version', 'created_at', 'expires_at')

    def __init__(self) -> None:
        pass

    @gl.public.write
    def initialize(self, owner: str, core_address: str) -> typing.Any:
        if self.meta.get('owner'):
            raise gl.vm.UserError('PPA Adapter: already initialized')
        self.meta['owner'] = self._norm(owner)
        self.core = core_address
        return {'status': 'INITIALIZED', 'core': core_address}

    def _norm(self, a):
        return (a or '').lower().removeprefix('0x')

    def _sender(self):
        return gl.message.sender_address.as_hex.lower().removeprefix('0x')

    def _assert_owner(self):
        if self._sender() != self._norm(self.meta.get('owner')):
            raise gl.vm.UserError('PPA Adapter: caller is not owner')

    @gl.public.write
    def register_adjudicator(self, adjudicator_json: str) -> typing.Any:
        self._assert_owner()
        data = json.loads(adjudicator_json)
        if not isinstance(data, dict) or set(data.keys()) != set(self.ADJ_FIELDS):
            raise gl.vm.UserError('PPA Adapter: adjudicator schema violation')
        for k in self.ADJ_FIELDS:
            if not isinstance(data[k], str) or not data[k].strip():
                raise gl.vm.UserError('PPA Adapter: adjudicator field invalid')
        if not _valid_addr(data['source_contract']):
            raise gl.vm.UserError('PPA Adapter: invalid adjudicator address')
        src = self._norm(data['source_contract'])
        if self.adjudicators.get(src):
            raise gl.vm.UserError('PPA Adapter: adjudicator already registered')
        if _ts(data['expires_at']) <= _ts(data['created_at']):
            raise gl.vm.UserError('PPA Adapter: expiry must follow creation')
        rec = dict(data)
        rec['source_contract'] = src
        rec['status'] = 'ACTIVE'
        self.adjudicators[src] = json.dumps(rec)
        return {'status': 'REGISTERED', 'source_contract': src}

    @gl.public.write
    def revoke_adjudicator(self, source_contract: str) -> typing.Any:
        self._assert_owner()
        src = self._norm(source_contract)
        raw = self.adjudicators.get(src)
        if not raw:
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_SOURCE_NOT_REGISTERED'}
        rec = json.loads(raw)
        rec['status'] = 'REVOKED'
        self.adjudicators[src] = json.dumps(rec)
        return {'status': 'REVOKED', 'source_contract': src}

    @gl.public.view
    def get_adjudicator(self, source_contract: str) -> typing.Any:
        raw = self.adjudicators.get(self._norm(source_contract))
        if not raw:
            raise gl.vm.UserError('PPA Adapter: adjudicator not registered')
        return json.loads(raw)

    def _origin_status(self, data):
        src = self._norm(self._sender())
        raw = self.adjudicators.get(src)
        if not raw:
            return _OriginStatus('UNREGISTERED', 'REJECTED_SOURCE_NOT_REGISTERED')
        adj = json.loads(raw)
        if adj.get('status') != 'ACTIVE':
            return _OriginStatus('REVOKED', 'REJECTED_SOURCE_NOT_REGISTERED')
        if _ts(_now_iso()) >= _ts(adj['expires_at']):
            return _OriginStatus('EXPIRED', 'REJECTED_EXPIRED')
        if self._norm(data['source_contract']) != src:
            return _OriginStatus('MISMATCH', 'REJECTED_SOURCE_NOT_REGISTERED')
        if self._norm(data['authority_fingerprint']) != self._norm(adj['authority_fingerprint']):
            return _OriginStatus('AUTHORITY_MISMATCH', 'REJECTED_SOURCE_FINGERPRINT_MISMATCH')
        return _OriginStatus('BOUND', '')

    @gl.public.write
    def submit_decision_receipt(self, receipt_json: str) -> typing.Any:
        data = json.loads(receipt_json)
        if not isinstance(data, dict) or set(data.keys()) != set(self.RECEIPT_FIELDS):
            raise gl.vm.UserError('PPA Adapter: receipt schema violation')
        for k in self.RECEIPT_FIELDS:
            if not isinstance(data[k], str) or not data[k].strip():
                raise gl.vm.UserError('PPA Adapter: receipt field invalid')
        if data['decision_status'] not in self.TERMINAL:
            raise gl.vm.UserError('PPA Adapter: invalid decision_status')
        if data['equivalence_mode'] not in self.EQ_MODES:
            raise gl.vm.UserError('PPA Adapter: invalid equivalence_mode')
        if _ts(data['expires_at']) <= _ts(data['created_at']):
            raise gl.vm.UserError('PPA Adapter: expiry must follow creation')
        did = data['decision_id']
        if not _valid_id(did):
            raise gl.vm.UserError('PPA Adapter: invalid decision_id')
        if self.receipts.get(did):
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_PROPOSAL_REPLAY', 'decision_id': did}
        expired = _ts(_now_iso()) >= _ts(data['expires_at'])
        origin = self._origin_status(data)
        ostatus, oreason = origin.status, origin.reason
        rec = dict(data)
        rec['recorded'] = _now_iso()
        rec['origin_status'] = ostatus
        actionable = (data['decision_status'] == 'ACCEPTED') and (not expired) and (not oreason)
        rec['actionability'] = 'ACTIONABLE' if actionable else 'NON_ACTIONABLE'
        if oreason:
            rec['fail_reason'] = oreason
        elif data['decision_status'] == 'UNDETERMINED':
            rec['fail_reason'] = 'REJECTED_UNDETERMINED'
        elif expired:
            rec['fail_reason'] = 'REJECTED_EXPIRED'
        elif not actionable:
            rec['fail_reason'] = 'REJECTED_PROPOSAL_REPLAY'
        self.receipts[did] = json.dumps(rec)
        return {'decision_id': did, 'decision_status': data['decision_status'],
                'actionability': rec['actionability'], 'origin_status': ostatus,
                'reason_code': rec.get('fail_reason', '')}

    @gl.public.view
    def get_receipt(self, decision_id: str) -> typing.Any:
        raw = self.receipts.get(decision_id)
        if not raw:
            raise gl.vm.UserError('PPA Adapter: receipt not found')
        return json.loads(raw)

    @gl.public.write
    def admit_proposal(self, proposal_json: str) -> typing.Any:
        data = json.loads(proposal_json)
        for k in ('proposal_id', 'decision_id', 'account_id', 'payment_id', 'to', 'amount', 'policy_version'):
            if not isinstance(data.get(k), str) or not data[k].strip():
                raise gl.vm.UserError('PPA Adapter: proposal field invalid')
        pid = data['proposal_id']
        if not _valid_id(pid) or self.proposals.get(pid):
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_PROPOSAL_REPLAY', 'proposal_id': pid}
        raw = self.receipts.get(data['decision_id'])
        if not raw:
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_SOURCE_NOT_REGISTERED', 'proposal_id': pid}
        r = json.loads(raw)
        if r.get('actionability') != 'ACTIONABLE':
            return {'status': 'REJECTED', 'reason_code': r.get('fail_reason', 'REJECTED_SOURCE_NOT_REGISTERED'), 'proposal_id': pid}
        if not data['amount'].isdigit() or int(data['amount']) <= 0:
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_AMOUNT', 'proposal_id': pid}
        if not _valid_addr(data['to']):
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_RECIPIENT', 'proposal_id': pid}
        if data['policy_version'] != r['policy_version']:
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_POLICY', 'proposal_id': pid}
        prop = dict(data)
        prop['status'] = 'ADMITTED'
        prop['evidence_hash'] = r['evidence_hash']
        prop['expires_at'] = r['expires_at']
        prop['created'] = _now_iso()
        self.proposals[pid] = json.dumps(prop)
        return {'status': 'ADMITTED', 'proposal_id': pid, 'decision_id': data['decision_id']}

    @gl.public.view
    def get_proposal(self, proposal_id: str) -> typing.Any:
        raw = self.proposals.get(proposal_id)
        if not raw:
            raise gl.vm.UserError('PPA Adapter: proposal not found')
        return json.loads(raw)

    @gl.public.write
    def dispatch_proposal(self, proposal_id: str) -> typing.Any:
        raw = self.proposals.get(proposal_id)
        if not raw:
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_PROPOSAL_REPLAY', 'proposal_id': proposal_id}
        prop = json.loads(raw)
        if prop.get('status') == 'DISPATCHED':
            return {'status': 'REJECTED', 'reason_code': 'REJECTED_PROPOSAL_REPLAY', 'proposal_id': proposal_id}
        prop['status'] = 'DISPATCHED'
        prop['dispatched'] = _now_iso()
        self.proposals[proposal_id] = json.dumps(prop)
        core = gl.contract.get_at(Address(self.core))
        core.emit(on="decided").execute_proposal(json.dumps({
            'proposal_id': prop['proposal_id'],
            'decision_id': prop['decision_id'],
            'payment_id': prop['payment_id'],
            'account_id': prop['account_id'],
            'to': prop['to'],
            'amount': prop['amount'],
            'policy_version': prop['policy_version'],
            'evidence_hash': prop['evidence_hash'],
            'expires_at': prop['expires_at'],
        }))
        return {'status': 'DISPATCHED', 'proposal_id': proposal_id,
                'note': 'Core executes asynchronously; outcome is recorded in Core consequences'}
