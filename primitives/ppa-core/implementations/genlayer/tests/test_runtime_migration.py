from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
CORE = ROOT / "primitives/ppa-core/implementations/genlayer/ppa_core.py"
ADAPTER = ROOT / "primitives/ppa-receipt-adapter/implementations/genlayer/ppa_receipt_adapter.py"
V04_HEADER = (
    "# v0.4.0\n"
    '# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }'
)


def _assert_v04_runtime_api(path: Path, *, adapter: bool) -> None:
    source = path.read_text()
    assert source.startswith(V04_HEADER), "contract must pin the Task 1 GenVM v0.4 runner"
    assert "import genlayer as gl" in source
    assert "from genlayer.types import *" in source
    assert "from genlayer.storage import " in source
    assert "gl.contract.Contract" in source
    assert "gl.message.datetime" in source
    assert "from genlayer import *" not in source
    assert "gl.get_contract_at" not in source
    assert 'emit(on="accepted")' not in source
    assert "gl.vm.UserError" in source
    if adapter:
        assert "@gl.storage.allow" in source
        assert "gl.contract.get_at" in source
        assert 'emit(on="decided")' in source


def test_core_uses_v04_runner_api():
    _assert_v04_runtime_api(CORE, adapter=False)


def test_adapter_uses_v04_runner_api():
    _assert_v04_runtime_api(ADAPTER, adapter=True)
