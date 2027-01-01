from __future__ import annotations

import pytest

from logot import Captured, Logged, logged
from logot._logged import _AlternativesLogged
from tests import CustomMatcher, ExampleException, lines


def assert_reduce(logged: Logged | None, *captured_items: Captured) -> None:
    for captured in captured_items:
        # The `Logged` should not have been fully reduced.
        assert logged is not None
        logged = logged.reduce(captured)
    # Once captured items are consumed, the `Logged` should have been fully-reduced.
    assert logged is None


def test_matcher_logged_repr() -> None:
    assert repr(logged.log(..., ...)) == "log(..., ...)"
    assert repr(logged.log(10, "foo bar")) == "log(10, 'foo bar')"
    assert repr(logged.log("DEBUG", "foo bar")) == "log('DEBUG', 'foo bar')"
    assert repr(logged.log("DEBUG", "foo bar", CustomMatcher())) == "log('DEBUG', 'foo bar', CustomMatcher())"
    assert repr(logged.log("DEBUG", "foo bar", exc_info=True)) == "log('DEBUG', 'foo bar', exc_info=True)"
    assert repr(logged.log("DEBUG", "foo bar", name="tests")) == "log('DEBUG', 'foo bar', name='tests')"
    assert repr(logged.debug("foo bar")) == "log('DEBUG', 'foo bar')"
    assert repr(logged.info("foo bar")) == "log('INFO', 'foo bar')"
    assert repr(logged.warning("foo bar")) == "log('WARNING', 'foo bar')"
    assert repr(logged.error("foo bar")) == "log('ERROR', 'foo bar')"
    assert repr(logged.critical("foo bar")) == "log('CRITICAL', 'foo bar')"


def test_matcher_logged_str() -> None:
    assert str(logged.log(..., ...)) == "[...] ..."
    assert str(logged.log(10, "foo bar")) == "[Level 10] foo bar"
    assert str(logged.log("DEBUG", "foo bar")) == "[DEBUG] foo bar"
    assert str(logged.log("DEBUG", "foo bar", CustomMatcher())) == "[DEBUG] foo bar [CustomMatcher()]"
    assert str(logged.log("DEBUG", "foo bar", exc_info=True)) == "[DEBUG] foo bar [exc_info=True]"
    assert str(logged.log("DEBUG", "foo bar", name="tests")) == "[DEBUG] foo bar [name='tests']"
    assert str(logged.debug("foo bar")) == "[DEBUG] foo bar"
    assert str(logged.info("foo bar")) == "[INFO] foo bar"
    assert str(logged.warning("foo bar")) == "[WARNING] foo bar"
    assert str(logged.error("foo bar")) == "[ERROR] foo bar"
    assert str(logged.critical("foo bar")) == "[CRITICAL] foo bar"


def test_matcher_logged_reduce_level_ellipsis() -> None:
    assert_reduce(
        logged.log(..., "foo bar"),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "foo bar"),  # Matching.
    )


def test_matcher_logged_reduce_level_str() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar"),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("DEBUG", "foo bar"),  # Non-matching.
        Captured("INFO", "foo bar"),  # Matching.
    )


def test_matcher_logged_reduce_level_int() -> None:
    assert_reduce(
        logged.log(20, "foo bar"),
        Captured("INFO", "foo bar"),  # Non-matching (needs levelno).
        Captured("INFO", "foo bar", levelno=20),  # Matching.
    )


def test_matcher_logged_reduce_custom() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", CustomMatcher()),
        Captured("INFO", "foo bar"),  # Matching.
    )


def test_matcher_logged_reduce_exc_info_none() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", exc_info=None),
        Captured("INFO", "foo bar"),  # Non-matching (needs exc_info).
        Captured("INFO", "foo bar", exc_info=ExampleException("foo")),  # Non-matching (needs None exc_info).
        Captured("INFO", "foo bar", exc_info=None),  # Matching.
    )


def test_matcher_logged_reduce_exc_info_false() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", exc_info=False),
        Captured("INFO", "foo bar"),  # Non-matching (needs exc_info).
        Captured("INFO", "foo bar", exc_info=ExampleException("foo")),  # Non-matching (needs None exc_info).
        Captured("INFO", "foo bar", exc_info=None),  # Matching.
    )


