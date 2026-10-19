import pytest

from scripts.prepare_container_benchmark import validate_compose


def config(**overrides):
    return {"services": {"test": {"image": "example:1.2.3", **overrides}}}


def test_local_ports_and_scoped_readonly_mount(tmp_path):
    validate_compose(config(ports=[{"host_ip": "127.0.0.1"}], volumes=[{
        "type": "bind", "source": str(tmp_path), "target": "/config", "read_only": True}]), [tmp_path])


@pytest.mark.parametrize("overrides", [
    {"ports": [{"host_ip": "0.0.0.0"}]}, {"privileged": True},
    {"network_mode": "host"}, {"image": "example:latest"},
])
def test_unsafe_options_rejected(tmp_path, overrides):
    with pytest.raises(ValueError):
        validate_compose(config(**overrides), [tmp_path])


def test_broad_mount_rejected(tmp_path):
    with pytest.raises(ValueError, match="outside"):
        validate_compose(config(volumes=[{"type": "bind", "source": "/", "target": "/hostfs",
                                         "read_only": True}]), [tmp_path])


def test_nonexistent_mount_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        validate_compose(config(volumes=[{"type": "bind", "source": str(tmp_path / "missing"),
                                         "target": "/data", "read_only": True}]), [tmp_path])


def test_unexpected_writable_mount_rejected(tmp_path):
    with pytest.raises(ValueError, match="writable"):
        validate_compose(config(volumes=[{"type": "bind", "source": str(tmp_path),
                                         "target": "/config"}]), [tmp_path])
