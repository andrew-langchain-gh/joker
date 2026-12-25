import unittest

from greetings import goodbye


class TestGoodbye(unittest.TestCase):
    def test_normal_name(self):
        self.assertEqual(goodbye("Alice"), "Goodbye, Alice!")

    def test_empty_string(self):
        self.assertEqual(goodbye(""), "Goodbye, !")


if __name__ == "__main__":
    unittest.main()
