import unittest

from titan import TitanRuntimeError, TitanSyntaxError, run_program


class TitanProgramTests(unittest.TestCase):
    def test_operator_precedence_and_variables(self):
        _, environment, _ = run_program("x = 3 + 5 * (10 - 2)")
        self.assertEqual(environment, {"x": 43})

    def test_for_loop_and_conditional(self):
        source = """
total = 0
for (i = 1; i <= 5; i = i + 1) {
    total = total + i
}
if (total == 15) {
    badge = 1
} else {
    badge = 0
}
"""
        _, environment, _ = run_program(source)
        self.assertEqual(environment["total"], 15)
        self.assertEqual(environment["badge"], 1)

    def test_undefined_variable_has_source_location(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Undefined variable 'missing'.*line 1"):
            run_program("answer = missing + 1")

    def test_unclosed_block_is_a_syntax_error(self):
        with self.assertRaises(TitanSyntaxError):
            run_program("if (1 < 2) { result = 1")

    def test_infinite_loop_stops_at_operation_limit(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Execution limit"):
            run_program("i = 1\nwhile (i > 0) { i = i + 1 }", max_steps=30)


if __name__ == "__main__":
    unittest.main()
