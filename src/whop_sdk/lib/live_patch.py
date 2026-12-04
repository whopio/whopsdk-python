"""JSON Patch (RFC 6902) for live reads: a ``stream.patch`` event's operations applied to the answer the stream holds.
Every operation is supported: add, remove, replace, move, copy and test.

The answer is never changed in place. The patched answer is a new value that shares every dict and list the patch did
not touch with the answer it came from. Each dict or list on a changed path is copied once per patch however many
operations touch it.

A patch that cannot be applied (a path that does not exist, a failed ``test``, an operation that is not one of the six)
raises a ``PatchError`` and leaves the answer as it was.
"""

from __future__ import annotations

import copy
import re
import typing

__all__ = ["PatchError", "apply_patch"]

Json = typing.Union[None, bool, int, float, str, typing.List["Json"], typing.Dict[str, "Json"]]
_Container = typing.Union[typing.List[Json], typing.Dict[str, Json]]

_INDEX = re.compile(r"0|[1-9][0-9]*")
_BAD_ESCAPE = re.compile(r"~(?![01])")


class PatchError(Exception):
    """Why a patch could not be applied."""


def apply_patch(document: Json, operations: object) -> Json:
    """``document`` with ``operations`` applied in order, as a new value; see the module's documentation."""
    if not isinstance(operations, list):
        raise PatchError("A patch is an array of operations")
    draft = _Draft(document)
    for index, operation in enumerate(typing.cast(typing.List[object], operations)):
        try:
            draft.apply(operation)
        except PatchError as error:
            raise PatchError(f"Operation {index}: {error}") from error
    return draft.root


class _Draft:
    def __init__(self, root: Json) -> None:
        self.root = root
        # The dicts and lists this patch copied, which later operations may change in place, held by id. Holding
        # them keeps each alive, so no other value can take an id here while the patch runs.
        self._owned: typing.Dict[int, _Container] = {}

    def apply(self, operation: object) -> None:
        if not isinstance(operation, dict):
            raise PatchError("An operation is an object")
        members = typing.cast(typing.Dict[str, object], operation)
        op, path = members.get("op"), members.get("path")
        target = _pointer(path, "path")
        if op == "add":
            self.add(target, _required(members))
        elif op == "remove":
            self.remove(target)
        elif op == "replace":
            self.replace(target, _required(members))
        elif op == "move":
            source = _pointer(members.get("from"), "from")
            if _is_prefix(source, target) and len(source) != len(target):
                raise PatchError("A value cannot move into one of its own children")
            if source == target:
                self.get(source)
            else:
                self.add(target, self.remove(source))
        elif op == "copy":
            self.add(target, copy.deepcopy(self.get(_pointer(members.get("from"), "from"))))
        elif op == "test":
            if not _equal(self.get(target), _required(members)):
                raise PatchError(f"The value at {path} is not the one the test expects")
        else:
            raise PatchError(f'"{op}" is not an operation')

    def get(self, tokens: typing.List[str]) -> Json:
        node = self.root
        for token in tokens:
            if isinstance(node, list):
                node = node[_existing_index(node, token)]
            elif isinstance(node, dict) and token in node:
                node = node[token]
            else:
                raise PatchError(f"{_format(tokens)} does not exist")
        return node

    def add(self, tokens: typing.List[str], value: Json) -> None:
        if not tokens:
            self.root = value
            return
        parent, key = self._parent_of(tokens), tokens[-1]
        if isinstance(parent, list):
            parent.insert(_insertion_index(parent, key), value)
        else:
            parent[key] = value

    def remove(self, tokens: typing.List[str]) -> Json:
        if not tokens:
            raise PatchError("The whole document cannot be removed")
        parent, key = self._parent_of(tokens), tokens[-1]
        if isinstance(parent, list):
            return parent.pop(_existing_index(parent, key))
        if key not in parent:
            raise PatchError(f"{_format(tokens)} does not exist")
        return parent.pop(key)

    def replace(self, tokens: typing.List[str], value: Json) -> None:
        if not tokens:
            self.root = value
            return
        parent, key = self._parent_of(tokens), tokens[-1]
        if isinstance(parent, list):
            parent[_existing_index(parent, key)] = value
        elif key in parent:
            parent[key] = value
        else:
            raise PatchError(f"{_format(tokens)} does not exist")

    def _parent_of(self, tokens: typing.List[str]) -> _Container:
        """The container that holds ``tokens``' last token, copied along the way so it may change in place."""
        node = self._own(self.root, [])
        self.root = node
        for depth, token in enumerate(tokens[:-1]):
            reached = tokens[: depth + 1]
            if isinstance(node, list):
                at = _existing_index(node, token)
                child = self._own(node[at], reached)
                node[at] = child
            else:
                if token not in node:
                    raise PatchError(f"{_format(reached)} does not exist")
                child = self._own(node[token], reached)
                node[token] = child
            node = child
        return node

    def _own(self, node: Json, tokens: typing.List[str]) -> _Container:
        """``node`` as a container this patch may change: itself once copied, otherwise a copy."""
        if not isinstance(node, (list, dict)):
            raise PatchError(f"{_format(tokens)} is not an object or an array")
        if self._owned.get(id(node)) is node:
            return node
        owned: _Container = list(node) if isinstance(node, list) else dict(node)
        self._owned[id(owned)] = owned
        return owned


def _required(operation: typing.Dict[str, object]) -> Json:
    if "value" not in operation:
        raise PatchError("The operation has no value")
    return typing.cast(Json, operation["value"])


def _pointer(value: object, member: str) -> typing.List[str]:
    """A JSON Pointer (RFC 6901) as its reference tokens: "" is the whole document."""
    if not isinstance(value, str):
        raise PatchError(f"The operation's {member} is not a JSON Pointer")
    if value == "":
        return []
    if not value.startswith("/"):
        raise PatchError(f"{value} is not a JSON Pointer")
    tokens = value[1:].split("/")
    if any(_BAD_ESCAPE.search(token) for token in tokens):
        raise PatchError(f"{value} has an escape that is neither ~0 nor ~1")
    return [token.replace("~1", "/").replace("~0", "~") for token in tokens]


def _is_prefix(prefix: typing.List[str], tokens: typing.List[str]) -> bool:
    return tokens[: len(prefix)] == prefix


def _format(tokens: typing.List[str]) -> str:
    return "".join("/" + token.replace("~", "~0").replace("/", "~1") for token in tokens) or '""'


def _existing_index(array: typing.List[Json], token: str) -> int:
    if not _INDEX.fullmatch(token):
        raise PatchError(f'"{token}" is not an array index')
    index = int(token)
    if index >= len(array):
        raise PatchError(f"Index {index} is past the array's end")
    return index


def _insertion_index(array: typing.List[Json], token: str) -> int:
    if token == "-":
        return len(array)
    if not _INDEX.fullmatch(token):
        raise PatchError(f'"{token}" is not an array index')
    index = int(token)
    if index > len(array):
        raise PatchError(f"Index {index} is past the array's end")
    return index


def _equal(left: Json, right: Json) -> bool:
    """JSON equality: ``True`` is not ``1`` and ``"1"`` is not ``1``, where ``1`` is ``1.0``."""
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(_equal(item, right[index]) for index, item in enumerate(left))
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(_equal(value, right[key]) for key, value in left.items())
    return type(left) is type(right) and left == right
