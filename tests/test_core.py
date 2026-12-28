"""The plugins that return source units refuse a core whose ingest would not convert them."""

from __future__ import annotations

import importlib
import sys

import pytest
from open_geo_service.shared import units


@pytest.mark.parametrize("module", ["cams", "era5_land_daily_stats", "modis_lst", "modis_lst_monthly"])
def test_a_core_that_does_not_convert_units_is_refused(monkeypatch: pytest.MonkeyPatch, module: str) -> None:
    name = f"open_geo_service_plugins.rasters.{module}"
    for loaded in [m for m in sys.modules if m.startswith("open_geo_service_plugins")]:
        monkeypatch.delitem(sys.modules, loaded)
    monkeypatch.delattr(units, "convert_to_declared")

    with pytest.raises(ImportError, match="upgrade open-geo-service"):
        importlib.import_module(name)
