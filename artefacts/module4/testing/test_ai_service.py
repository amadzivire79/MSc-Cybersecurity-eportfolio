import unittest
from unittest.mock import Mock


class ThreatDetectionService:
    def __init__(self, model):
        self.model = model

    def analyse(self, data):
        if not data:
            raise ValueError("Input cannot be empty")

        score = self.model.predict(data)

        if not 0 <= score <= 1:
            raise ValueError("Invalid risk score")

        return "High Risk" if score >= 0.8 else "Low Risk"


class TestThreatDetection(unittest.TestCase):

    def setUp(self):
        self.model = Mock(spec=["predict"])
        self.service = ThreatDetectionService(self.model)

    def test_high_risk(self):
        self.model.predict.return_value = 0.95
        result = self.service.analyse("Network traffic")

        self.assertEqual(result, "High Risk")
        self.model.predict.assert_called_once_with(
            "Network traffic"
        )

    def test_low_risk(self):
        self.model.predict.return_value = 0.20
        self.assertEqual(
            self.service.analyse("Normal traffic"),
            "Low Risk"
        )

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            self.service.analyse("")

        self.model.predict.assert_not_called()

    def test_boundary_value(self):
        self.model.predict.return_value = 0.8
        self.assertEqual(
            self.service.analyse("Boundary traffic"),
            "High Risk"
        )

    def test_invalid_prediction(self):
        self.model.predict.return_value = 1.5

        with self.assertRaises(ValueError):
            self.service.analyse("Network traffic")


unittest.main(argv=[""], exit=False, verbosity=2)