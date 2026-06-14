import io
import json
import unittest

from titanoboa.boalogs import TitanoboaLogs


class BoaLogsTests(unittest.TestCase):
    def test_pretty_log_accepts_data_and_fields(self) -> None:
        stream = io.StringIO()
        logs = TitanoboaLogs(stream=stream, level="trace", use_color=False)

        logs.info("hello", {"sample": 1}, user="ana")

        output = stream.getvalue()
        self.assertIn("INFO", output)
        self.assertIn("hello", output)
        self.assertIn('"sample": 1', output)
        self.assertIn("user='ana'", output)

    def test_level_filter_suppresses_lower_levels(self) -> None:
        stream = io.StringIO()
        logs = TitanoboaLogs(stream=stream, level="warning", use_color=False)

        logs.debug("hidden")
        logs.info("also hidden")
        logs.warning("visible")

        output = stream.getvalue()
        self.assertNotIn("hidden", output)
        self.assertIn("visible", output)

    def test_json_style_outputs_structured_payload(self) -> None:
        stream = io.StringIO()
        logs = TitanoboaLogs(stream=stream, level="trace", style="json")

        logs.error("failed", {"id": 7}, path="/health")

        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["level"], "error")
        self.assertEqual(payload["message"], "failed")
        self.assertEqual(payload["data"], [{"id": 7}])
        self.assertEqual(payload["context"], {"path": "/health"})

    def test_bind_adds_default_context(self) -> None:
        stream = io.StringIO()
        logs = TitanoboaLogs(stream=stream, level="info", use_color=False).bind(
            request_id="abc"
        )

        logs.info("bound")

        self.assertIn("request_id='abc'", stream.getvalue())


if __name__ == "__main__":
    unittest.main()
