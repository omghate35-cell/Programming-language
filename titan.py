"""Lexer, parser, and bounded interpreter for the Titan teaching language."""

from __future__ import annotations

import re
import math
import ast
import itertools
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union


@dataclass(frozen=True)
class Token:
    kind: str
    value: Union[str, int, float, complex]
    line: int
    column: int


class TitanError(Exception):
    def __init__(self, message: str, line: int, column: int) -> None:
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"{message} (line {line}, column {column})")


class TitanSyntaxError(TitanError):
    """A source-level syntax error."""


class TitanIndentationError(TitanSyntaxError):
    """An inconsistent or unexpected indentation error."""

    def __init__(self, message: str, line: int, column: int) -> None:
        super().__init__(f"IndentationError: {message}", line, column)


class TitanRuntimeError(TitanError):
    """An error raised while evaluating a valid Titan program."""


_TOKEN_RE = re.compile(
    r"(?P<SPACE>[ \t\r\n]+)"
    r"|(?P<STRING>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<COMMENT>\#[^\r\n]*)"
    r"|(?P<NUMBER>\d+(?:\.\d+)?j?)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<COMPARE>==|<=|>=|<|>)"
    r"|(?P<OP>[+\-*/])"
    r"|(?P<ASSIGN>=)"
    r"|(?P<LPAREN>\()|(?P<RPAREN>\))"
    r"|(?P<LBRACE>\{)|(?P<RBRACE>\})"
    r"|(?P<LBRACKET>\[)|(?P<RBRACKET>\])"
    r"|(?P<COMMA>,)"
    r"|(?P<COLON>:)"
    r"|(?P<DOT>\.)"
    r"|(?P<SEMI>;)"
    r"|(?P<MISMATCH>.)"
)
_KEYWORDS = {
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "for": "FOR",
    "def": "DEF",
    "return": "RETURN",
    "in": "IN",
    "True": "TRUE",
    "False": "FALSE",
    "None": "NONE",
}


def tokenize(source: str) -> List[Token]:
    tokens: List[Token] = []
    indent_stack = [0]
    bracket_depth = 0
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.rstrip("\r")
        indentation = len(line) - len(line.lstrip(" \t"))
        prefix = line[:indentation]
        content = line[indentation:]
        if not content or content.startswith("#"):
            continue
        if "\t" in prefix:
            raise TitanIndentationError("Tabs are not allowed for indentation; use spaces", line_number, 1)

        if bracket_depth == 0:
            if indentation > indent_stack[-1]:
                if indentation != indent_stack[-1] + 4:
                    raise TitanIndentationError(
                        "A new block must be indented by exactly four spaces",
                        line_number,
                        indent_stack[-1] + 1,
                    )
                indent_stack.append(indentation)
                tokens.append(Token("INDENT", indentation, line_number, 1))
            elif indentation < indent_stack[-1]:
                while len(indent_stack) > 1 and indentation < indent_stack[-1]:
                    indent_stack.pop()
                    tokens.append(Token("DEDENT", indentation, line_number, indentation + 1))
                if indentation != indent_stack[-1]:
                    raise TitanIndentationError(
                        "Unindent does not match any outer indentation level",
                        line_number,
                        indentation + 1,
                    )

        line_has_code = False
        for match in _TOKEN_RE.finditer(content):
            kind = match.lastgroup
            value = match.group()
            token_line = line_number
            token_column = indentation + match.start() + 1

            if kind == "MISMATCH":
                raise TitanSyntaxError(f"Unexpected character {value!r}", token_line, token_column)
            if kind in ("SPACE", "COMMENT"):
                continue
            if kind == "IDENT" and value in _KEYWORDS:
                kind = _KEYWORDS[value]
            elif kind == "NUMBER":
                if value.endswith("j"):
                    value = complex(value[:-1] + "j")
                else:
                    value = float(value) if "." in value else int(value)
            elif kind == "STRING":
                value = ast.literal_eval(value)
            tokens.append(Token(kind or "", value, token_line, token_column))
            line_has_code = True
            if kind in ("LPAREN", "LBRACKET", "LBRACE"):
                bracket_depth += 1
            elif kind in ("RPAREN", "RBRACKET", "RBRACE"):
                bracket_depth -= 1

        if line_has_code and bracket_depth == 0:
            tokens.append(Token("NEWLINE", "\n", line_number, len(line) + 1))

    eof_line = len(source.splitlines()) + 1
    tokens.append(Token("NEWLINE", "\n", eof_line, 1))
    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(Token("DEDENT", 0, eof_line, 1))
    tokens.append(Token("EOF", "", eof_line, 1))
    return tokens


