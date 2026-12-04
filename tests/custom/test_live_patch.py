import copy
import typing

import pytest

from whop_sdk.lib.live_patch import PatchError, apply_patch


def applied(document: typing.Any, operations: typing.Any) -> typing.Any:
    """``apply_patch``, checking that it left ``document`` as it was."""
    before = copy.deepcopy(document)
    patched = apply_patch(document, operations)
    assert document == before
    return patched


@pytest.mark.parametrize(
    ("document", "operations", "expected"),
    [
        pytest.param(
            {"foo": "bar"},
            [{"op": "add", "path": "/baz", "value": "qux"}],
            {"baz": "qux", "foo": "bar"},
            id="A.1 adds an object member",
        ),
        pytest.param(
            {"foo": ["bar", "baz"]},
            [{"op": "add", "path": "/foo/1", "value": "qux"}],
            {"foo": ["bar", "qux", "baz"]},
            id="A.2 adds an array element",
        ),
        pytest.param(
            {"baz": "qux", "foo": "bar"},
            [{"op": "remove", "path": "/baz"}],
            {"foo": "bar"},
            id="A.3 removes an object member",
        ),
        pytest.param(
            {"foo": ["bar", "qux", "baz"]},
            [{"op": "remove", "path": "/foo/1"}],
            {"foo": ["bar", "baz"]},
            id="A.4 removes an array element",
        ),
        pytest.param(
            {"baz": "qux", "foo": "bar"},
            [{"op": "replace", "path": "/baz", "value": "boo"}],
            {"baz": "boo", "foo": "bar"},
            id="A.5 replaces a value",
        ),
        pytest.param(
            {"foo": {"bar": "baz", "waldo": "fred"}, "qux": {"corge": "grault"}},
            [{"op": "move", "from": "/foo/waldo", "path": "/qux/thud"}],
            {"foo": {"bar": "baz"}, "qux": {"corge": "grault", "thud": "fred"}},
            id="A.6 moves a value",
        ),
        pytest.param(
            {"foo": ["all", "grass", "cows", "eat"]},
            [{"op": "move", "from": "/foo/1", "path": "/foo/3"}],
            {"foo": ["all", "cows", "eat", "grass"]},
            id="A.7 moves an array element",
        ),
        pytest.param(
            {"baz": "qux", "foo": ["a", 2, "c"]},
            [{"op": "test", "path": "/baz", "value": "qux"}, {"op": "test", "path": "/foo/1", "value": 2}],
            {"baz": "qux", "foo": ["a", 2, "c"]},
            id="A.8 passes a test",
        ),
        pytest.param(
            {"foo": "bar"},
            [{"op": "add", "path": "/child", "value": {"grandchild": {}}}],
            {"foo": "bar", "child": {"grandchild": {}}},
            id="A.10 adds a nested member object",
        ),
        pytest.param(
            {"foo": "bar"},
            [{"op": "add", "path": "/baz", "value": "qux", "xyz": 123}],
            {"foo": "bar", "baz": "qux"},
            id="A.11 ignores unrecognized members of an operation",
        ),
        pytest.param(
            {"/": 9, "~1": 10},
            [{"op": "test", "path": "/~01", "value": 10}],
            {"/": 9, "~1": 10},
            id="A.14 unescapes ~01 as ~1",
        ),
        pytest.param(
            {"foo": ["bar"]},
            [{"op": "add", "path": "/foo/-", "value": ["abc", "def"]}],
            {"foo": ["bar", ["abc", "def"]]},
            id="A.16 appends an array value",
        ),
        pytest.param({"a": 1}, [{"op": "move", "from": "/a", "path": "/a"}], {"a": 1}, id="moves a value onto itself"),
    ],
)
def test_applies_rfc_6902_appendix_a(document: typing.Any, operations: typing.Any, expected: typing.Any) -> None:
    assert applied(document, operations) == expected


@pytest.mark.parametrize(
    ("document", "operations"),
    [
        pytest.param({"baz": "qux"}, [{"op": "test", "path": "/baz", "value": "bar"}], id="A.9 fails a test"),
        pytest.param(
            {"foo": "bar"},
            [{"op": "add", "path": "/baz/bat", "value": "qux"}],
            id="A.12 adds to a member that does not exist",
        ),
        pytest.param(
            {"/": 9, "~1": 10},
            [{"op": "test", "path": "/~01", "value": "10"}],
            id="A.15 compares a string with a number",
        ),
    ],
)
def test_refuses_rfc_6902_appendix_a(document: typing.Any, operations: typing.Any) -> None:
    with pytest.raises(PatchError):
        applied(document, operations)


def test_copies_a_value_so_changing_the_copy_leaves_the_original() -> None:
    patched = applied(
        {"a": {"b": [1]}},
        [{"op": "copy", "from": "/a", "path": "/c"}, {"op": "add", "path": "/c/b/-", "value": 2}],
    )

    assert patched == {"a": {"b": [1]}, "c": {"b": [1, 2]}}


def test_copies_a_value_the_patch_already_changed_so_changing_the_copy_leaves_the_original() -> None:
    patched = applied(
        {"a": {"b": [1]}},
        [
            {"op": "replace", "path": "/a/b/0", "value": 5},
            {"op": "copy", "from": "/a", "path": "/c"},
            {"op": "add", "path": "/c/b/-", "value": 2},
        ],
    )

    assert patched == {"a": {"b": [5]}, "c": {"b": [5, 2]}}


