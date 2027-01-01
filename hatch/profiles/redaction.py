"""What saving a host's server into a profile does with its secrets.

`save` is `put` after `redact`: where the host holds a literal secret, the entry
merged is not the host's own but one that refuses it, keeps the profile's
reference or writes a new one. That rule is the frozen model's,
`__design__/profile_format/redaction/Redaction.lean`, and `save_concepts` runs it
on any concepts. Which places hold secrets, what a literal one is and how its
reference is named are N9 of `__reports__/future_direction/04-profile_format_v0.md`.

What is refused or noted names places, never values.
"""

import re
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Literal

from hatch.ir.move import (
    ENV,
    HEADERS,
    UNSET,
    Carriage,
    Concepts,
    Universe,
    align_headers,
    concepts_of,
    put,
    spec_from,
    universe_of,
)
from hatch.ir.types import (
    ConceptLoss,
    ConceptPath,
    EnvRef,
    Frozen,
    Lit,
    ServerSpec,
    Value,
    equal_as_json,
)
from hatch.profiles.store import drop_nulls

_ENV, _HEADERS = f"{ENV}.", f"{HEADERS}."
_CLIENT_SECRET = "oauth.client_secret"
# `PASSWORD`, `Authorization` and `Proxy-Authorization` match too
_SECRET_WORD = re.compile("TOKEN|SECRET|KEY|PASS|AUTH|CREDENTIAL", re.IGNORECASE)
_SCHEME = re.compile("(?:Bearer|Basic) +", re.IGNORECASE)
# `--api-key=x`, `TOKEN=x` or `Authorization: x`, as one argument
_ASSIGNMENT = re.compile(r"([\w.-]+)\s*[=:]\s*(.*)", re.DOTALL)
_QUERY = re.compile(r"[?&]([^=&#]+)=[^&#]")
_URL_PASSWORD = re.compile(r"//[^/?#@]*:[^/?#@]+@")


class SaveMode(StrEnum):
    """What to do with a literal secret that the profile does not hold."""

    PLAIN = "plain"
    REDACT = "redact"
    KEEP = "keep"


@dataclass(frozen=True)
class Secrets:
    """The facts about secrets that the rule takes as given.

    `secret(concept)` is whether the place holds secrets, never true of the
    transport. `literal(value)` is whether a value there has one in plain text.
    `derive(concept, value)` is the value with a reference instead: not a literal.
    """

    secret: Callable[[ConceptPath], bool]
    literal: Callable[[Any], bool]
    derive: Callable[[ConceptPath, Any], Any]


class SaveRefused(Frozen):
    """The concepts that stop a save; nothing is saved.

    `reason` is a full clause, as in `Refusal`.
    """

    concepts: tuple[ConceptPath, ...]
    reason: str


@dataclass(frozen=True)
class SavedConcepts:
    """A profile entry to write, and the places where redaction changed the host's."""

    concepts: dict[ConceptPath, Any]
    notes: tuple[ConceptPath, ...]


def redact(
    universe: Universe,
    secrets: Secrets,
    *,
    mode: SaveMode,
    source_carriage: Carriage,
    profile_entry: Concepts,
    host_entry: Concepts,
) -> dict[ConceptPath, Any] | SaveRefused:
    """The host's entry as it may enter the profile; an empty profile entry is none.

    The profile's value stays in every mode when it has no secret in plain text (a
    reference, or an empty value), and so does a literal that the profile already
    holds, as the host shows it. `mode` is about the others.
    """
    transport = host_entry.get(universe.transport, UNSET)
    redacted, new = dict(host_entry), []
    for concept in universe.concepts:
        value = host_entry.get(concept, UNSET)
        if value is UNSET or not secrets.secret(concept) or not secrets.literal(value):
            continue
        ours = profile_entry.get(concept, UNSET)
        if _sticks(secrets, ours):
            redacted[concept] = ours
        elif not equal_as_json(source_carriage.kept(transport, concept, ours), value):
            new.append(concept)
            if mode == SaveMode.REDACT:
                redacted[concept] = secrets.derive(concept, value)
    if new and mode == SaveMode.PLAIN:
        reason = "the host holds literal secrets that the profile does not"
        return SaveRefused(concepts=tuple(new), reason=reason)
    return redacted