@dataclass
class Number:
    value: Union[int, float, complex, bool, None]
    token: Token


@dataclass
class String:
    value: str
    token: Token


@dataclass
class SequenceLiteral:
    elements: List[object]
    sequence_type: str
    token: Token


@dataclass
class MappingLiteral:
    entries: List[Tuple[object, object]]
    token: Token


@dataclass
class SetLiteral:
    elements: List[object]
    token: Token


@dataclass
class Variable:
    name: str
    token: Token


@dataclass
class FunctionCall:
    name: str
    arguments: List[object]
    token: Token


@dataclass
class Index:
    value: object
    key: object
    token: Token


@dataclass
class Slice:
    start: Optional[object]
    stop: Optional[object]
    step: Optional[object]
    token: Token


@dataclass
class MethodCall:
    receiver: object
    name: str
    arguments: List[object]
    token: Token


@dataclass
class Unary:
    operator: str
    operand: object
    token: Token


@dataclass
class Binary:
    left: object
    operator: str
    right: object
    token: Token


@dataclass
class Comparison:
    left: object
    operator: str
    right: object
    token: Token


@dataclass
class Assignment:
    target: object
    expression: object
    token: Token


@dataclass
class ExpressionStatement:
    expression: object
    token: Token


@dataclass
class Block:
    statements: List[object]
    token: Token


@dataclass
class IfStatement:
    condition: object
    then_branch: object
    else_branch: Optional[object]
    token: Token


@dataclass
class WhileStatement:
    condition: object
    body: object
    token: Token


@dataclass
class ForStatement:
    initializer: Assignment
    condition: object
    step: Assignment
    body: object
    token: Token


@dataclass
class ForEachStatement:
    name: str
    iterable: object
    body: object
    token: Token


@dataclass
class FunctionDefinition:
    name: str
    parameters: List[str]
    body: Block
    token: Token


@dataclass
class ReturnStatement:
    expression: object
    token: Token


class _ReturnSignal(Exception):
    def __init__(self, value: object) -> None:
        self.value = value


