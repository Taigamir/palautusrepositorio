import re

from query_builder import QueryBuilder


_TOKEN = re.compile(r"\s*(>=|[=<]|-?\d+|[A-Za-z_][A-Za-z0-9_]*)")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_INTEGER = re.compile(r"-?\d+")
_KEYWORDS = {"and", "not", "or"}


def _tokenize(query):
    tokens = []
    position = 0

    while position < len(query):
        if query[position:].isspace():
            break

        match = _TOKEN.match(query, position)
        if match is None:
            raise ValueError("Invalid query syntax")

        tokens.append(match.group(1))
        position = match.end()

    return tokens


class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._position = 0

    def parse(self):
        if not self._tokens:
            raise ValueError("Query cannot be empty")

        builder = self._parse_or()
        if self._position != len(self._tokens):
            raise ValueError("Invalid query syntax")

        return builder.build()

    def _parse_or(self):
        builders = [self._parse_and()]
        while self._accept("or"):
            builders.append(self._parse_and())

        if len(builders) == 1:
            return builders[0]
        return QueryBuilder().one_of(*builders)

    def _parse_and(self):
        builders = [self._parse_predicate()]
        while self._accept("and"):
            builders.append(self._parse_predicate())

        if len(builders) == 1:
            return builders[0]
        return QueryBuilder().all_of(*builders)

    def _parse_predicate(self):
        negated = self._accept("not")

        if self._peek() == "team":
            self._position += 1
            self._expect("=")
            builder = QueryBuilder().plays_in(self._expect_identifier())
        else:
            attribute = self._expect_identifier()
            operator = self._peek()
            if operator not in (">=", "<"):
                raise ValueError("Expected >= or < in query")
            self._position += 1

            value = self._peek()
            if value is None or _INTEGER.fullmatch(value) is None:
                raise ValueError("Expected an integer in query")
            self._position += 1

            if operator == ">=":
                builder = QueryBuilder().has_at_least(int(value), attribute)
            else:
                builder = QueryBuilder().has_fewer_than(int(value), attribute)

        return builder.negate() if negated else builder

    def _expect_identifier(self):
        token = self._peek()
        if (
            token is None
            or _IDENTIFIER.fullmatch(token) is None
            or token in _KEYWORDS
        ):
            raise ValueError("Expected an identifier in query")
        self._position += 1
        return token

    def _expect(self, token):
        if self._peek() != token:
            raise ValueError(f"Expected {token} in query")
        self._position += 1

    def _accept(self, token):
        if self._peek() != token:
            return False
        self._position += 1
        return True

    def _peek(self):
        if self._position == len(self._tokens):
            return None
        return self._tokens[self._position]


def parse(query):
    return _Parser(_tokenize(query)).parse()