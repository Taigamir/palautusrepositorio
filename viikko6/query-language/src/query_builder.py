from matchers import All, And, PlaysIn, HasAtLeast, HasFewerThan


class QueryBuilder:
    def __init__(self, matcher=All()):
        self._matcher = matcher

    def _add(self, matcher):
        return QueryBuilder(And(self._matcher, matcher))

    def plays_in(self, team):
        return self._add(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._add(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._add(HasFewerThan(value, attr))

    def build(self):
        return self._matcher