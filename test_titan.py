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

    def test_builtin_types_literals_constructors_and_index_updates(self):
        source = (
            'text = str(42)\n'
            'integer = int("12")\n'
            'decimal = float("2.5")\n'
            'imaginary = 2 + 3j\n'
            'complex_value = complex(4, 5)\n'
            'items = [1, 2, 3]\n'
            'items[1] = 8\n'
            'pair = (4, 5)\n'
            'made_list = list(pair)\n'
            'made_tuple = tuple(items)\n'
            'numbers = range(2, 8, 2)\n'
            'record = {"name": "Ada", "scores": [10, 20]}\n'
            'record["scores"][0] = 99\n'
            'tags = {1, 2, 2}\n'
            'made_dict = dict([("answer", 42)])\n'
            'made_set = set([1, 1, 2])\n'
            'fixed = frozenset([3, 4])\n'
            'truth = bool(1)\n'
            'nothing = None\n'
            'kind = type(nothing)\n'
            'types = (type(text), type(integer), type(decimal), type(imaginary), '
            'type(items), type(pair), type(numbers), type(record), type(tags), '
            'type(fixed), type(truth), kind)\n'
            'empty_text = str()\n'
            'zero = int()\n'
            'zero_decimal = float()\n'
            'zero_complex = complex()\n'
            'print(text, integer, decimal, imaginary)\n'
        )
        _, environment, _, output = run_program(source)
        self.assertEqual(environment["text"], "42")
        self.assertEqual(environment["integer"], 12)
        self.assertEqual(environment["decimal"], 2.5)
        self.assertEqual(environment["imaginary"], complex(2, 3))
        self.assertEqual(environment["complex_value"], complex(4, 5))
        self.assertEqual(environment["items"], [1, 8, 3])
        self.assertEqual(environment["pair"], (4, 5))
        self.assertEqual(environment["made_list"], [4, 5])
        self.assertEqual(environment["made_tuple"], (1, 8, 3))
        self.assertEqual(environment["numbers"], range(2, 8, 2))
        self.assertEqual(environment["numbers"][1], 4)
        self.assertEqual(environment["record"], {"name": "Ada", "scores": [99, 20]})
        self.assertEqual(environment["tags"], {1, 2})
        self.assertEqual(environment["made_dict"], {"answer": 42})
        self.assertEqual(environment["made_set"], {1, 2})
        self.assertEqual(environment["fixed"], frozenset({3, 4}))
        self.assertIs(environment["truth"], True)
        self.assertIsNone(environment["nothing"])
        self.assertEqual(environment["kind"], "NoneType")
        self.assertEqual(
            environment["types"],
            (
                "str", "int", "float", "complex", "list", "tuple",
                "range", "dict", "set", "frozenset", "bool", "NoneType",
            ),
        )
        self.assertEqual(environment["empty_text"], "")
        self.assertEqual(environment["zero"], 0)
        self.assertEqual(environment["zero_decimal"], 0.0)
        self.assertEqual(environment["zero_complex"], 0j)
        self.assertEqual(output, ["42 12 2.5 (2+3j)"])

    def test_collections_reject_immutable_index_updates_and_unhashable_keys(self):
        with self.assertRaisesRegex(TitanRuntimeError, "indexed assignment requires a list or dictionary"):
            run_program('pair = (1, 2)\npair[0] = 3')
        with self.assertRaisesRegex(TitanRuntimeError, "Dictionary keys must be hashable"):
            run_program('bad = {[1]: "value"}')

    def test_collection_size_limit_is_applied_before_repetition(self):
        with self.assertRaisesRegex(TitanRuntimeError, "collections are limited"):
            run_program('items = [0] * 1000000000')


if __name__ == "__main__":
    unittest.main()
