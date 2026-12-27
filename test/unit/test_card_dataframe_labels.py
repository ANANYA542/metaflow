import pytest

pd = pytest.importorskip("pandas")

from metaflow.plugins.cards.card_modules.components import Table


@pytest.mark.parametrize("truncate", [True, False])
def test_duplicate_column_labels(truncate):
    df = pd.DataFrame([[1, "x"], [2, "y"]], columns=["a", "a"])
    table = Table.from_dataframe(df, truncate=truncate).render()
    assert table["columns"] == ["", "a", "a"]
    assert table["data"] == [[0, 1, "x"], [1, 2, "y"]]
    # the caller's dataframe is left alone
    assert list(df.columns) == ["a", "a"]


@pytest.mark.parametrize(
    "names",
    [[None, None], ["k", "k"], ["k", "n"]],
    ids=["unnamed", "repeated", "named"],
)
def test_multiindex_level_names(names):
    index = pd.MultiIndex.from_tuples([("x", 1), ("y", 2)], names=names)
    table = Table.from_dataframe(pd.DataFrame({"a": [5, 6]}, index=index)).render()
    assert table["data"] == [[("x", 1), 5], [("y", 2), 6]]
