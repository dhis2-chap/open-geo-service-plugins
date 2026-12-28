"""Tests for the CAMS plugin, with the Atmosphere Data Store replaced by synthetic hours."""

from __future__ import annotations

from datetime import date
from typing import Any

import numpy as np
import pytest
import xarray as xr
from open_geo_service.shared.cf import convert_to_template_units

from open_geo_service_plugins.rasters import cams

BBOX = [30.0, -3.0, 31.5, -1.5]


@pytest.mark.parametrize(
    ("variable", "template_units", "source", "source_units", "stored"),
    [
        ("pm10", "ug m-3", 2e-8, "kg m-3", 20.0),
        ("pm2p5", "ug m-3", 1e-8, "kg m-3", 10.0),
        ("duaod550", "1", 0.3, "1", 0.3),
    ],
)
def test_a_day_is_returned_in_the_source_units_the_ingest_converts(
    monkeypatch: pytest.MonkeyPatch,
    variable: str,
    template_units: str,
    source: float,
    source_units: str,
    stored: float,
) -> None:
    def retrieve(self: Any, collection: str, first: date, last: date, bbox: Any) -> xr.Dataset:
        x, y = cams._target_axes(bbox)
        t = np.arange(np.datetime64(first, "ns"), np.datetime64(last, "ns"), np.timedelta64(3, "h"))
        values = np.full((t.size, y.size, x.size), source)
        return xr.Dataset({variable: (("t", "y", "x"), values)}, coords={"t": t, "y": y, "x": x})

    monkeypatch.setattr(cams, "_collection_end", lambda collection: date(2024, 12, 31))
    monkeypatch.setattr(cams.CAMSDailyMeanPlugin, "_retrieve", retrieve)

    ds = cams.CAMSDailyMeanPlugin(variable=variable).fetch_period("2024-07-10", BBOX)

    assert ds[variable].attrs["units"] == source_units
    np.testing.assert_allclose(ds[variable].values, source, rtol=1e-5)
    template = {"id": "cams", "variable": variable, "units": template_units}
    np.testing.assert_allclose(convert_to_template_units(ds, template)[variable].values, stored, rtol=1e-5)