def test_matcher_logged_reduce_exc_info_exception() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", exc_info=ExampleException("foo")),
        Captured("INFO", "foo bar"),  # Non-matching (needs exc_info).
        Captured("INFO", "foo bar", exc_info=None),  # Non-matching (needs not-None exc_info).
        Captured("INFO", "foo bar", exc_info=ExampleException("bar")),  # Non-matching (needs matching exc_info).
        Captured("INFO", "foo bar", exc_info=ExampleException("foo")),  # Matching.
    )


def test_matcher_logged_reduce_exc_info_true() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", exc_info=True),
        Captured("INFO", "foo bar"),  # Non-matching (needs exc_info).
        Captured("INFO", "foo bar", exc_info=None),  # Non-matching (needs not-None exc_info).
        Captured("INFO", "foo bar", exc_info=ExampleException("foo")),  # Matching.
    )


def test_matcher_logged_reduce_name_none() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", name=None),
        Captured("INFO", "foo bar"),  # Non-matching (needs name).
        Captured("INFO", "foo bar", name=None),  # Matching.
    )


def test_matcher_logged_reduce_name_str() -> None:
    assert_reduce(
        logged.log("INFO", "foo bar", name="tests"),
        Captured("INFO", "foo bar"),  # Non-matching (needs name).
        Captured("INFO", "foo bar", name="tests"),  # Matching.
    )


def test_ordered_all_logged_repr() -> None:
    # Composed `Logged` are flattened from the left.
    assert (
        repr((logged.info("foo") >> logged.info("bar")) >> logged.info("baz"))
        == "(log('INFO', 'foo') >> log('INFO', 'bar') >> log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the right.
    assert (
        repr(logged.info("foo") >> (logged.info("bar") >> logged.info("baz")))
        == "(log('INFO', 'foo') >> log('INFO', 'bar') >> log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the left and right.
    assert (
        repr((logged.info("foo") >> logged.info("bar")) >> (logged.info("baz") >> logged.info("bat")))
        == "(log('INFO', 'foo') >> log('INFO', 'bar') >> log('INFO', 'baz') >> log('INFO', 'bat'))"
    )


def test_ordered_all_logged_str() -> None:
    assert str(logged.info("foo") >> logged.info("bar")) == lines(
        "[INFO] foo",
        "[INFO] bar",
    )
    # Indentation is sane with multiple nested composed `Logged`.
    assert str(
        (logged.info("foo1") & logged.info("foo2"))
        >> (
            (logged.info("bar1a") | logged.info("bar1b"))
            & ((logged.info("bar2a1") >> logged.info("bar2a2")) | (logged.info("bar2b1") >> logged.info("bar2b2")))
        )
    ) == lines(
        "Unordered:",
        "- [INFO] foo1",
        "- [INFO] foo2",
        "Unordered:",
        "- Any:",
        "  - [INFO] bar1a",
        "  - [INFO] bar1b",
        "- Any:",
        "  - [INFO] bar2a1",
        "    [INFO] bar2a2",
        "  - [INFO] bar2b1",
        "    [INFO] bar2b2",
    )


def test_ordered_all_logged_reduce() -> None:
    assert_reduce(
        logged.info("foo") >> logged.info("bar") >> logged.info("baz"),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "baz"),  # Non-matching.
        Captured("INFO", "bar"),  # Non-matching.
        Captured("INFO", "foo"),  # Matching.
        Captured("INFO", "foo"),  # Non-matching.
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "baz"),  # Matching.
    )
    assert_reduce(
        (logged.info("foo1") & logged.info("foo2")) >> (logged.info("bar1") & logged.info("bar2")),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "bar2"),  # Non-matching.
        Captured("INFO", "foo2"),  # Matching.
        Captured("INFO", "bar1"),  # Non-matching.
        Captured("INFO", "foo1"),  # Matching.
        Captured("INFO", "bar2"),  # Matching.
        Captured("INFO", "bar1"),  # Matching.
    )