def test_replaces_and_adds_at_the_whole_document() -> None:
    assert applied({"a": 1}, [{"op": "replace", "path": "", "value": {"b": 2}}]) == {"b": 2}
    assert applied({"a": 1}, [{"op": "add", "path": "", "value": [1]}]) == [1]


def test_rolls_a_window_removing_the_first_point_changing_one_and_appending_another_as_one_patch() -> None:
    document: typing.Any = {"data": {"points": [{"day": day, "value": day * 10} for day in [1, 2, 3, 4]], "total": 100}}

    patched = applied(
        document,
        [
            {"op": "remove", "path": "/data/points/0"},
            {"op": "replace", "path": "/data/points/2/value", "value": 45},
            {"op": "add", "path": "/data/points/-", "value": {"day": 5, "value": 50}},
            {"op": "replace", "path": "/data/total", "value": 145},
        ],
    )

    assert patched["data"]["points"] == [
        {"day": 2, "value": 20},
        {"day": 3, "value": 30},
        {"day": 4, "value": 45},
        {"day": 5, "value": 50},
    ]
    assert patched["data"]["total"] == 145
    assert len(document["data"]["points"]) == 4


def test_shares_what_the_patch_did_not_touch_and_copies_only_along_the_paths_it_changed() -> None:
    document = {"data": {"points": [{"value": 1}, {"value": 2}], "untouched": {"deep": [1]}}, "meta": {}}

    patched = applied(
        document,
        [
            {"op": "replace", "path": "/data/points/1/value", "value": 3},
            {"op": "replace", "path": "/data/points/0/value", "value": 4},
        ],
    )

    assert patched == {"data": {"points": [{"value": 4}, {"value": 3}], "untouched": {"deep": [1]}}, "meta": {}}
    assert patched is not document
    assert patched["data"] is not document["data"]
    assert patched["data"]["points"] is not document["data"]["points"]
    assert patched["data"]["untouched"] is document["data"]["untouched"]
    assert patched["meta"] is document["meta"]


def test_leaves_the_document_as_it_was_when_an_operation_fails_partway() -> None:
    with pytest.raises(PatchError, match="Operation 1"):
        applied({"a": [1, 2]}, [{"op": "add", "path": "/a/-", "value": 3}, {"op": "remove", "path": "/missing"}])


def test_names_the_value_that_is_not_a_container_when_a_path_goes_through_one() -> None:
    with pytest.raises(PatchError) as through_a_member:
        applied({"a": {"b": 1}}, [{"op": "add", "path": "/a/b/c", "value": 2}])
    with pytest.raises(PatchError) as through_the_document:
        applied(1, [{"op": "add", "path": "/a", "value": 2}])

    assert str(through_a_member.value) == "Operation 0: /a/b is not an object or an array"
    assert str(through_the_document.value) == 'Operation 0: "" is not an object or an array'


@pytest.mark.parametrize(
    ("document", "value"),
    [
        pytest.param({"a": True}, 1, id="true is not 1"),
        pytest.param({"a": 0}, False, id="0 is not false"),
        pytest.param({"a": [True]}, [1], id="inside an array"),
        pytest.param({"a": {"b": 1}}, {"b": True}, id="inside an object"),
    ],
)
def test_a_test_compares_json_values_not_python_ones(document: typing.Any, value: typing.Any) -> None:
    with pytest.raises(PatchError, match="is not the one the test expects"):
        applied(document, [{"op": "test", "path": "/a", "value": value}])


def test_a_test_takes_an_integer_and_a_float_of_its_value_as_one_number() -> None:
    assert applied({"a": [1, {"b": 2.0}]}, [{"op": "test", "path": "/a", "value": [1.0, {"b": 2}]}]) == {
        "a": [1, {"b": 2.0}]
    }


@pytest.mark.parametrize(
    "operations",
    [
        pytest.param({"op": "add", "path": "/a", "value": 1}, id="a patch that is not an array"),
        pytest.param(["add"], id="an operation that is not an object"),
        pytest.param([{"op": "merge", "path": "/a", "value": 1}], id="an unknown operation"),
        pytest.param([{"op": "add", "path": "/a"}], id="an add without a value"),
        pytest.param([{"op": "add", "path": "a", "value": 1}], id="a path that is not a JSON Pointer"),
        pytest.param([{"op": "replace", "path": "/list/01", "value": 1}], id="an index with a leading zero"),
        pytest.param([{"op": "add", "path": "/list/3", "value": 1}], id="an index past the end"),
        pytest.param(
            [{"op": "replace", "path": "/missing", "value": 1}], id="a replace of a member that does not exist"
        ),
        pytest.param([{"op": "remove", "path": ""}], id="removing the whole document"),
        pytest.param([{"op": "move", "from": "/list", "path": "/list/0"}], id="moving a value into its own child"),
        pytest.param([{"op": "move", "from": "/missing", "path": "/missing"}], id="moving a missing value onto itself"),
        pytest.param([{"op": "move", "from": "/list/2", "path": "/list/2"}], id="moving a missing element onto itself"),
        pytest.param([{"op": "add", "path": "/a~2", "value": 1}], id="a bad escape"),
    ],
)
def test_refuses(operations: typing.Any) -> None:
    with pytest.raises(PatchError):
        applied({"list": [1, 2]}, operations)
