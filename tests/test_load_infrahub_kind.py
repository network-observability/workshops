from __future__ import annotations

import importlib
from types import ModuleType
from unittest.mock import MagicMock

import pytest

PLUGINS = ["autocon5_workshop", "packt_workshop"]


@pytest.fixture(params=PLUGINS)
def load(request: pytest.FixtureRequest) -> ModuleType:
    return importlib.import_module(f"{request.param}.load")


def _client(existing: list) -> MagicMock:
    client = MagicMock()
    client.filters.return_value = existing
    return client


def test_create_passes_kind_in_data(load: ModuleType) -> None:
    client = _client([])
    load._upsert_device(client, "srl1", {"asn": 65101, "kind": "nokia_srlinux"})

    _, kwargs = client.create.call_args
    assert kwargs["kind"] == "WorkshopDevice"
    assert kwargs["data"]["kind"] == "nokia_srlinux"


def test_create_omits_kind_when_absent(load: ModuleType) -> None:
    client = _client([])
    load._upsert_device(client, "srl2", {"asn": 65102})

    _, kwargs = client.create.call_args
    assert kwargs["kind"] == "WorkshopDevice"
    assert "kind" not in kwargs["data"]


def test_update_sets_kind(load: ModuleType) -> None:
    device = MagicMock()
    device.kind.value = "old"
    load._upsert_device(_client([device]), "srl1", {"asn": 65101, "kind": "nokia_srlinux"})

    assert device.kind.value == "nokia_srlinux"


def test_update_leaves_kind_when_absent(load: ModuleType) -> None:
    device = MagicMock()
    device.kind.value = "old"
    load._upsert_device(_client([device]), "srl2", {"asn": 65102})

    assert device.kind.value == "old"
