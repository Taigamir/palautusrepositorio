# Query language

The query language turns a text expression into a matcher that can be passed to
`Statistics.matches`. It supports team equality, numeric comparisons, and the
logical operators `not`, `and`, and `or`.

## Syntax

```text
query          ::= or-expression
or-expression  ::= and-expression ("or" and-expression)*
and-expression ::= predicate ("and" predicate)*
predicate      ::= ["not"] condition
condition      ::= "team" "=" identifier
                 | attribute (">=" | "<") integer
identifier     ::= ASCII-letter-or-underscore
                   (ASCII-letter | digit | underscore)*
attribute      ::= identifier
integer        ::= ["-"] digit+
```

Keywords are lowercase. Whitespace is allowed between tokens, and team names
are written without quotes. Identifiers start with an ASCII letter or
underscore; the remaining characters may also include ASCII letters and
digits. The keywords `and`, `not`, and `or` are reserved. Integer values may
be negative.

The supported conditions are:

| Condition | Meaning | Example |
| --- | --- | --- |
| `team = XXX` | Player belongs to the exact team | `team = NYR` |
| `<attribute> >= <integer>` | Attribute is at least the integer | `goals >= 10` |
| `<attribute> < <integer>` | Attribute is less than the integer | `goals < 20` |

The only comparison operators are `>=` and `<` for numeric attributes, and `=`
for `team`. Parentheses and negation of whole groups are not supported. The
`team` keyword is reserved for team equality, so it cannot be used as a numeric
attribute in a comparison.

## Operator precedence

`not` applies to the single condition immediately after it. `and` binds more
strongly than `or`:

```mermaid
flowchart TD
    Query --> OrExpression["OR groups (lowest precedence)"]
    OrExpression --> AndGroup1["AND group"]
    OrExpression --> AndGroup2["AND group"]
    AndGroup1 --> Predicate1["optional not + condition"]
    AndGroup1 --> Predicate2["optional not + condition"]
    AndGroup2 --> Predicate3["optional not + condition"]
```

For example:

```text
team = NYR or goals >= 30 and goals < 40
```

is interpreted as:

```text
(team = NYR) or (goals >= 30 and goals < 40)
```

Likewise:

```text
not team = NYR and goals < 20 or goals >= 30
```

means:

```text
((not (team = NYR)) and (goals < 20)) or (goals >= 30)
```

## Usage

`parse()` returns a matcher, so the result can be passed directly to
`Statistics.matches` or tested against an individual player:

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
matching_players = stats.matches(matcher)

if matcher.test(player):
    print(player)
```

An empty, incomplete, or unsupported query raises `ValueError`. Attribute names
are syntactically parsed but are not checked against a player type; evaluating
a query that names a missing attribute can raise `AttributeError` when that
condition is evaluated.

## Implementation

The parser uses a small tokenizer and recursive-descent parser. Its parsing
methods mirror the precedence levels: `_parse_or()` groups conjunctions,
`_parse_and()` groups predicates, and `_parse_predicate()` handles an optional
`not` and one condition.

Predicates and logical groups are built through `QueryBuilder`. The parser
maps team equality to `plays_in()`, `>=` to `has_at_least()`, `<` to
`has_fewer_than()`, conjunctions to `all_of()`, disjunctions to `one_of()`,
and negation to `negate()`. These builder methods compose the existing matcher
classes; the parser does not duplicate their evaluation logic.

```mermaid
flowchart LR
    Text["Query string"] --> Tokenizer
    Tokenizer --> Parser["Recursive-descent parser"]
    Parser -->|predicate builders| QB["QueryBuilder"]
    Parser -->|AND / OR / NOT composition| QB
    QB --> Matchers["Existing matcher objects"]
    Matchers --> Result["Matcher returned by parse()"]
    Result --> Stats["Statistics.matches()"]
```

The `not` and comparison behavior is delegated to the existing matchers:

```mermaid
classDiagram
    class QueryBuilder {
        +plays_in(team)
        +has_at_least(value, attr)
        +has_fewer_than(value, attr)
        +all_of(builders)
        +one_of(builders)
        +negate()
        +build()
    }
    class Not
    class And
    class Or
    class PlaysIn
    class HasAtLeast
    class HasFewerThan
    QueryBuilder ..> Not : wraps for negate
    QueryBuilder ..> And : combines all_of
    QueryBuilder ..> Or : combines one_of
    QueryBuilder ..> PlaysIn : builds team condition
    QueryBuilder ..> HasAtLeast : builds >= condition
    QueryBuilder ..> HasFewerThan : builds < condition
    HasFewerThan ..> HasAtLeast : negates >= comparison
```

The parser tests use local `Player` instances and do not load player data from
the network. Run them from the repository root with:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests
```