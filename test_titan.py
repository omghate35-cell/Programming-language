import unittest

from titan import TitanRuntimeError, TitanSyntaxError, run_program


class TitanProgramTests(unittest.TestCase):
    def test_operator_precedence_and_variables(self):
        _, environment, _, _ = run_program("x = 3 + 5 * (10 - 2)")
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
        _, environment, _, _ = run_program(source)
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

    def test_unary_operator_and_nested_conditional(self):
        _, environment, _, _ = run_program(
            "x = -(3 + 2)\n"
            "if (2 > 1) {\n"
            "    result = x + 10\n"
            "} else {\n"
            "    result = 0\n"
            "}"
        )
        self.assertEqual(environment, {"x": -5, "result": 5})

    def test_division_by_zero_has_source_location(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Division by zero.*line 1"):
            run_program("answer = 10 / (5 - 5)")

    def test_math_builtin_functions(self):
        source = (
            "a = abs(-12)\n"
            "b = min(4, 9, 2)\n"
            "c = max(4, 9, 2)\n"
            "d = sqrt(16)\n"
            "e = pow(3, 4)\n"
            "f = round(3.6)\n"
        )
        _, environment, _, _ = run_program(source)
        self.assertEqual(environment, {"a": 12, "b": 2, "c": 9, "d": 4.0, "e": 81, "f": 4})

    def test_math_functions_reject_invalid_arguments(self):
        with self.assertRaisesRegex(TitanRuntimeError, "square root of a negative number"):
            run_program("answer = sqrt(-1)")

    def test_strings_print_concatenation_and_helpers(self):
        source = (
            'name = "Titan"\n'
            'greeting = "Hello, " + name\n'
            'size = len(greeting)\n'
            'upper_name = upper(name)\n'
            'lower_name = lower("TITAN")\n'
            'print(greeting)\n'
        )
        _, environment, _, output = run_program(source)
        self.assertEqual(environment["greeting"], "Hello, Titan")
        self.assertEqual(environment["size"], 12)
        self.assertEqual(environment["upper_name"], "TITAN")
        self.assertEqual(environment["lower_name"], "titan")
        self.assertEqual(output, ["Hello, Titan"])


if __name__ == "__main__":
    unittest.main()
