import unittest
from unittest.mock import Mock
from redis.exceptions import ConnectionError
from src.app import create_app


class CounterTests(unittest.TestCase):
    def setUp(self):
        self.redis = Mock()
        self.redis.get.return_value = None
        self.redis.incr.return_value = 1
        self.client = create_app(self.redis).test_client()

    def test_root(self):
        self.assertEqual(self.client.get('/').status_code, 200)

    def test_health_does_not_write(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.redis.incr.assert_not_called()

    def test_empty_count(self):
        self.assertEqual(self.client.get('/visits').json, {'visits': 0})

    def test_increment(self):
        self.assertEqual(self.client.post('/visits').json, {'visits': 1})
        self.redis.incr.assert_called_once()

    def test_outage_is_sanitized(self):
        for operation in (self.redis.ping, self.redis.get, self.redis.incr):
            operation.side_effect = ConnectionError('private-internal-detail')
        for response in (self.client.get('/health'), self.client.get('/visits'), self.client.post('/visits')):
            self.assertEqual(response.status_code, 503)
            self.assertNotIn(b'private-internal-detail', response.data)

    def test_recovery(self):
        self.redis.ping.side_effect = [ConnectionError('down'), True]
        self.assertEqual(self.client.get('/health').status_code, 503)
        self.assertEqual(self.client.get('/health').status_code, 200)


if __name__ == '__main__':
    unittest.main()
