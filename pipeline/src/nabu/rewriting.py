"""A scheme's readings rewritten: into IPA, Latin letters, their words' spelling or citation form,
or got from a written word. The rules are Katantra's (packages/katantra/schemes/<id>.yaml,
`rewrites`; its spec/rules.md), run by its engine through core-cli's `rewrite`, never here."""

from __future__ import annotations

import atexit
import os
import threading
from functools import lru_cache
from typing import Any

from nabu.corecli import CoreCli
from nabu.schema.models import ReadingScheme

#: What a scheme may state: `ReadingScheme.rewrites`' keys.
IPA, LATIN, SPELLING, CITATION, READING = "ipa", "latin", "spelling", "citation", "reading"


class RewriteError(ValueError):
    """A text the rules do not take, and why: a letter the scheme does not have, a vowel whose
    length is unmarked."""


# One core-cli for a process's readings, started at the first and kept: these are asked for a word
# at a time, deep in code that has no core-cli of its own. A forked child starts its own.
_lock = threading.Lock()
_shared: tuple[int, CoreCli] | None = None


def _core() -> CoreCli:
    global _shared
    if _shared is None or _shared[0] != os.getpid() or _shared[1].process.poll() is not None:
        cli = CoreCli()
        atexit.register(cli.close)
        _shared = (os.getpid(), cli)
    return _shared[1]


def _ask(text: str, **how: Any) -> str:
    with _lock:
        ok, value = _core().try_result("rewrite", text=text, **how)
    if not ok:
        raise RewriteError(str(value))
    return str(value)


def states(scheme: ReadingScheme, to: str) -> bool:
    """Whether the scheme says how its readings are rewritten so."""
    return scheme.rewrites is not None and getattr(scheme.rewrites, to) is not None


@lru_cache(maxsize=1 << 16)
def rewrite(scheme: str, to: str, text: str, take: tuple[str, ...] = ()) -> str:
    """`text` rewritten as the scheme states for `to`; `take`: ids of alternatives. RewriteError
    where it cannot be."""
    return _ask(text, scheme=scheme, to=to, take=list(take))


def by_statement(statement: dict[str, Any], text: str) -> str:
    """`text` rewritten by rules given whole (nabu/audio/phonemes.yaml)."""
    return _ask(text, statement=statement)
