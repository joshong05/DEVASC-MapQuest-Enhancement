import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from routing_service import Location, Route, RouteStep
from saved_routes import SavedRoutes, SavedRouteError


class SavedRoutesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'routes.json'
        self.store = SavedRoutes(self.path)
        self.origin = Location('Manila', 14.6, 120.98)
        self.destination = Location('Quezon City', 14.65, 121.05)
        self.route = Route(10000, 1200000, (RouteStep('Turn right', 10000),), ())

    def save(self, unit='kilometers'):
        return self.store.save(self.origin, self.destination, 'car', unit, self.route)

    def test_missing_file_is_empty(self):
        self.assertEqual(self.store.list(), [])

    def test_save_and_reopen_persists_summary_and_settings(self):
        record = self.save()
        reopened = SavedRoutes(self.path).list()[0]
        self.assertEqual(record, reopened)
        self.assertIn('10.0 kilometers', reopened['summary'])
        self.assertIn('Turn right', reopened['summary'])
        self.assertEqual(SavedRoutes.endpoints(reopened), (self.origin, self.destination))
        self.assertEqual(reopened['vehicle'], 'car')

    def test_miles_summary(self):
        self.assertIn('6.2 miles', self.save('miles')['summary'])

    def test_multiple_routes_unique_and_newest_first(self):
        first, second = self.save(), self.save()
        self.assertNotEqual(first['id'], second['id'])
        self.assertEqual(self.store.list(), [second, first])

    def test_delete_only_selected_route(self):
        first, second = self.save(), self.save()
        self.store.delete(first['id'])
        self.assertEqual(SavedRoutes(self.path).list(), [second])

    def test_unknown_delete_preserves_file(self):
        self.save()
        original = self.path.read_bytes()
        with self.assertRaises(SavedRouteError):
            self.store.delete('missing')
        self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_json_preserved(self):
        self.path.write_text('{bad json', encoding='utf-8')
        with self.assertRaises(SavedRouteError):
            self.save()
        self.assertEqual(self.path.read_text(), '{bad json')

    def test_invalid_coordinates_rejected(self):
        record = self.save()
        record['origin']['lat'] = 999
        self.path.write_text(json.dumps([record]))
        with self.assertRaises(SavedRouteError):
            self.store.list()

    def test_invalid_unit_rejected(self):
        with self.assertRaises(SavedRouteError):
            self.save('unknown')
        self.assertFalse(self.path.exists())

    def test_failed_atomic_write_preserves_old_data(self):
        original = self.save()
        with patch('saved_routes.os.replace', side_effect=OSError('blocked')):
            with self.assertRaises(SavedRouteError):
                self.save()
        self.assertEqual(self.store.list(), [original])
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
