import pytest

pd = pytest.importorskip("pandas")

from metaflow.plugins.cards.card_modules.components import Table


@pytest.mark.parametrize(
    "column, expected",
    [
        (pd.Categorical(["a", "b"]), ["a", "b"]),
        (pd.Categorical(["a", None]), ["a", "null"]),
        (pd.array([1, None], dtype="Int64"), ["1", "null"]),
        (pd.array([True, None], dtype="boolean"), ["True", "null"]),
        (pd.array(["x", None], dtype="string"), ["x", "null"]),
    ],
    ids=["category", "category_null", "Int64_null", "boolean_null", "string_null"],
)
def test_extension_dtypes_show_their_values(column, expected):
    table = Table.from_dataframe(pd.DataFrame({"col": column})).render()
    assert [row[1] for row in table["data"]] == expected


def test_long_categories_are_truncated():
    df = pd.DataFrame({"col": pd.Categorical(["x" * 50])})
    assert Table.from_dataframe(df).render()["data"][0][1] == "x" * 30 + "..."