def _sticks(secrets: Secrets, ours: Any) -> bool:
    """Whether the profile's value at a secret place stays: it has no plain secret."""
    return ours is not UNSET and not secrets.literal(ours)


def save_concepts(
    universe: Universe,
    secrets: Secrets,
    *,
    mode: SaveMode,
    replace: bool,
    source_carriage: Carriage,
    profile_entry: Concepts,
    host_entry: Concepts,
) -> SavedConcepts | SaveRefused:
    """The model's `save`: merge the redacted entry, or with `replace` copy it."""
    redacted = redact(
        universe,
        secrets,
        mode=mode,
        source_carriage=source_carriage,
        profile_entry=profile_entry,
        host_entry=host_entry,
    )
    if isinstance(redacted, SaveRefused):
        return redacted
    notes = tuple(
        concept
        for concept in universe.concepts
        if concept in host_entry
        and not equal_as_json(redacted[concept], host_entry[concept])
    )
    if replace:
        return SavedConcepts(redacted, notes)
    merged = put(
        universe,
        source_carriage=source_carriage,
        profile_entry=profile_entry,
        host_entry=redacted,
    )
    return SavedConcepts(merged.concepts, notes)


class SaveNote(Frozen):
    """Something to tell about a place of a saved server.

    `kept`: the profile's value, a reference or empty, stayed over a literal of the
    host. `redacted`: a reference took a literal's place, so its variable has to be
    set where the hosts run. `suspect`: the text looks like it holds a secret, and
    was saved as it is.
    """

    concept: ConceptPath
    kind: Literal["kept", "redacted", "suspect"]


class Saved(Frozen):
    """What a server of a profile becomes; `losses` are what no profile can hold."""

    spec: ServerSpec
    notes: tuple[SaveNote, ...] = ()
    losses: tuple[ConceptLoss, ...] = ()


def save(
    server: str,
    *,
    mode: SaveMode,
    replace: bool,
    source_carriage: Carriage,
    profile_entry: ServerSpec | None,
    host_entry: ServerSpec,
) -> Saved | SaveRefused:
    """Save a host's server over the profile's one, if it has one of that name.

    With `SaveMode.PLAIN` a refusal is about literal secrets, and with
    `SaveMode.REDACT` about places whose references would have one name.
    """
    theirs = concepts_of(host_entry)
    ours, specs = {}, [host_entry]
    if profile_entry is not None:
        ours = align_headers(target=concepts_of(profile_entry), source=theirs)
        specs.append(profile_entry)
    secrets = Secrets(
        secret=_is_secret_place,
        literal=is_literal_secret,
        derive=lambda concept, value: _derive(derived_name(server, concept), value),
    )
    outcome = save_concepts(
        universe_of(*specs),
        secrets,
        mode=mode,
        replace=replace,
        source_carriage=source_carriage,
        profile_entry=ours,
        host_entry=theirs,
    )
    if isinstance(outcome, SaveRefused):
        return outcome

    kept = {c for c in outcome.notes if _sticks(secrets, ours.get(c, UNSET))}
    redacted = [c for c in outcome.notes if c not in kept]
    if collision := _collision(server, redacted, outcome.concepts):
        return collision
    spec, losses = drop_nulls(spec_from(ServerSpec, outcome.concepts))
    notes = [
        SaveNote(concept=c, kind="kept" if c in kept else "redacted")
        for c in outcome.notes
    ]
    notes += [SaveNote(concept=c, kind="suspect") for c in _suspects(host_entry)]
    return Saved(spec=spec, notes=tuple(notes), losses=losses)


def _is_secret_place(concept: ConceptPath) -> bool:
    if concept.startswith(_HEADERS):
        name = concept.removeprefix(_HEADERS)
        return name.lower() == "cookie" or bool(_SECRET_WORD.search(name))
    if concept.startswith(_ENV):
        return bool(_SECRET_WORD.search(concept.removeprefix(_ENV)))
    return concept == _CLIENT_SECRET


