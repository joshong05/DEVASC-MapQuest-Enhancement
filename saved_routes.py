"""Local saved route summaries. No credentials or live API requests are stored."""
import json
import math
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from routing_service import Location, format_trip

DEFAULT_FILE = Path.home() / '.quatro-kantos' / 'saved_routes.json'


class SavedRouteError(Exception):
    """Storage or validation error suitable for display in the GUI."""


def _location(value):
    if not isinstance(value, dict) or not isinstance(value.get('name'), str) or not value['name'].strip():
        raise SavedRouteError('Invalid saved location.')
    for key, limit in [('lat', 90), ('lng', 180)]:
        number = value.get(key)
        if isinstance(number, bool) or not isinstance(number, (int, float)) or not math.isfinite(number) or abs(number) > limit:
            raise SavedRouteError('Invalid saved coordinates.')
    return Location(value['name'], value['lat'], value['lng'])


def _validate(record):
    if not isinstance(record, dict) or any(not isinstance(record.get(k), str) or not record[k].strip() for k in ('id', 'saved_at', 'summary')):
        raise SavedRouteError('Invalid saved route record.')
    if record.get('vehicle') not in ('car', 'bike', 'foot') or record.get('unit') not in ('miles', 'kilometers'):
        raise SavedRouteError('Invalid saved route settings.')
    _location(record.get('origin'))
    _location(record.get('destination'))
    return record


class SavedRoutes:
    def __init__(self, path=DEFAULT_FILE):
        self.path = Path(path)

    def list(self):
        try:
            with self.path.open(encoding='utf-8') as f:
                records = json.load(f)
        except FileNotFoundError:
            return []
        except (OSError, ValueError) as exc:
            raise SavedRouteError('Could not read saved routes. The original file was not changed.') from exc
        if not isinstance(records, list):
            raise SavedRouteError('Invalid saved routes file.')
        result = [_validate(record) for record in records]
        if len({record['id'] for record in result}) != len(result):
            raise SavedRouteError('Duplicate saved route IDs.')
        return result

    def _write(self, records):
        temp = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.path.parent, delete=False) as f:
                temp = Path(f.name)
                json.dump(records, f, indent=2, ensure_ascii=False, allow_nan=False)
                f.write('\n')
            os.replace(temp, self.path)
        except (OSError, ValueError) as exc:
            raise SavedRouteError('Could not save changes to saved routes.') from exc
        finally:
            if temp is not None and temp.exists():
                try:
                    temp.unlink()
                except OSError:
                    pass

    def save(self, origin, destination, vehicle, unit, route):
        records = self.list()
        record = _validate({'id': uuid4().hex, 'saved_at': datetime.now(timezone.utc).isoformat(),
                            'origin': vars(origin), 'destination': vars(destination),
                            'vehicle': vehicle, 'unit': unit,
                            'summary': format_trip(origin, destination, vehicle, unit, route)})
        self._write([record, *records])
        return record

    def delete(self, route_id):
        records = self.list()
        remaining = [record for record in records if record['id'] != route_id]
        if len(remaining) == len(records):
            raise SavedRouteError('Saved route was not found.')
        self._write(remaining)

    @staticmethod
    def endpoints(record):
        _validate(record)
        return _location(record['origin']), _location(record['destination'])
