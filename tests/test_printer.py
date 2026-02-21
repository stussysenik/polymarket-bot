import unittest

from kalshi_demo.printer import render_json, render_pprint


class PrinterTests(unittest.TestCase):
    def test_render_json_pretty_is_multiline_and_sorted(self) -> None:
        out = render_json({"b": 2, "a": 1}, pretty=True, sort_keys=True)
        self.assertIn("\n", out)
        self.assertTrue(out.strip().startswith("{"))
        self.assertLess(out.find('"a"'), out.find('"b"'))

    def test_render_json_compact_is_single_line(self) -> None:
        out = render_json({"b": 2, "a": 1}, pretty=False, sort_keys=True)
        self.assertNotIn("\n", out)
        self.assertEqual(out, '{"a":1,"b":2}')

    def test_render_pprint_is_deterministic(self) -> None:
        payload = {"z": [3, 2, 1], "a": {"k": "v"}}
        out1 = render_pprint(payload)
        out2 = render_pprint(payload)
        self.assertEqual(out1, out2)
        self.assertIn("'a'", out1)
        self.assertIn("'z'", out1)


if __name__ == "__main__":
    unittest.main()
