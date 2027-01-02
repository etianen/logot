from __future__ import annotations

import dataclasses
from abc import ABC, abstractmethod

from logot._capture import Captured
from logot._exc_info import exc_info_matcher
from logot._level import CRITICAL_MATCHER, DEBUG_MATCHER, ERROR_MATCHER, INFO_MATCHER, WARNING_MATCHER, level_matcher
from logot._match import Matcher
from logot._msg import msg_matcher
from logot._name import name_matcher
from logot._typing import ExcInfo, Level, Name, Wildcard
from logot._validate import validate_count


class Logged(ABC):
    """
    A :doc:`log pattern </log-pattern-matching>` passed to :meth:`Logot.wait_for`, :meth:`Logot.await_for` and related
    APIs.

    .. important::

        This is an abstract class and cannot be instantiated. Use the helpers in :mod:`logot.logged` to create log
        patterns.

        :class:`Logged` instances are immutable and can be reused between tests.

    .. seealso::

        See :doc:`/log-pattern-matching` usage guide.
    """

    __slots__ = ()

    def __rshift__(self, logged: Logged) -> Logged:
        return _OrderedAllLogged.from_compose(self, logged)

    def __and__(self, logged: Logged) -> Logged:
        return _UnorderedAllLogged.from_compose(self, logged)

    def __or__(self, logged: Logged) -> Logged:
        return _AnyLogged.from_compose(self, logged)

    def __mul__(self, count: int) -> Logged:
        count = validate_count(count)
        if count == 1:
            return self
        logged_items = self.logged_items if isinstance(self, _OrderedAllLogged) else (self,)
        return _OrderedAllLogged(logged_items * count)

    __rmul__ = __mul__

    def __str__(self) -> str:
        return self._str(indent="")

    @abstractmethod
    def reduce(self, captured: Captured) -> Logged | None:
        """
        Reduces this :doc:`log pattern </log-pattern-matching>` using the given :class:`Captured` log.

        - No match - The same :doc:`log pattern </log-pattern-matching>` is returned.
        - Partial match - A smaller :doc:`log pattern </log-pattern-matching>` is returned.
        - Full match - :data:`None` is returned.

        .. note::

            This method is for building high-level log assertions. It is not generally used when writing tests.

        :param captured: The :class:`Captured` log.
        """
        raise NotImplementedError

    @abstractmethod
    def __repr__(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def _str(self, *, indent: str) -> str:
        raise NotImplementedError


def log(
    level: Wildcard[Level],
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at the given ``level`` with the given
    ``msg``.

    :param level: A log level name (e.g. ``"DEBUG"``) or numeric level (e.g. :data:`logging.DEBUG`).
    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(level_matcher(level), msg, matchers, exc_info=exc_info, name=name)


def debug(
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at ``DEBUG`` level with the given
    ``msg``.

    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Optional additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(DEBUG_MATCHER, msg, matchers, exc_info=exc_info, name=name)


def info(
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at ``INFO`` level with the given
    ``msg``.

    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Optional additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(INFO_MATCHER, msg, matchers, exc_info=exc_info, name=name)


def warning(
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at ``WARNING`` level with the given
    ``msg``.

    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Optional additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(WARNING_MATCHER, msg, matchers, exc_info=exc_info, name=name)


def error(
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at ``ERROR`` level with the given
    ``msg``.

    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Optional additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(ERROR_MATCHER, msg, matchers, exc_info=exc_info, name=name)


def critical(
    msg: Wildcard[str],
    *matchers: Matcher,
    exc_info: Wildcard[ExcInfo] = ...,
    name: Wildcard[Name] = ...,
) -> Logged:
    """
    Creates a :doc:`log pattern </log-pattern-matching>` representing a log record at ``CRITICAL`` level with the given
    ``msg``.

    :param msg: A log :doc:`message pattern </log-message-matching>`.
    :param matchers: Optional additional custom :class:`logot.Matcher` instances.
    :param exc_info: An optional exception to match. If :data:`True`, matches *any* exception. If :data:`False` or
        :data:`None`, matches *no* exception.
    :param name: An optional logger name.
    """
    return _log(CRITICAL_MATCHER, msg, matchers, exc_info=exc_info, name=name)


def _log(
    level_matcher: Matcher,
    msg: Wildcard[str],
    extra_matchers: tuple[Matcher, ...],
    *,
    exc_info: Wildcard[ExcInfo],
    name: Wildcard[Name],
) -> _MatcherLogged:
    matchers = [level_matcher, msg_matcher(msg), *extra_matchers]
    if exc_info is not ...:
        matchers.append(exc_info_matcher(exc_info))
    if name is not ...:
        matchers.append(name_matcher(name))
    return _MatcherLogged((*matchers,))


def _matcher_hash(matcher: Matcher) -> int:
    try:
        return hash(matcher)
    except TypeError:
        # Matchers are not always hashable. Those that are not all share a hash, so equal logged items still have equal
        # hashes.
        return 0


@dataclasses.dataclass(frozen=True, repr=False)
class _MatcherLogged(Logged):
    __slots__ = ("matchers", "_hash")
    matchers: tuple[Matcher, ...]

    def __hash__(self) -> int:
        # Hashing is only used to find duplicate alternatives, which are then compared for equality. Most logged items
        # are never hashed, so the hash is calculated when first needed.
        try:
            return self._hash  # type: ignore[attr-defined, no-any-return]
        except AttributeError:
            value = hash(tuple(map(_matcher_hash, self.matchers)))
            object.__setattr__(self, "_hash", value)
            return value

    def reduce(self, captured: Captured) -> Logged | None:
        # Handle full reduction.
        if all(matcher.match(captured) for matcher in self.matchers):
            return None
        # Handle no reduction.
        return self

    def __repr__(self) -> str:
        matchers_repr = ", ".join(map(repr, self.matchers))
        return f"log({matchers_repr})"

    def _str(self, *, indent: str) -> str:
        return " ".join(map(str, self.matchers))


@dataclasses.dataclass(frozen=True, repr=False)
class _ComposedLogged(Logged):
    __slots__ = ("logged_items",)
    logged_items: tuple[Logged, ...]

    def __post_init__(self) -> None:
        assert len(self.logged_items) > 1

    def __hash__(self) -> int:
        # This is faster than the default dataclass hash, which wraps the logged items in another tuple.
        return hash(self.logged_items)

    @classmethod
    def from_compose(cls, logged_a: Logged, logged_b: Logged) -> Logged:
        # If possible, flatten nested logged items of the same type.
        if isinstance(logged_a, cls):
            if isinstance(logged_b, cls):
                return cls((*logged_a.logged_items, *logged_b.logged_items))
            return cls((*logged_a.logged_items, logged_b))
        if isinstance(logged_b, cls):
            return cls((logged_a, *logged_b.logged_items))
        # Wrap the logged items without flattening.
        return cls((logged_a, logged_b))

    @classmethod
    def from_reduce(cls, logged_items: tuple[Logged, ...]) -> Logged:
        assert logged_items
        # If there is a single logged item, do not wrap it.
        if len(logged_items) == 1:
            return logged_items[0]
        # Wrap the logged items.
        return cls(logged_items)


class _OrderedAllLogged(_ComposedLogged):
    __slots__ = ()

    def reduce(self, captured: Captured) -> Logged | None:
        logged = self.logged_items[0]
        reduced = logged.reduce(captured)
        # Handle full reduction.
        if reduced is None:
            return _OrderedAllLogged.from_reduce(self.logged_items[1:])
        # Handle partial reduction.
        if reduced is not logged:
            return _OrderedAllLogged((reduced, *self.logged_items[1:]))
        # Handle no reduction.
        return self

    def __repr__(self) -> str:
        return f"({' >> '.join(map(repr, self.logged_items))})"

    def _str(self, *, indent: str) -> str:
        return f"\n{indent}".join(logged._str(indent=indent) for logged in self.logged_items)


class _UnorderedAllLogged(_ComposedLogged):
    __slots__ = ()

    def reduce(self, captured: Captured) -> Logged | None:
        # The same record can reduce any one of several logged items, and only later records show which choice leads to
        # a full reduction. Keep every choice as an alternative instead of committing to the first.
        alternatives: list[Logged] = []
        first_reduced_item: Logged | None = None
        reduced_items: set[Logged] | None = None
        for n, logged in enumerate(self.logged_items):
            reduced = logged.reduce(captured)
            # Skip logged items that were not reduced.
            if reduced is logged:
                continue
            # Skip logged items that equal an earlier one, such as the second `foo` in `foo & foo`. The record only
            # reduces one logged item, and it makes no difference which of two equal ones that is. The skipped
            # logged item is still part of the earlier alternative, so it still has to be matched by a later record.
            # An equal earlier logged item would also have been reduced, so only those need to be compared. Nothing is
            # hashed until a second logged item is reduced, which keeps an unambiguous reduction cheap.
            if first_reduced_item is None:
                first_reduced_item = logged
            else:
                if reduced_items is None:
                    reduced_items = {first_reduced_item}
                # Add the logged item and check whether the set grew, which only hashes it once.
                reduced_items_len = len(reduced_items)
                reduced_items.add(logged)
                if len(reduced_items) == reduced_items_len:
                    continue
            # Handle full reduction.
            if reduced is None:
                alternatives.append(
                    _UnorderedAllLogged.from_reduce((*self.logged_items[:n], *self.logged_items[n + 1 :]))
                )
            # Handle partial reduction to a nested `&`, which is flattened.
            elif isinstance(reduced, _UnorderedAllLogged):
                alternatives.append(
                    _UnorderedAllLogged((*self.logged_items[:n], *reduced.logged_items, *self.logged_items[n + 1 :]))
                )
            # Handle partial reduction.
            else:
                alternatives.append(_UnorderedAllLogged((*self.logged_items[:n], reduced, *self.logged_items[n + 1 :])))
        # Handle no reduction.
        if not alternatives:
            return self
        return _AlternativesLogged.from_alternatives(alternatives)

    def __repr__(self) -> str:
        return f"({' & '.join(map(repr, self.logged_items))})"

    def _str(self, *, indent: str) -> str:
        nested_indent = indent + "  "
        logged_items_str = "".join(f"\n{indent}- {logged._str(indent=nested_indent)}" for logged in self.logged_items)
        return f"Unordered:{logged_items_str}"


class _AnyLogged(_ComposedLogged):
    __slots__ = ()

    def reduce(self, captured: Captured) -> Logged | None:
        reduced_items: list[Logged] | None = None
        for n, logged in enumerate(self.logged_items):
            reduced = logged.reduce(captured)
            # Handle full reduction.
            if reduced is None:
                return None
            # Handle partial reduction. The same record can advance several alternatives.
            if reduced is not logged:
                if reduced_items is None:
                    reduced_items = [*self.logged_items]
                reduced_items[n] = reduced
        # Handle no reduction.
        if reduced_items is None:
            return self
        return _AnyLogged(tuple(reduced_items))

    def __repr__(self) -> str:
        return f"({' | '.join(map(repr, self.logged_items))})"

    def _str(self, *, indent: str) -> str:
        nested_indent = indent + "  "
        logged_items_str = "".join(f"\n{indent}- {logged._str(indent=nested_indent)}" for logged in self.logged_items)
        return f"Any:{logged_items_str}"


# Every way that an ambiguous `&` can still be fully reduced. This is only ever created by reducing a `&`.
class _AlternativesLogged(_ComposedLogged):
    __slots__ = ()

    @classmethod
    def from_alternatives(cls, logged_items: list[Logged]) -> Logged:
        # A single alternative needs no further work. This is the usual result of an unambiguous reduction.
        if len(logged_items) == 1:
            return logged_items[0]
        # Flatten nested alternatives.
        alternatives: list[Logged] = []
        for logged in logged_items:
            if isinstance(logged, cls):
                alternatives += logged.logged_items
            else:
                alternatives.append(logged)
        # Drop duplicate alternatives, so each distinct partial match is only tracked once. The first of each is kept,
        # so the first alternative is always the one a greedy match would have picked.
        return cls.from_reduce(tuple(dict.fromkeys(alternatives)))

    def reduce(self, captured: Captured) -> Logged | None:
        reduced_items: list[Logged] | None = None
        for n, logged in enumerate(self.logged_items):
            reduced = logged.reduce(captured)
            # Handle full reduction.
            if reduced is None:
                return None
            # Handle partial reduction. The same record can advance several alternatives.
            if reduced is not logged:
                if reduced_items is None:
                    reduced_items = [*self.logged_items]
                reduced_items[n] = reduced
        # Handle no reduction.
        if reduced_items is None:
            return self
        return _AlternativesLogged.from_alternatives(reduced_items)

    def __repr__(self) -> str:
        return repr(self.logged_items[0])

    def _str(self, *, indent: str) -> str:
        return self.logged_items[0]._str(indent=indent)
