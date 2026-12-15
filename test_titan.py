import unittest

from titan import TitanIndentationError, TitanRuntimeError, TitanSyntaxError, run_program


class TitanProgramTests(unittest.TestCase):
    def test_operator_precedence_and_variables(self):
        _, environment, _, _ = run_program("x = 3 + 5 * (10 - 2)")
        self.assertEqual(environment, {"x": 43})

    def test_for_loop_and_conditional(self):
        source = """
total = 0
for i in range(1, 6):
    total = total + i
if total == 15:
    badge = 1
else:
    badge = 0
"""
        _, environment, _, _ = run_program(source)
        self.assertEqual(environment["total"], 15)
        self.assertEqual(environment["badge"], 1)

    def test_undefined_variable_has_source_location(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Undefined variable 'missing'.*line 1"):
            run_program("answer = missing + 1")

    def test_missing_indented_block_is_an_indentation_error(self):
        with self.assertRaises(TitanIndentationError):
            run_program("if 1 < 2:\n")

    def test_inconsistent_indentation_has_source_location(self):
        with self.assertRaisesRegex(TitanIndentationError, "Unindent does not match.*line 3"):
            run_program("if True:\n    answer = 1\n  answer = 2")

    def test_unexpected_indentation_is_an_error(self):
        with self.assertRaisesRegex(TitanIndentationError, "Unexpected indentation"):
            run_program("answer = 1\n    other = 2")

    def test_tabs_are_rejected_for_indentation(self):
        with self.assertRaisesRegex(TitanIndentationError, "Tabs are not allowed"):
            run_program("if True:\n\tanswer = 1")

    def test_incorrect_block_indent_width_is_an_error(self):
        with self.assertRaisesRegex(TitanIndentationError, "exactly four spaces"):
            run_program("if True:\n     answer = 1")

    def test_block_header_requires_colon(self):
        with self.assertRaises(TitanSyntaxError):
            run_program("if True\n    answer = 1")

    def test_infinite_loop_stops_at_operation_limit(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Execution limit"):
            run_program("i = 1\nwhile i > 0:\n    i = i + 1", max_steps=30)

    def test_unary_operator_and_nested_conditional(self):
        _, environment, _, _ = run_program(
            "x = -(3 + 2)\n"
            "if 2 > 1:\n"
            "    result = x + 10\n"
            "else:\n"
            "    result = 0"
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

    def test_input_reads_strings_and_displays_prompt(self):
        source = (
            'name = input("What is your name? ")\n'
            'city = input()\n'
            'print("Hello, " + name)\n'
        )
        _, environment, _, output = run_program(source, input_values=["Ada", "London"])
        self.assertEqual(environment, {"name": "Ada", "city": "London"})
        self.assertEqual(output, ["What is your name? ", "Hello, Ada"])

    def test_input_can_be_converted_and_used_in_calculations(self):
        source = (
            'a = int(input("Enter height:"))\n'
            'b = int(input("Enter base:"))\n'
            "Area = 1/2*a*b\n"
            'print("Area of triangle is:", Area)'
        )
        _, environment, _, output = run_program(source, input_values=["6", "8"])
        self.assertEqual(environment, {"a": 6, "b": 8, "Area": 24.0})
        self.assertEqual(
            output,
            ["Enter height:", "Enter base:", "Area of triangle is: 24.0"],
        )

    def test_input_requires_values_and_accepts_at_most_one_prompt(self):
        with self.assertRaisesRegex(
            TitanRuntimeError,
            "No input available for input\\(\\); provide one input value for each input\\(\\) call.*line 1",
        ):
            run_program("name = input()")
        with self.assertRaisesRegex(TitanRuntimeError, "input\\(\\) takes at most 1 argument"):
            run_program('name = input("Name", "extra")', input_values=["Ada"])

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

    def test_collection_iteration_slicing_membership_and_methods(self):
        source = (
            "values = [1, 2, 3, 4, 5]\n"
            "values.append(6)\n"
            "values.extend([7, 8])\n"
            "middle = values[1:5:2]\n"
            "values[1:3] = [20, 30]\n"
            "has_twenty = 20 in values\n"
            "has_missing = 99 in values\n"
            "total = 0\n"
            "for value in values:\n"
            "    total = total + value\n"
            "    \n"
            "last = values.pop()\n"
            "values.remove(30)\n"
            "tags = {\"stack\"}\n"
            "tags.add(\"queue\")\n"
            "tags.remove(\"stack\")\n"
            "record = {\"name\": \"Ada\"}\n"
            "record.update({\"active\": True})\n"
            "name = record.get(\"name\")\n"
            "name_is_key = \"name\" in record\n"
            "removed_name = record.pop(\"name\")\n"
            "missing_value = record.get(\"missing\", 7)\n"
        )
        _, environment, _, _ = run_program(source)
        self.assertEqual(environment["middle"], [2, 4])
        self.assertEqual(environment["values"], [1, 20, 4, 5, 6, 7])
        self.assertEqual(environment["total"], 81)
        self.assertTrue(environment["has_twenty"])
        self.assertFalse(environment["has_missing"])
        self.assertEqual(environment["last"], 8)
        self.assertEqual(environment["tags"], {"queue"})
        self.assertEqual(environment["record"], {"active": True})
        self.assertEqual(environment["name"], "Ada")
        self.assertTrue(environment["name_is_key"])
        self.assertEqual(environment["removed_name"], "Ada")
        self.assertEqual(environment["missing_value"], 7)

    def test_user_functions_return_values_and_keep_local_variables(self):
        source = (
            "base = 10\n"
            "def factorial(n):\n"
            "    if n <= 1:\n"
            "        return 1\n"
            "    product = n * factorial(n - 1)\n"
            "    return product\n"
            "result = factorial(6)\n"
            "def add_base(value):\n"
            "    local = value + base\n"
            "    return local\n"
            "with_base = add_base(5)\n"
            "def no_result():\n"
            "    temporary = 1\n"
            "no_result_value = no_result()\n"
        )
        _, environment, _, _ = run_program(source)
        self.assertEqual(
            environment,
            {"base": 10, "result": 720, "with_base": 15, "no_result_value": None},
        )

    def test_for_in_loop_iterates_over_a_snapshot(self):
        _, environment, _, _ = run_program(
            "values = [2, 3, 4]\n"
            "sum = 0\n"
            "for value in values:\n"
            "    sum = sum + value\n"
            "\n"
            "growing = [1]\n"
            "for value in growing:\n"
            "    growing.append(value + 1)\n"
            ""
        )
        self.assertEqual(environment["sum"], 9)
        self.assertEqual(environment["growing"], [1, 2])

    def test_parenthesized_counter_loop_accepts_colon_suite(self):
        _, environment, _, _ = run_program(
            "total = 0\n"
            "for (i = 1; i <= 3; i = i + 1):\n"
            "    total = total + i\n"
        )
        self.assertEqual(environment["total"], 6)

    def test_return_outside_function_is_a_runtime_error(self):
        with self.assertRaisesRegex(TitanRuntimeError, "return can only be used inside a function"):
            run_program("return 1")

    def test_function_recursion_is_bounded(self):
        source = "def recurse():\n    return recurse()\nanswer = recurse()"
        with self.assertRaisesRegex(TitanRuntimeError, "Function call depth limit"):
            run_program(source)

    def test_foreach_loop_counts_toward_execution_limit(self):
        with self.assertRaisesRegex(TitanRuntimeError, "Execution limit"):
            run_program("for item in range(100):\n    item = item\n", max_steps=20)


if __name__ == "__main__":
    unittest.main()