class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def peek(self) -> Token:
        return self.tokens[self.position]

    def accept(self, kind: str) -> Optional[Token]:
        if self.peek().kind == kind:
            token = self.peek()
            self.position += 1
            return token
        return None

    def expect(self, kind: str) -> Token:
        token = self.peek()
        if token.kind != kind:
            expected = "end of input" if kind == "EOF" else kind.lower()
            actual = "end of input" if token.kind == "EOF" else repr(token.value)
            raise TitanSyntaxError(f"Expected {expected}, found {actual}", token.line, token.column)
        self.position += 1
        return token

    def parse(self) -> Block:
        statements: List[object] = []
        start = self.peek()
        while self.peek().kind not in ("EOF",):
            if self.accept("NEWLINE"):
                continue
            if self.peek().kind in ("INDENT", "DEDENT"):
                token = self.peek()
                raise TitanIndentationError("Unexpected indentation", token.line, token.column)
            statements.append(self.statement())
        return Block(statements, start)

    def statement(self) -> object:
        token = self.peek()
        if token.kind == "IF":
            statement = self.if_statement()
        elif token.kind == "WHILE":
            statement = self.while_statement()
        elif token.kind == "FOR":
            statement = self.for_statement()
        elif token.kind == "DEF":
            statement = self.function_definition()
        elif token.kind == "RETURN":
            return_token = self.expect("RETURN")
            expression = (
                Number(None, return_token)
                if self.peek().kind in ("NEWLINE", "DEDENT", "EOF")
                else self.expression()
            )
            statement = ReturnStatement(expression, return_token)
            self.line_end()
        elif token.kind == "INDENT":
            raise TitanIndentationError("Unexpected indentation", token.line, token.column)
        elif token.kind == "DEDENT":
            raise TitanIndentationError("Unexpected dedent", token.line, token.column)
        elif token.kind == "IDENT":
            statement = self.identifier_statement()
        else:
            raise TitanSyntaxError(
                f"Expected a statement, found {token.value!r}",
                token.line,
                token.column,
            )
        return statement

    def identifier_statement(self) -> object:
        token = self.peek()
        start = self.position
        self.position += 1
        target = self.postfix(Variable(str(token.value), token), token)
        if isinstance(target, (Variable, Index)) and self.accept("ASSIGN"):
            statement = Assignment(target, self.expression(), token)
            self.line_end()
            return statement

        self.position = start
        if self.tokens[self.position + 1].kind in ("LPAREN", "DOT", "LBRACKET"):
            statement = ExpressionStatement(self.expression(), token)
            self.line_end()
            return statement
        statement = self.assignment()
        self.line_end()
        return statement

    def line_end(self) -> None:
        self.accept("SEMI")
        if not self.accept("NEWLINE") and self.peek().kind not in ("DEDENT", "EOF"):
            token = self.peek()
            raise TitanSyntaxError("Expected the end of the line", token.line, token.column)

    def suite(self) -> Block:
        self.expect("COLON")
        self.expect("NEWLINE")
        opening = self.accept("INDENT")
        if opening is None:
            token = self.peek()
            raise TitanIndentationError("Expected an indented block after ':'", token.line, token.column)
        statements: List[object] = []
        while self.peek().kind not in ("DEDENT", "EOF"):
            if self.accept("NEWLINE"):
                continue
            statements.append(self.statement())
        if self.peek().kind == "EOF":
            token = self.peek()
            raise TitanIndentationError("Expected an indented block to end before end of input", token.line, token.column)
        self.expect("DEDENT")
        if not statements:
            raise TitanIndentationError("A block cannot be empty", opening.line, opening.column)
        return Block(statements, opening)

    def if_statement(self) -> IfStatement:
        token = self.expect("IF")
        condition = self.expression()
        then_branch = self.suite()
        else_branch = None
        if self.accept("ELSE"):
            else_branch = self.suite()
        return IfStatement(condition, then_branch, else_branch, token)

    def while_statement(self) -> WhileStatement:
        token = self.expect("WHILE")
        condition = self.expression()
        return WhileStatement(condition, self.suite(), token)

    def for_statement(self) -> Union[ForStatement, ForEachStatement]:
        token = self.expect("FOR")
        parenthesized = self.accept("LPAREN") is not None
        if self.peek().kind == "IDENT" and self.position + 1 < len(self.tokens) and self.tokens[self.position + 1].kind == "IN":
            name = self.expect("IDENT")
            self.expect("IN")
            iterable = self.expression()
            if parenthesized:
                self.expect("RPAREN")
            return ForEachStatement(str(name.value), iterable, self.suite(), token)
        if not parenthesized:
            found = self.peek()
            raise TitanSyntaxError("Expected 'for name in collection:'", found.line, found.column)
        initializer = self.assignment()
        self.expect("SEMI")
        condition = self.expression()
        self.expect("SEMI")
        step = self.assignment()
        self.expect("RPAREN")
        return ForStatement(initializer, condition, step, self.suite(), token)

    def function_definition(self) -> FunctionDefinition:
        token = self.expect("DEF")
        name = self.expect("IDENT")
        self.expect("LPAREN")
        parameters: List[str] = []
        if self.peek().kind != "RPAREN":
            parameters.append(str(self.expect("IDENT").value))
            while self.accept("COMMA"):
                parameters.append(str(self.expect("IDENT").value))
        self.expect("RPAREN")
        body = self.suite()
        return FunctionDefinition(str(name.value), parameters, body, token)

    def assignment(self) -> Assignment:
        name = self.expect("IDENT")
        target = self.postfix(Variable(str(name.value), name), name)
        if not isinstance(target, (Variable, Index)):
            raise TitanSyntaxError("Invalid assignment target", name.line, name.column)
        self.expect("ASSIGN")
        return Assignment(target, self.expression(), name)

    def expression(self) -> object:
        left = self.additive()
        if self.peek().kind in ("COMPARE", "IN"):
            operator = self.expect(self.peek().kind)
            return Comparison(left, str(operator.value), self.additive(), operator)
        return left

    def additive(self) -> object:
        node = self.multiplicative()
        while self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            operator = self.expect("OP")
            node = Binary(node, str(operator.value), self.multiplicative(), operator)
        return node

    def multiplicative(self) -> object:
        node = self.unary()
        while self.peek().kind == "OP" and self.peek().value in ("*", "/"):
            operator = self.expect("OP")
            node = Binary(node, str(operator.value), self.unary(), operator)
        return node

    def unary(self) -> object:
        if self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            operator = self.expect("OP")
            return Unary(str(operator.value), self.unary(), operator)
        return self.factor()

    def factor(self) -> object:
        token = self.peek()
        if token.kind == "NUMBER":
            self.position += 1
            return Number(token.value, token)
        if token.kind == "STRING":
            self.position += 1
            return String(str(token.value), token)
        if token.kind in ("TRUE", "FALSE", "NONE"):
            self.position += 1
            value = {"TRUE": True, "FALSE": False, "NONE": None}[token.kind]
            return Number(value, token)
        if token.kind == "LBRACKET":
            self.position += 1
            elements = self.expression_list("RBRACKET")
            return SequenceLiteral(elements, "list", token)
        if token.kind == "LBRACE":
            self.position += 1
            if self.accept("RBRACE"):
                return MappingLiteral([], token)
            first = self.expression()
            if self.accept("COLON"):
                entries = [(first, self.expression())]
                while self.accept("COMMA"):
                    if self.peek().kind == "RBRACE":
                        break
                    key = self.expression()
                    self.expect("COLON")
                    entries.append((key, self.expression()))
                self.expect("RBRACE")
                return MappingLiteral(entries, token)
            elements = [first]
            while self.accept("COMMA"):
                if self.peek().kind == "RBRACE":
                    break
                elements.append(self.expression())
            self.expect("RBRACE")
            return SetLiteral(elements, token)
        if token.kind == "IDENT":
            self.position += 1
            if self.accept("LPAREN"):
                arguments = self.call_arguments()
                return self.postfix(FunctionCall(str(token.value), arguments, token), token)
            return self.postfix(Variable(str(token.value), token), token)
        if self.accept("LPAREN"):
            if self.accept("RPAREN"):
                return SequenceLiteral([], "tuple", token)
            node = self.expression()
            if self.accept("COMMA"):
                elements = [node]
                while self.peek().kind != "RPAREN":
                    elements.append(self.expression())
                    if not self.accept("COMMA"):
                        break
                self.expect("RPAREN")
                return self.postfix(SequenceLiteral(elements, "tuple", token), token)
            self.expect("RPAREN")
            return self.postfix(node, token)
        actual = "end of input" if token.kind == "EOF" else repr(token.value)
        raise TitanSyntaxError(
            f"Expected a value or parenthesized expression; found {actual}",
            token.line,
            token.column,
        )

    def expression_list(self, closing: str) -> List[object]:
        elements: List[object] = []
        if self.accept(closing):
            return elements
        elements.append(self.expression())
        while self.accept("COMMA"):
            if self.peek().kind == closing:
                break
            elements.append(self.expression())
        self.expect(closing)
        return elements

    def postfix(self, node: object, token: Token) -> object:
        while True:
            if self.accept("LBRACKET"):
                start = None if self.peek().kind in ("COLON", "RBRACKET") else self.expression()
                if self.accept("COLON"):
                    stop = None if self.peek().kind in ("COLON", "RBRACKET") else self.expression()
                    step = None
                    if self.accept("COLON"):
                        step = None if self.peek().kind == "RBRACKET" else self.expression()
                    key: object = Slice(start, stop, step, token)
                else:
                    if start is None:
                        found = self.peek()
                        raise TitanSyntaxError("An index cannot be empty", found.line, found.column)
                    key = start
                self.expect("RBRACKET")
                node = Index(node, key, token)
            elif self.accept("DOT"):
                name = self.expect("IDENT")
                self.expect("LPAREN")
                node = MethodCall(node, str(name.value), self.call_arguments(), token)
            else:
                return node

    def call_arguments(self) -> List[object]:
        arguments: List[object] = []
        if self.peek().kind != "RPAREN":
            arguments.append(self.expression())
            while self.accept("COMMA"):
                if self.peek().kind == "RPAREN":
                    break
                arguments.append(self.expression())
        self.expect("RPAREN")
        return arguments
        return node