def test_unordered_all_logged_repr() -> None:
    # Composed `Logged` are flattened from the left.
    assert (
        repr((logged.info("foo") & logged.info("bar")) & logged.info("baz"))
        == "(log('INFO', 'foo') & log('INFO', 'bar') & log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the right.
    assert (
        repr(logged.info("foo") & (logged.info("bar") & logged.info("baz")))
        == "(log('INFO', 'foo') & log('INFO', 'bar') & log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the left and right.
    assert (
        repr((logged.info("foo") & logged.info("bar")) & (logged.info("baz") & logged.info("bat")))
        == "(log('INFO', 'foo') & log('INFO', 'bar') & log('INFO', 'baz') & log('INFO', 'bat'))"
    )


def test_unordered_all_logged_str() -> None:
    assert str(logged.info("foo") & logged.info("bar")) == lines(
        "Unordered:",
        "- [INFO] foo",
        "- [INFO] bar",
    )
    # Indentation is sane with multiple nested composed `Logged`.
    assert str(
        (logged.info("foo1") >> logged.info("foo2"))
        & (
            (logged.info("bar1a") | logged.info("bar1b"))
            >> ((logged.info("bar2a1") >> logged.info("bar2a2")) | (logged.info("bar2b1") >> logged.info("bar2b2")))
        )
    ) == lines(
        "Unordered:",
        "- [INFO] foo1",
        "  [INFO] foo2",
        "- Any:",
        "  - [INFO] bar1a",
        "  - [INFO] bar1b",
        "  Any:",
        "  - [INFO] bar2a1",
        "    [INFO] bar2a2",
        "  - [INFO] bar2b1",
        "    [INFO] bar2b2",
    )


def test_unordered_all_logged_reduce() -> None:
    assert_reduce(
        logged.info("foo") & logged.info("bar") & logged.info("baz"),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "baz"),  # Matching.
        Captured("INFO", "baz"),  # Non-matching.
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "foo"),  # Matching.
    )
    assert_reduce(
        (logged.info("foo1") >> logged.info("foo2")) & (logged.info("bar1") >> logged.info("bar2")),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "bar2"),  # Non-matching.
        Captured("INFO", "foo2"),  # Non-matching.
        Captured("INFO", "bar1"),  # Matching.
        Captured("INFO", "foo1"),  # Matching.
        Captured("INFO", "foo2"),  # Matching.
        Captured("INFO", "bar2"),  # Matching.
    )


def test_unordered_all_logged_reduce_ambiguous() -> None:
    # The first "foo" can reduce either logged item, but only reducing the second leads to a full reduction.
    assert_reduce(
        logged.info("foo") & (logged.info("foo") >> logged.info("bar")),
        Captured("INFO", "foo"),  # Matching.
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "foo"),  # Matching.
    )
    # The first "bar" can finish the first logged item or start the second, but only starting the second leads to a
    # full reduction.
    assert_reduce(
        (logged.info("foo") >> logged.info("bar")) & (logged.info("bar") >> logged.info("baz")),
        Captured("INFO", "foo"),  # Matching.
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "baz"),  # Matching.
        Captured("INFO", "foo"),  # Non-matching.
        Captured("INFO", "bar"),  # Matching.
    )


def test_unordered_all_logged_reduce_alternatives() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    baz = logged.info("baz")
    # Every logged item that can be reduced becomes an alternative.
    assert (foo & (foo >> bar)).reduce(Captured("INFO", "foo")) == _AlternativesLogged((foo >> bar, foo & bar))
    # Equal logged items are interchangeable, so only the first is reduced.
    assert (foo & foo & foo).reduce(Captured("INFO", "foo")) == foo & foo
    assert ((foo >> bar) & (foo >> bar)).reduce(Captured("INFO", "foo")) == bar & (foo >> bar)
    # Equal logged items are interchangeable even when they are not the same object.
    assert (logged.info("foo") & logged.info("foo")).reduce(Captured("INFO", "foo")) == logged.info("foo")
    # A `|` logged item is a single alternative, so it is not flattened.
    assert (foo & (foo | bar)).reduce(Captured("INFO", "foo")) == _AlternativesLogged((foo | bar, foo))
    # Reducing the logged items in a different order leads to the same partial match, so the duplicate is dropped.
    reduced = ((foo >> bar) & (foo >> baz)).reduce(Captured("INFO", "foo"))
    assert reduced == _AlternativesLogged((bar & (foo >> baz), (foo >> bar) & baz))
    assert reduced.reduce(Captured("INFO", "foo")) == bar & baz


def test_unordered_all_logged_reduce_alternatives_nested() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    baz = logged.info("baz")
    bat = logged.info("bat")
    reduced = ((foo >> bar) & (foo >> baz) & (foo >> bat)).reduce(Captured("INFO", "foo"))
    assert reduced == _AlternativesLogged(
        (
            bar & (foo >> baz) & (foo >> bat),
            (foo >> bar) & baz & (foo >> bat),
            (foo >> bar) & (foo >> baz) & bat,
        )
    )
    # Alternatives that are ambiguous again are flattened, and duplicate alternatives are dropped.
    reduced = reduced.reduce(Captured("INFO", "foo"))
    assert reduced == _AlternativesLogged(
        (
            bar & baz & (foo >> bat),
            bar & (foo >> baz) & bat,
            (foo >> bar) & baz & bat,
        )
    )
    assert reduced.reduce(Captured("INFO", "foo")) == bar & baz & bat


