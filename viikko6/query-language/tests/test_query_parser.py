import unittest

from player import Player
from query_parser import parse


class QueryParserTest(unittest.TestCase):
    def test_parses_each_predicate(self):
        self.assertTrue(parse("team = NYR").test(Player("A", "NYR", 0, 0)))
        self.assertTrue(parse("goals >= 10").test(Player("A", "NYR", 10, 0)))
        self.assertTrue(parse("goals < 20").test(Player("A", "NYR", 19, 0)))

    def test_parses_and_conditions(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertTrue(matcher.test(Player("A", "NYR", 15, 0)))
        self.assertFalse(matcher.test(Player("B", "BOS", 15, 0)))
        self.assertFalse(matcher.test(Player("C", "NYR", 20, 0)))

    def test_parses_or_conditions(self):
        matcher = parse("team = NYR or goals >= 30")

        self.assertTrue(matcher.test(Player("A", "NYR", 0, 0)))
        self.assertTrue(matcher.test(Player("B", "BOS", 30, 0)))
        self.assertFalse(matcher.test(Player("C", "BOS", 29, 0)))

    def test_not_negates_each_predicate(self):
        self.assertFalse(parse("not team = NYR").test(Player("A", "NYR", 0, 0)))
        self.assertTrue(parse("not team = NYR").test(Player("A", "BOS", 0, 0)))
        self.assertFalse(parse("not goals >= 10").test(Player("A", "NYR", 10, 0)))
        self.assertTrue(parse("not goals >= 10").test(Player("A", "NYR", 9, 0)))
        self.assertFalse(parse("not goals < 20").test(Player("A", "NYR", 19, 0)))
        self.assertTrue(parse("not goals < 20").test(Player("A", "NYR", 20, 0)))

    def test_and_binds_more_tightly_than_or(self):
        matcher = parse("team = NYR or goals >= 30 and goals < 40")

        self.assertTrue(matcher.test(Player("A", "NYR", 10, 0)))
        self.assertTrue(matcher.test(Player("D", "NYR", 50, 0)))
        self.assertTrue(matcher.test(Player("B", "BOS", 35, 0)))
        self.assertFalse(matcher.test(Player("C", "BOS", 20, 0)))

    def test_not_binds_more_tightly_than_and_and_or(self):
        matcher = parse("not team = NYR and goals < 20 or goals >= 30")

        self.assertTrue(matcher.test(Player("A", "BOS", 10, 0)))
        self.assertFalse(matcher.test(Player("B", "BOS", 25, 0)))
        self.assertFalse(matcher.test(Player("C", "NYR", 10, 0)))
        self.assertTrue(matcher.test(Player("D", "NYR", 30, 0)))

    def test_rejects_invalid_queries(self):
        invalid_queries = (
            "",
            "goals <= 10",
            "goals >=",
            "team =",
            "not",
            "goals < 10 and",
            "goals < 10 or or goals >= 20",
            "(goals < 10)",
        )

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()