def _location(node: object) -> Tuple[int, int]:
    token = getattr(node, "token")
    return token.line, token.column


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float, complex)) and not isinstance(value, bool)


_MAX_COLLECTION_SIZE = 10000


def _type_name(value: object) -> str:
    if value is None:
        return "NoneType"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, complex):
        return "complex"
    if isinstance(value, str):
        return "str"
    if isinstance(value, list):
        return "list"
    if isinstance(value, tuple):
        return "tuple"
    if isinstance(value, range):
        return "range"
    if isinstance(value, dict):
        return "dict"
    if isinstance(value, set):
        return "set"
    if isinstance(value, frozenset):
        return "frozenset"
    raise TypeError("unsupported value type")


def _bounded_values(value: object) -> List[object]:
    try:
        iterator = iter(value)  # type: ignore[arg-type]
    except TypeError as error:
        raise TypeError("value is not iterable") from error
    values = list(itertools.islice(iterator, _MAX_COLLECTION_SIZE + 1))
    if len(values) > _MAX_COLLECTION_SIZE:
        raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
    return values


def execute(
    program: Block,
    max_steps: int = 10000,
    input_values: Optional[Iterable[str]] = None,
) -> Tuple[Dict[str, object], int, List[str]]:
    environment: Dict[str, object] = {}
    scopes: List[Dict[str, object]] = [environment]
    functions: Dict[str, FunctionDefinition] = {}
    call_depth = [0]
    steps = [0]
    output: List[str] = []
    inputs = iter(input_values) if input_values is not None else iter(())

    def tick(node: object) -> None:
        steps[0] += 1
        if steps[0] > max_steps:
            line, column = _location(node)
            raise TitanRuntimeError(
                f"Execution limit of {max_steps} operations reached", line, column
            )

    def enforce_collection_limit(size: int, node: object) -> None:
        if size > _MAX_COLLECTION_SIZE:
            line, column = _location(node)
            raise TitanRuntimeError(
                f"collections are limited to {_MAX_COLLECTION_SIZE} items", line, column
            )

    def evaluate_key(key_node: object) -> object:
        if isinstance(key_node, Slice):
            return slice(
                evaluate(key_node.start) if key_node.start is not None else None,
                evaluate(key_node.stop) if key_node.stop is not None else None,
                evaluate(key_node.step) if key_node.step is not None else None,
            )
        return evaluate(key_node)

    def evaluate(node: object) -> object:
        tick(node)
        if isinstance(node, Number):
            return node.value
        if isinstance(node, String):
            return node.value
        if isinstance(node, SequenceLiteral):
            enforce_collection_limit(len(node.elements), node)
            values = [evaluate(element) for element in node.elements]
            return values if node.sequence_type == "list" else tuple(values)
        if isinstance(node, MappingLiteral):
            enforce_collection_limit(len(node.entries), node)
            result: Dict[object, object] = {}
            try:
                for key_node, value_node in node.entries:
                    result[evaluate(key_node)] = evaluate(value_node)
            except TypeError as error:
                line, column = _location(node)
                raise TitanRuntimeError("Dictionary keys must be hashable", line, column) from error
            return result
        if isinstance(node, SetLiteral):
            enforce_collection_limit(len(node.elements), node)
            try:
                return {evaluate(element) for element in node.elements}
            except TypeError as error:
                line, column = _location(node)
                raise TitanRuntimeError("Set items must be hashable", line, column) from error
        if isinstance(node, Variable):
            if node.name in scopes[-1]:
                return scopes[-1][node.name]
            if len(scopes) > 1 and node.name in environment:
                return environment[node.name]
            line, column = _location(node)
            raise TitanRuntimeError(f"Undefined variable {node.name!r}", line, column)
        if isinstance(node, Index):
            value = evaluate(node.value)
            key = evaluate_key(node.key)
            try:
                return value[key]  # type: ignore[index]
            except (IndexError, KeyError, TypeError, ValueError) as error:
                line, column = _location(node)
                raise TitanRuntimeError(f"Invalid index: {error}", line, column) from error
        if isinstance(node, FunctionCall):
            arguments = [evaluate(argument) for argument in node.arguments]
            if node.name in functions:
                function = functions[node.name]
                if len(arguments) != len(function.parameters):
                    line, column = _location(node)
                    raise TitanRuntimeError(
                        f"Function {node.name!r} expects {len(function.parameters)} arguments, got {len(arguments)}",
                        line,
                        column,
                    )
                if call_depth[0] >= 100:
                    line, column = _location(node)
                    raise TitanRuntimeError("Function call depth limit of 100 reached", line, column)
                local_scope = dict(zip(function.parameters, arguments))
                scopes.append(local_scope)
                call_depth[0] += 1
                try:
                    run(function.body)
                except _ReturnSignal as returned:
                    return returned.value
                finally:
                    call_depth[0] -= 1
                    scopes.pop()
                return None
            if node.name == "input":
                if len(arguments) > 1:
                    line, column = _location(node)
                    raise TitanRuntimeError(
                        f"input() takes at most 1 argument, got {len(arguments)}",
                        line,
                        column,
                    )
                if arguments:
                    output.append(str(arguments[0]))
                try:
                    value = next(inputs)
                except StopIteration as error:
                    line, column = _location(node)
                    raise TitanRuntimeError(
                        "No input available for input(); provide one input value for each input() call",
                        line,
                        column,
                    ) from error
                if not isinstance(value, str):
                    line, column = _location(node)
                    raise TitanRuntimeError("input values must be strings", line, column)
                return value
            if node.name == "print":
                output.append(" ".join(str(argument) for argument in arguments))
                return ""
            if node.name == "type" and len(arguments) == 1:
                return _type_name(arguments[0])
            if node.name == "len" and len(arguments) == 1:
                try:
                    return len(arguments[0])  # type: ignore[arg-type]
                except (TypeError, OverflowError) as error:
                    line, column = _location(node)
                    raise TitanRuntimeError(f"len() failed: {error}", line, column) from error
            if node.name == "upper" and len(arguments) == 1 and isinstance(arguments[0], str):
                return arguments[0].upper()
            if node.name == "lower" and len(arguments) == 1 and isinstance(arguments[0], str):
                return arguments[0].lower()
            try:
                if node.name == "str" and len(arguments) <= 1:
                    return str(arguments[0]) if arguments else ""
                if node.name == "bool" and len(arguments) <= 1:
                    return bool(arguments[0]) if arguments else False
                if node.name == "int" and len(arguments) <= 1:
                    return int(arguments[0]) if arguments else 0
                if node.name == "float" and len(arguments) <= 1:
                    return float(arguments[0]) if arguments else 0.0
                if node.name == "complex" and len(arguments) <= 2:
                    return complex(*arguments)
                if node.name in ("list", "tuple", "set", "frozenset") and len(arguments) <= 1:
                    values = _bounded_values(arguments[0]) if arguments else []
                    if node.name == "list":
                        return values
                    if node.name == "tuple":
                        return tuple(values)
                    if node.name == "set":
                        return set(values)
                    return frozenset(values)
                if node.name == "dict" and len(arguments) <= 1:
                    if not arguments:
                        return {}
                    source = arguments[0]
                    if isinstance(source, dict):
                        return source.copy()
                    result = {}
                    for pair in _bounded_values(source):
                        pair_values = _bounded_values(pair)
                        if len(pair_values) != 2:
                            raise ValueError("dict() items must have exactly two values")
                        result[pair_values[0]] = pair_values[1]
                    return result
                if node.name == "range" and len(arguments) in (1, 2, 3):
                    if any(not isinstance(argument, int) or isinstance(argument, bool) for argument in arguments):
                        raise TypeError("range() arguments must be integers")
                    return range(*arguments)
            except (TypeError, ValueError, OverflowError) as error:
                line, column = _location(node)
                raise TitanRuntimeError(str(error), line, column) from error
            if any(not _is_number(argument) for argument in arguments):
                line, column = _location(node)
                raise TitanRuntimeError("Built-in functions need number arguments", line, column)

            try:
                if node.name == "abs" and len(arguments) == 1:
                    return abs(arguments[0])
                if node.name == "min" and len(arguments) >= 2:
                    return min(arguments)
                if node.name == "max" and len(arguments) >= 2:
                    return max(arguments)
                if node.name == "sqrt" and len(arguments) == 1:
                    if isinstance(arguments[0], complex):
                        return complex(arguments[0]) ** 0.5
                    if arguments[0] < 0:
                        raise ValueError("square root of a negative number")
                    return math.sqrt(arguments[0])
                if node.name == "pow" and len(arguments) == 2:
                    result = arguments[0] ** arguments[1]
                    if isinstance(result, complex):
                        raise ValueError("power produced a complex number")
                    return result
                if node.name == "round" and len(arguments) == 1:
                    return round(arguments[0])
            except (TypeError, ValueError, OverflowError) as error:
                line, column = _location(node)
                raise TitanRuntimeError(str(error), line, column) from error

            line, column = _location(node)
            raise TitanRuntimeError(f"Unknown or invalid function call {node.name!r}", line, column)
        if isinstance(node, MethodCall):
            receiver = evaluate(node.receiver)
            arguments = [evaluate(argument) for argument in node.arguments]
            try:
                if isinstance(receiver, list):
                    if node.name == "append" and len(arguments) == 1:
                        if len(receiver) >= _MAX_COLLECTION_SIZE:
                            raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
                        receiver.append(arguments[0])
                        return None
                    if node.name == "extend" and len(arguments) == 1:
                        values = _bounded_values(arguments[0])
                        if len(receiver) + len(values) > _MAX_COLLECTION_SIZE:
                            raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
                        receiver.extend(values)
                        return None
                    if node.name == "pop" and len(arguments) <= 1:
                        return receiver.pop(arguments[0]) if arguments else receiver.pop()
                    if node.name == "remove" and len(arguments) == 1:
                        receiver.remove(arguments[0])
                        return None
                elif isinstance(receiver, set):
                    if node.name == "add" and len(arguments) == 1:
                        if arguments[0] not in receiver and len(receiver) >= _MAX_COLLECTION_SIZE:
                            raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
                        receiver.add(arguments[0])
                        return None
                    if node.name in ("remove", "discard") and len(arguments) == 1:
                        if node.name == "remove":
                            receiver.remove(arguments[0])
                        else:
                            receiver.discard(arguments[0])
                        return None
                elif isinstance(receiver, dict):
                    if node.name == "get" and len(arguments) in (1, 2):
                        return receiver.get(arguments[0], arguments[1] if len(arguments) == 2 else None)
                    if node.name == "pop" and len(arguments) in (1, 2):
                        return receiver.pop(arguments[0], *arguments[1:])
                    if node.name == "update" and len(arguments) == 1:
                        source = arguments[0]
                        updates = source if isinstance(source, dict) else dict(_bounded_values(source))
                        if len(receiver.keys() | updates.keys()) > _MAX_COLLECTION_SIZE:
                            raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
                        receiver.update(updates)
                        return None
            except (IndexError, KeyError, TypeError, ValueError) as error:
                line, column = _location(node)
                raise TitanRuntimeError(f"Invalid {node.name}() call: {error}", line, column) from error
            line, column = _location(node)
            raise TitanRuntimeError(
                f"Unknown or invalid method {node.name!r} for {type(receiver).__name__}",
                line,
                column,
            )
        if isinstance(node, Unary):
            value = evaluate(node.operand)
            if not _is_number(value):
                line, column = _location(node)
                raise TitanRuntimeError("Unary operators need a number", line, column)
            return value if node.operator == "+" else -value
        if isinstance(node, Binary):
            left = evaluate(node.left)
            right = evaluate(node.right)
            if node.operator == "+" and isinstance(left, str) and isinstance(right, str):
                return left + right
            if node.operator == "+" and isinstance(left, list) and isinstance(right, list):
                enforce_collection_limit(len(left) + len(right), node)
                return left + right
            if node.operator == "+" and isinstance(left, tuple) and isinstance(right, tuple):
                enforce_collection_limit(len(left) + len(right), node)
                return left + right
            if node.operator == "*" and isinstance(left, (str, list, tuple)) and isinstance(right, int):
                result_size = len(left) * max(right, 0)
                if result_size > _MAX_COLLECTION_SIZE:
                    line, column = _location(node)
                    raise TitanRuntimeError(
                        f"collections are limited to {_MAX_COLLECTION_SIZE} items", line, column
                    )
                return left * right
            if node.operator == "*" and isinstance(right, (str, list, tuple)) and isinstance(left, int):
                result_size = len(right) * max(left, 0)
                if result_size > _MAX_COLLECTION_SIZE:
                    line, column = _location(node)
                    raise TitanRuntimeError(
                        f"collections are limited to {_MAX_COLLECTION_SIZE} items", line, column
                    )
                return right * left
            if not _is_number(left) or not _is_number(right):
                line, column = _location(node)
                raise TitanRuntimeError("Arithmetic operators need numbers", line, column)
            if node.operator == "+":
                return left + right
            if node.operator == "-":
                return left - right
            if node.operator == "*":
                return left * right
            if right == 0:
                line, column = _location(node)
                raise TitanRuntimeError("Division by zero", line, column)
            return left / right
        if isinstance(node, Comparison):
            left = evaluate(node.left)
            right = evaluate(node.right)
            if node.operator == "in":
                if not isinstance(right, (str, list, tuple, range, dict, set, frozenset)):
                    line, column = _location(node)
                    raise TitanRuntimeError("The right side of 'in' must be a collection", line, column)
                try:
                    return left in right
                except TypeError as error:
                    line, column = _location(node)
                    raise TitanRuntimeError(f"Invalid membership check: {error}", line, column) from error
            if node.operator == "==":
                return left == right
            if (not _is_number(left) or not _is_number(right)) and not (
                isinstance(left, str) and isinstance(right, str)
            ):
                line, column = _location(node)
                raise TitanRuntimeError("Ordered comparisons need two numbers or two strings", line, column)
            try:
                if node.operator == "<":
                    return left < right
                if node.operator == ">":
                    return left > right
                if node.operator == "<=":
                    return left <= right
                return left >= right
            except TypeError as error:
                line, column = _location(node)
                raise TitanRuntimeError(str(error), line, column) from error
        line, column = _location(node)
        raise TitanRuntimeError("Unsupported expression", line, column)

    def run(node: object) -> None:
        tick(node)
        if isinstance(node, Block):
            for statement in node.statements:
                run(statement)
        elif isinstance(node, Assignment):
            value = evaluate(node.expression)
            if isinstance(node.target, Variable):
                scopes[-1][node.target.name] = value
            elif isinstance(node.target, Index):
                container = evaluate(node.target.value)
                key = evaluate_key(node.target.key)
                try:
                    if isinstance(container, (list, dict)):
                        if isinstance(container, dict) and key not in container and len(container) >= _MAX_COLLECTION_SIZE:
                            raise ValueError(f"collections are limited to {_MAX_COLLECTION_SIZE} items")
                        if isinstance(container, list) and isinstance(key, slice):
                            replacement = _bounded_values(value)
                            result_size = len(container) - len(container[key]) + len(replacement)
                            enforce_collection_limit(result_size, node.target)
                            value = replacement
                        container[key] = value
                    else:
                        raise TypeError("indexed assignment requires a list or dictionary")
                except (IndexError, KeyError, TypeError, ValueError) as error:
                    line, column = _location(node.target)
                    raise TitanRuntimeError(f"Invalid indexed assignment: {error}", line, column) from error
            else:
                line, column = _location(node)
                raise TitanRuntimeError("Invalid assignment target", line, column)
        elif isinstance(node, ExpressionStatement):
            evaluate(node.expression)
        elif isinstance(node, FunctionDefinition):
            functions[node.name] = node
        elif isinstance(node, ReturnStatement):
            if len(scopes) == 1:
                line, column = _location(node)
                raise TitanRuntimeError("return can only be used inside a function", line, column)
            raise _ReturnSignal(evaluate(node.expression))
        elif isinstance(node, IfStatement):
            condition = evaluate(node.condition)
            if not isinstance(condition, bool):
                line, column = _location(node)
                raise TitanRuntimeError("An if condition must be a comparison", line, column)
            if condition:
                run(node.then_branch)
            elif node.else_branch is not None:
                run(node.else_branch)
        elif isinstance(node, WhileStatement):
            while True:
                condition = evaluate(node.condition)
                if not isinstance(condition, bool):
                    line, column = _location(node)
                    raise TitanRuntimeError("A while condition must be a comparison", line, column)
                if not condition:
                    break
                run(node.body)
        elif isinstance(node, ForStatement):
            run(node.initializer)
            while True:
                condition = evaluate(node.condition)
                if not isinstance(condition, bool):
                    line, column = _location(node)
                    raise TitanRuntimeError("A for condition must be a comparison", line, column)
                if not condition:
                    break
                run(node.body)
                run(node.step)
        elif isinstance(node, ForEachStatement):
            iterable = evaluate(node.iterable)
            if not isinstance(iterable, (str, list, tuple, range, dict, set, frozenset)):
                line, column = _location(node)
                raise TitanRuntimeError("for-in requires an iterable value", line, column)
            try:
                values = _bounded_values(iterable)
            except (TypeError, ValueError) as error:
                line, column = _location(node)
                raise TitanRuntimeError(str(error), line, column) from error
            for value in values:
                tick(node)
                scopes[-1][node.name] = value
                run(node.body)

    run(program)
    return environment, steps[0], output


def run_program(
    source: str,
    max_steps: int = 10000,
    input_values: Optional[Iterable[str]] = None,
) -> Tuple[List[Token], Dict[str, object], int, List[str]]:
    tokens = tokenize(source)
    program = Parser(tokens).parse()
    environment, steps, output = execute(
        program, max_steps=max_steps, input_values=input_values
    )
    return tokens[:-1], environment, steps, output