def test_unordered_all_logged_reduce_nested() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    baz = logged.info("baz")
    bat = logged.info("bat")
    # A logged item that is reduced to a `&` is flattened.
    assert (bat & (foo >> (bar & baz))).reduce(Captured("INFO", "foo")) == bat & bar & baz


def test_unordered_all_logged_reduce_unhashable() -> None:
    # Matchers are not always hashable, so logged items fall back to being hashed by identity.
    exc = ExampleException("boom")
    foo = logged.error("foo", exc_info=exc)
    assert (foo & foo & foo).reduce(Captured("ERROR", "foo", exc_info=exc)) == foo & foo
    # Equal logged items that are not the same object are not found, so each is reduced.
    other_foo = logged.error("foo", exc_info=exc)
    assert (foo & other_foo).reduce(Captured("ERROR", "foo", exc_info=exc)) == _AlternativesLogged((other_foo, foo))


def test_any_logged_repr() -> None:
    # Composed `Logged` are flattened from the left.
    assert (
        repr((logged.info("foo") | logged.info("bar")) | logged.info("baz"))
        == "(log('INFO', 'foo') | log('INFO', 'bar') | log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the right.
    assert (
        repr(logged.info("foo") | (logged.info("bar") | logged.info("baz")))
        == "(log('INFO', 'foo') | log('INFO', 'bar') | log('INFO', 'baz'))"
    )
    # Composed `Logged` are flattened from the left and right.
    assert (
        repr((logged.info("foo") | logged.info("bar")) | (logged.info("baz") | logged.info("bat")))
        == "(log('INFO', 'foo') | log('INFO', 'bar') | log('INFO', 'baz') | log('INFO', 'bat'))"
    )


def test_any_logged_str() -> None:
    assert str(logged.info("foo") | logged.info("bar")) == lines(
        "Any:",
        "- [INFO] foo",
        "- [INFO] bar",
    )
    # Indentation is sane with multiple nested composed `Logged`.
    assert str(
        (logged.info("foo1") >> logged.info("foo2"))
        | (
            (logged.info("bar1a") & logged.info("bar1b"))
            >> ((logged.info("bar2a1") >> logged.info("bar2a2")) & (logged.info("bar2b1") >> logged.info("bar2b2")))
        )
    ) == lines(
        "Any:",
        "- [INFO] foo1",
        "  [INFO] foo2",
        "- Unordered:",
        "  - [INFO] bar1a",
        "  - [INFO] bar1b",
        "  Unordered:",
        "  - [INFO] bar2a1",
        "    [INFO] bar2a2",
        "  - [INFO] bar2b1",
        "    [INFO] bar2b2",
    )


def test_any_logged_reduce() -> None:
    assert_reduce(
        logged.info("foo") | logged.info("bar") | logged.info("baz"),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "bar"),  # Matching.
    )
    assert_reduce(
        (logged.info("foo1") >> logged.info("foo2")) | (logged.info("bar1") >> logged.info("bar2")),
        Captured("INFO", "boom!"),  # Non-matching.
        Captured("INFO", "bar2"),  # Non-matching.
        Captured("INFO", "foo2"),  # Non-matching.
        Captured("INFO", "bar1"),  # Matching.
        Captured("INFO", "foo1"),  # Matching.
        Captured("INFO", "foo2"),  # Matching.
    )


def test_any_logged_shared_prefix() -> None:
    start = logged.info("Started")
    assert_reduce(
        (start >> logged.info("Completed")) | (start >> logged.error("Failed")),
        Captured("INFO", "Started"),
        Captured("ERROR", "Failed"),
    )


def test_any_logged_full_match_after_partial_match() -> None:
    assert_reduce(
        (logged.info("Started") >> logged.info("Completed")) | logged.info("Started"),
        Captured("INFO", "Started"),
    )


def test_any_logged_reduce_ambiguous() -> None:
    # The first "bar" can finish the first `&` logged item or start the second, but only starting the second leads to a
    # full reduction.
    assert_reduce(
        (logged.info("foo") >> logged.info("bat"))
        | ((logged.info("foo") >> logged.info("bar")) & (logged.info("bar") >> logged.info("baz"))),
        Captured("INFO", "foo"),  # Matching.
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "baz"),  # Matching.
        Captured("INFO", "foo"),  # Non-matching.
        Captured("INFO", "bar"),  # Matching.
    )