def secret_places(spec: ServerSpec) -> tuple[ConceptPath, ...]:
    """The places of a server that hold secrets, literal or not."""
    return tuple(filter(_is_secret_place, concepts_of(spec)))


def is_literal_secret(value: Value) -> bool:
    """Whether a value of a secret place has a secret in plain text.

    The default of a reference is plain text too, and a scheme alone is no secret.
    """
    return _has_secret_text(_text(value))


def _has_secret_text(text: str) -> bool:
    scheme = _SCHEME.match(text)
    return len(text) > (scheme.end() if scheme else 0)


def _text(value: Value) -> str:
    """The plain text of a value, defaults included, as if its references were empty."""
    return "".join(
        part.text if isinstance(part, Lit) else getattr(part, "default", None) or ""
        for part in value
    )


def derived_name(server: str, concept: ConceptPath) -> str:
    """The variable that takes the place of a literal secret.

    A variable keeps its own name; the others start with the server's.
    """
    if concept.startswith(_ENV):
        words = concept.removeprefix(_ENV)
    elif concept == _CLIENT_SECRET:
        words = f"{server}_{concept}"
    else:
        words = f"{server}_{concept.removeprefix(_HEADERS)}"
    name = re.sub(r"[^A-Z0-9_]+", "_", words.upper())
    # No shell sets a variable that starts with a digit
    return f"_{name}" if name[0].isdigit() else name


def _derive(name: str, value: Value) -> Value:
    """A literal secret as a reference, after its scheme if it has one.

    When only defaults are plain text, the references stay and lose them.
    """
    first = value[0]
    scheme = _SCHEME.match(first.text) if isinstance(first, Lit) else None
    start = (Lit(text=scheme[0]),) if scheme else ()
    literals = [part.text for part in value if isinstance(part, Lit)]
    if _has_secret_text("".join(literals)):
        return (*start, EnvRef(var=name))
    return tuple(
        EnvRef(var=part.var) if isinstance(part, EnvRef) else part for part in value
    )


def _collision(
    server: str, redacted: list[ConceptPath], entry: Concepts
) -> SaveRefused | None:
    """The places that one variable would stand for, if a new reference is among them.

    An earlier save may have derived the other name, so all of the entry counts.
    """
    places = defaultdict(list)
    for concept, value in entry.items():
        if _is_secret_place(concept):
            name = derived_name(server, concept)
            if EnvRef(var=name) in value:
                places[name].append(concept)
    for name, sharing in places.items():
        if len(sharing) > 1 and not set(redacted).isdisjoint(sharing):
            reason = f"`${{{name}}}` would stand for the secrets of several places"
            return SaveRefused(concepts=tuple(sharing), reason=reason)
    return None


def _suspects(spec: ServerSpec) -> Iterator[ConceptPath]:
    """The concepts outside N9's places whose text looks like it holds a secret."""
    args = [_text(arg) for arg in getattr(spec.transport, "args", ())]
    if any(map(_names_a_secret, args, [*args[1:], ""])) or any(
        map(_url_holds_a_secret, args)
    ):
        yield "transport.args"
    if _url_holds_a_secret(_text(getattr(spec.transport, "url", ()))):
        yield "transport.url"


def _url_holds_a_secret(text: str) -> bool:
    """Whether a URL in the text has a password, or a query parameter named as one."""
    named = any(map(_SECRET_WORD.search, _QUERY.findall(text)))
    return named or bool(_URL_PASSWORD.search(text))


def _names_a_secret(arg: str, following: str) -> bool:
    """Whether an argument gives a secret, in itself or in the one after it."""
    if assignment := _ASSIGNMENT.fullmatch(arg):
        name, text = assignment.groups()
    elif arg.startswith("-") and not following.startswith("-"):
        name, text = arg, following
    else:
        return False
    return bool(_SECRET_WORD.search(name)) and _has_secret_text(text)
