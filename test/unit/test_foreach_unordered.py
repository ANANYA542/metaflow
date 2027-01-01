import pytest

from metaflow import FlowSpec, step
from metaflow.flowspec import InvalidNextException


class ForeachFlow(FlowSpec):
    @step
    def start(self):
        self.next(self.work, foreach="items")

    @step
    def work(self):
        self.next(self.join)

    @step
    def join(self, inputs):
        self.next(self.end)

    @step
    def end(self):
        pass


def _run_start(items):
    flow = ForeachFlow(use_cli=False)
    flow._current_step = "start"
    flow.items = items
    flow.start()
    return flow


@pytest.mark.parametrize(
    "items",
    [{"a", "b"}, frozenset(["a", "b"]), {"a": 1, "b": 2}],
    ids=["set", "frozenset", "dict"],
)
def test_unordered_foreach_is_rejected(items):
    with pytest.raises(InvalidNextException, match="Use a list instead"):
        _run_start(items)


@pytest.mark.parametrize(
    "items",
    [["a", "b"], ("a", "b"), "ab", range(2)],
    ids=["list", "tuple", "str", "range"],
)
def test_ordered_foreach_is_accepted(items):
    assert _run_start(items)._foreach_num_splits == 2