def test_alternatives_logged_repr() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    # Only the first alternative is shown, which is the one a greedy match would have picked.
    assert repr((foo & (foo >> bar)).reduce(Captured("INFO", "foo"))) == "(log('INFO', 'foo') >> log('INFO', 'bar'))"


def test_alternatives_logged_str() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    baz = logged.info("baz")
    # Only the first alternative is shown, which is the one a greedy match would have picked.
    assert str((foo & (foo >> bar)).reduce(Captured("INFO", "foo"))) == lines(
        "[INFO] foo",
        "[INFO] bar",
    )
    # Indentation is sane when nested in a composed `Logged`.
    assert str((baz & ((foo & (foo >> bar)) >> baz)).reduce(Captured("INFO", "foo"))) == lines(
        "Unordered:",
        "- [INFO] baz",
        "- [INFO] foo",
        "  [INFO] bar",
        "  [INFO] baz",
    )


def test_alternatives_logged_reduce() -> None:
    foo = logged.info("foo")
    bar = logged.info("bar")
    reduced = (foo & (foo >> bar)).reduce(Captured("INFO", "foo"))
    assert reduced == _AlternativesLogged((foo >> bar, foo & bar))
    # A non-matching captured item does not reduce any alternative.
    assert reduced.reduce(Captured("INFO", "boom!")) is reduced
    # A captured item can reduce a single alternative.
    assert reduced.reduce(Captured("INFO", "bar")) == _AlternativesLogged((foo >> bar, foo))
    # A captured item can reduce several alternatives, and duplicate alternatives are dropped.
    assert reduced.reduce(Captured("INFO", "foo")) == bar
    # A captured item that fully reduces any alternative fully reduces them all.
    assert_reduce(
        reduced,
        Captured("INFO", "bar"),  # Matching.
        Captured("INFO", "foo"),  # Matching.
    )


def test_logged_mul_repr() -> None:
    assert repr(logged.info("foo") * 1) == "log('INFO', 'foo')"
    assert repr(1 * logged.info("foo")) == "log('INFO', 'foo')"
    assert repr(logged.info("foo") * True) == "log('INFO', 'foo')"
    assert repr(True * logged.info("foo")) == "log('INFO', 'foo')"
    assert repr(logged.info("foo") * 3) == "(log('INFO', 'foo') >> log('INFO', 'foo') >> log('INFO', 'foo'))"
    assert repr(3 * logged.info("foo")) == "(log('INFO', 'foo') >> log('INFO', 'foo') >> log('INFO', 'foo'))"
    # Repeating an ordered composition flattens `_OrderedAllLogged`.
    assert repr((logged.info("Poll started") >> logged.info("Poll finished")) * 2) == (
        "(log('INFO', 'Poll started') >> log('INFO', 'Poll finished') "
        ">> log('INFO', 'Poll started') >> log('INFO', 'Poll finished'))"
    )


def test_logged_mul_reduce() -> None:
    assert_reduce(
        (logged.info("Poll started") >> logged.info("Poll finished")) * 3,
        Captured("INFO", "Poll started"),
        Captured("INFO", "Poll finished"),
        Captured("INFO", "Poll started"),
        Captured("INFO", "Poll finished"),
        Captured("INFO", "Poll started"),
        Captured("INFO", "Poll finished"),
    )


def test_logged_mul_value_fail() -> None:
    with pytest.raises(ValueError) as ex:
        _ = logged.info("foo") * 0
    assert str(ex.value) == "Invalid count: 0"
    with pytest.raises(ValueError) as ex:
        _ = logged.info("foo") * -2
    assert str(ex.value) == "Invalid count: -2"
    with pytest.raises(ValueError) as ex:
        _ = 0 * logged.info("foo")
    assert str(ex.value) == "Invalid count: 0"
    with pytest.raises(ValueError) as ex:
        _ = logged.info("foo") * False
    assert str(ex.value) == "Invalid count: False"


def test_logged_mul_type_fail() -> None:
    with pytest.raises(TypeError) as ex:
        _ = logged.info("foo") * "2"  # type: ignore[operator]
    assert str(ex.value) == "Invalid count: '2'"
    with pytest.raises(TypeError) as ex:
        _ = "2" * logged.info("foo")  # type: ignore[operator]
    assert str(ex.value) == "Invalid count: '2'"
