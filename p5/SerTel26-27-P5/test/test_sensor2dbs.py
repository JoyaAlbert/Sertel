"""Pruebas del puente sin depender del dispositivo ni modificar MySQL."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

import mysql.connector
import urllib3

path = Path(__file__).resolve().parents[1] / 'iroom' / 'sensor2dbs.py'
spec = importlib.util.spec_from_file_location('sensor2dbs', path)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


class BridgeTests(unittest.TestCase):
    def setUp(self):
        bridge.last_value[:] = [None] * 8
        bridge.cursor = Mock()
        bridge.http = Mock()
        bridge.http.request.return_value = SimpleNamespace(status=200, data=b'{}')
        self.output = patch('builtins.print')
        self.output.start()
        self.addCleanup(self.output.stop)

    def reading(self, value):
        bridge.http.request.return_value = SimpleNamespace(
            status=200, data=json.dumps({'motion': value}).encode()
        )

    def test_first_zero_is_saved_and_same_value_is_not_duplicated(self):
        self.reading(0)
        bridge.updateSensor(4)
        bridge.updateSensor(4)
        bridge.cursor.execute.assert_called_once_with(
            'INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', ('motion', 0)
        )
        self.assertEqual(bridge.last_value[4], 0)
        self.reading(1)
        bridge.updateSensor(4)
        self.assertEqual(bridge.last_value[4], 1)
        self.assertEqual(bridge.cursor.execute.call_count, 2)

    def test_bad_responses_do_not_insert_false_measurements(self):
        for response in [
            SimpleNamespace(status=503, data=b'{}'),
            SimpleNamespace(status=200, data=b'invalid json'),
            SimpleNamespace(status=200, data=b'{}'),
        ]:
            with self.subTest(response=response):
                bridge.http.request.return_value = response
                bridge.updateSensor(4)
                bridge.cursor.execute.assert_not_called()
                self.assertIsNone(bridge.last_value[4])

    def test_network_failure_can_be_retried(self):
        bridge.http.request.side_effect = urllib3.exceptions.HTTPError('timeout')
        bridge.updateSensor(4)
        bridge.cursor.execute.assert_not_called()
        bridge.http.request.side_effect = None
        self.reading(1)
        bridge.updateSensor(4)
        self.assertEqual(bridge.last_value[4], 1)

    def test_failed_insert_does_not_update_cache(self):
        self.reading(1)
        bridge.cursor.execute.side_effect = mysql.connector.Error('insert failed')
        bridge.updateSensor(4)
        self.assertIsNone(bridge.last_value[4])
        bridge.cursor.execute.side_effect = None
        bridge.updateSensor(4)
        self.assertEqual(bridge.last_value[4], 1)

    def test_all_colors_sent_once_and_changes_detected(self):
        with patch.object(bridge, 'latestValue', side_effect=[74, 69, 63] * 2 + [75, 69, 63]):
            bridge.controlLightColor()
            bridge.controlLightColor()
            bridge.controlLightColor()
        self.assertEqual(bridge.http.request.call_args_list, [
            call('PUT', bridge.server + 'red/74'),
            call('PUT', bridge.server + 'green/69'),
            call('PUT', bridge.server + 'blue/63'),
            call('PUT', bridge.server + 'red/75'),
        ])

    def test_failed_put_is_retried_without_blocking_other_colors(self):
        bridge.http.request.side_effect = [
            SimpleNamespace(status=503), SimpleNamespace(status=200),
            SimpleNamespace(status=200), SimpleNamespace(status=200),
        ]
        with patch.object(bridge, 'latestValue', side_effect=[74, 69, 63] * 2):
            bridge.controlLightColor()
            self.assertIsNone(bridge.last_value[5])
            self.assertEqual(bridge.last_value[6:], [69, 63])
            bridge.controlLightColor()
        self.assertEqual(bridge.last_value[5:], [74, 69, 63])
        self.assertEqual(bridge.http.request.call_count, 4)

    def test_missing_and_invalid_colors_are_not_sent(self):
        with patch.object(bridge, 'latestValue', side_effect=[None, -1, 256]):
            bridge.controlLightColor()
        bridge.http.request.assert_not_called()

    def test_restart_preserves_readings_and_existing_colors(self):
        with patch.object(bridge, 'latestValue', side_effect=[20, 40, 30, 10, 0, 74, 69, 63]):
            bridge.initializeValues()
        bridge.cursor.execute.assert_not_called()
        self.assertEqual(bridge.last_value[:5], [20, 40, 30, 10, 0])
        self.assertEqual(bridge.last_value[5:], [None] * 3)

    def test_empty_database_initializes_only_missing_colors(self):
        with patch.object(bridge, 'latestValue', return_value=None):
            bridge.initializeValues()
        self.assertEqual(bridge.cursor.execute.call_args_list, [
            call('INSERT INTO sensors(nombre, valor) VALUES (%s, %s)', (color, 20))
            for color in bridge.colors
        ])
        self.assertEqual(bridge.last_value, [None] * 8)


if __name__ == '__main__':
    unittest.main()
