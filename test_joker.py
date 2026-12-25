import unittest

from joker import hello


class HelloTest(unittest.TestCase):
    def test_hello_returns_hello(self):
        self.assertEqual(hello(), "hello")


if __name__ == "__main__":
    unittest.main()
