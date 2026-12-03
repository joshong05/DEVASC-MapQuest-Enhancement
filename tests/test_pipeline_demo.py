import unittest

class TestPipelineDemo(unittest.TestCase):
    def test_intentional_failure(self):
        self.assertTrue(False, "Intentional CI/CD failure demonstration")
