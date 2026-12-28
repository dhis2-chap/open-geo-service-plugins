"""What these plugins need from the Open Geo Service that runs them."""

try:
    from open_geo_service.shared.units import convert_to_declared as convert_to_declared
except ImportError as exc:
    raise ImportError(
        "this plugin returns values in the source's units, which this version of Open Geo Service would store "
        "under the template's units without converting them; upgrade open-geo-service to a version whose ingest "
        "converts units (dhis2/open-geo-service#729)"
    ) from exc
