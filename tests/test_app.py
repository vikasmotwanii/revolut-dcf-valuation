"""Exercise the Streamlit app, scenario controls and model recalculation."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestApp(unittest.TestCase):
    def test_dashboard_and_scenario_controls(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "£14.55bn")
        self.assertEqual(app.metric[1].value, "£31.82bn")
        self.assertEqual(len(app.get("vega_lite_chart")), 4)
        self.assertEqual(len(app.tabs), 3)
        app.radio[0].set_value("Bear").run()
        self.assertFalse(app.exception)
        self.assertNotEqual(app.metric[0].value, "£14.55bn")
        before = app.metric[0].value
        app.slider[3].set_value(18.0).run()
        self.assertFalse(app.exception)
        self.assertNotEqual(app.metric[0].value, before)
        app.radio[0].set_value("Bull").run()
        self.assertFalse(app.exception)
        self.assertGreater(float(app.metric[0].value.replace("£", "").replace("bn", "")), 14.55)


if __name__ == "__main__":
    unittest.main()
