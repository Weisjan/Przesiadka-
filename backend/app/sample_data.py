"""Small fictional timetable and walking estimates for the offline demo."""

from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

from .gtfs.importer import import_feed
from .gtfs.transfer_search import LINKS
from .walking import store

SKM = {
    "stops.txt": "stop_id,stop_name,stop_lat,stop_lon\n"
                 "sample-start,GDAŃSK WRZESZCZ,54.38,18.61\n"
                 "7500,GDAŃSK GŁÓWNY,54.35,18.64\n",
    "routes.txt": "route_id,route_short_name,route_type\nrail,SKM,2\n",
    "trips.txt": "route_id,service_id,trip_id,trip_headsign\nrail,sample,train,Gdańsk Główny\n",
    "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,stop_sequence\n"
                      "train,17:02:00,17:02:00,sample-start,1\n"
                      "train,17:09:00,17:10:00,7500,2\n",
}
ZTM = {
    "stops.txt": "stop_id,stop_name,stop_lat,stop_lon\n"
                 "2001,Dworzec Główny 01,54.351,18.641\n"
                 "2135,Dworzec PKS 01,54.352,18.642\n"
                 "2136,Dworzec PKS 02,54.353,18.642\n"
                 "1021,Dworzec Główny 08,54.354,18.643\n"
                 "sample-end,Strzyża PKM 01,54.39,18.59\n",
    "routes.txt": "route_id,route_short_name,route_type\ntram,6,0\nbackup,9,0\n",
    "trips.txt": "route_id,service_id,trip_id,trip_headsign\n"
                 "tram,sample,first,Strzyża PKM\nbackup,sample,later,Strzyża PKM\n",
    "stop_times.txt": "trip_id,arrival_time,departure_time,stop_id,stop_sequence\n"
                      "first,17:15:00,17:15:00,2001,1\n"
                      "first,17:36:00,17:36:00,sample-end,2\n"
                      "later,17:17:00,17:17:00,2001,1\n"
                      "later,17:38:00,17:38:00,sample-end,2\n",
}


def build_sample(directory: Path) -> tuple[Path, Path]:
    transit, walking = directory / "transit.db", directory / "walking.db"
    documentation = "https://github.com/Weisjan/Przesiadka-#offline-sample-demo"
    for operator, tables in (("skm", SKM), ("ztm", ZTM)):
        archive = directory / f"{operator}.zip"
        with ZipFile(archive, "w") as bundle:
            bundle.writestr("agency.txt", "agency_name,agency_url,agency_timezone\n"
                            "Przesiadka+ demo,https://example.invalid,Europe/Warsaw\n")
            bundle.writestr("calendar_dates.txt", "service_id,date,exception_type\n"
                            "sample,20261113,1\nsample,20261114,1\n")
            for name, data in tables.items():
                bundle.writestr(name, data)
        import_feed(operator, archive, transit, {
            "name": f"Przesiadka+ · demo {operator.upper()}",
            "attribution": f"Przesiadka+ · fikcyjny rozkład {operator.upper()}",
            "documentation_url": documentation,
            "feed_url": None, "terms_url": None, "license": None,
        })
    for link in LINKS.values():
        start, end = link.arrival_stop_id, link.departure_stop_id
        store.save_result(walking, start, end, store.stop_pair(transit, start, end),
                          {"status": "available", "walking_seconds": 180, "distance_m": 200},
                          now=datetime(2026, 11, 12, tzinfo=timezone.utc), synthetic=True)
    return transit, walking
