"""What a verb would do at a place, compared before anything is written.

The rules are those of the frozen `Plan` model. An entry is compared with what the
target would hold of the source after the verb, never with the source itself, so
what a host cannot hold does not differ for ever. `relation` and `action` work on
concept → value mappings, as `hatch.ir.move` does; `plan_entry` joins them to specs.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel

from hatch.ir.move import (
    UNSET,
    Carriage,
    Concepts,
    Universe,
    align_headers,
    blocked,
    concepts_of,
    spec_from,
    transfer,
    transport_path,
)
from hatch.ir.types import (
    Action,
    ConceptLoss,
    ConceptPath,
    EntryPlan,
    Inexpressible,
    Location,
    Place,
    PlacePlan,
    Refusal,
    Relation,
    ServerSpec,
    Undecodable,
    Verb,
    equal_as_json,
)

# `merge` keeps what the source leaves unset or its host cannot hold; `exact` does not
Mode = Literal["merge", "exact"]

# What the target reads back of an entry written to it, and what writing it loses
type ReadBack[E] = tuple[E, tuple[ConceptLoss, ...]] | Inexpressible
Hold = Callable[[Concepts], ReadBack[Concepts]]


def _hold_all(concepts: Concepts) -> ReadBack[Concepts]:
    return concepts, ()


@dataclass(frozen=True, kw_only=True)
class Target:
    """Where entries are written, and the host they come from.

    What it holds after a write is always `move.transfer`'s result. A profile's
    carriage is `move.IDENTITY`, on either side.
    """

    universe: Universe
    source_carriage: Carriage
    target_carriage: Carriage


@dataclass(frozen=True, kw_only=True)
class Comparison:
    """A relation, and what it was computed from.

    `held` is what the target would hold, `None` when nothing can be written.
    `changed` and `losses` are those of `EntryPlan`.
    """

    relation: Relation
    held: Concepts | None = None
    changed: tuple[ConceptPath, ...] = ()
    losses: tuple[ConceptLoss, ...] = ()


def mode_of(verb: Verb, *, replace: bool = False) -> Mode:
    """How a verb writes: only `apply` and `save` can replace."""
    return "exact" if replace and verb in ("apply", "save") else "merge"


def relation(
    target: Target,
    mode: Mode,
    hold: Hold = _hold_all,
    *,
    left: Concepts | Undecodable | None,
    right: Concepts | Undecodable | None,
) -> Comparison:
    """Compare what the target would hold of `left` with what it holds, `right`.

    At least one side is an entry. Two sides whose headers differ by case alone are
    the same; a header that `right` spells twice loses a spelling, which is a change.
    """
    if left is None:
        return Comparison(relation=Relation.ONLY_RIGHT)
    if isinstance(left, Undecodable):
        return Comparison(relation=Relation.INEXPRESSIBLE)
    decoded = isinstance(right, Mapping)
    aligned = align_headers(target=right, source=left) if decoded else {}
    held, losses = _written(target, left, aligned if mode == "merge" else {}, hold)
    if held is None:
        return Comparison(relation=Relation.INEXPRESSIBLE, losses=losses)
    if not decoded:
        only_left = right is None
        return Comparison(
            relation=Relation.ONLY_LEFT if only_left else Relation.DIFFERS,
            held=held,
            losses=losses,
        )
    before = aligned | _spelled_again(right, aligned)
    same = equal_as_json(before, held)
    return Comparison(
        relation=Relation.SAME if same else Relation.DIFFERS,
        held=held,
        changed=() if same else _changed(target.universe, before, held),
        losses=losses,
    )


def _written(
    target: Target, source: Concepts, entry: Concepts, hold: Hold
) -> tuple[Concepts | None, tuple[ConceptLoss, ...]]:
    """What the target holds of `source` written onto `entry`, and the losses.

    An empty `entry` is none, and gives the source as the target carries it.
    """
    universe, carriage = target.universe, target.target_carriage
    moved = transfer(
        universe,
        source_carriage=target.source_carriage,
        target_carriage=carriage,
        target_entry=entry,
        source_entry=source,
    )
    losses: dict[ConceptPath, ConceptLoss] = {}
    if moved.losses:
        # The moved entry no longer has these concepts: only the source tells why
        _, stated = _read_back(hold(source))
        reasons = {loss.concept: loss for loss in stated}
        transport = source.get(universe.transport, UNSET)
        for concept in moved.losses:
            path = _path(universe, concept, transport, carriage.shown(transport))
            losses[path] = reasons.get(path) or ConceptLoss(
                concept=path, reason="the target cannot hold it"
            )
    if blocked(universe, carriage, source):
        return None, tuple(losses.values())
    held, stated = _read_back(hold(moved.concepts))
    if held is not None:  # A host may spell a header its own way
        held = align_headers(target=held, source=source)
    for loss in stated:
        # A value of the target's own is no loss of the source: it is in `changed`
        of_target = loss.concept in moved.concepts and loss.concept not in source
        if held is None or not of_target:
            losses.setdefault(loss.concept, loss)
    return held, tuple(losses.values())


def _read_back(
    outcome: ReadBack[Concepts],
) -> tuple[Concepts | None, tuple[ConceptLoss, ...]]:
    if isinstance(outcome, Inexpressible):
        return None, outcome.losses
    return outcome


def _path(
    universe: Universe, concept: ConceptPath, before: Any, after: Any
) -> ConceptPath:
    """The field that `concept` is, which for the transport depends on the values."""
    return transport_path(before, after) if concept == universe.transport else concept


def _changed(
    universe: Universe, before: Concepts, after: Concepts
) -> tuple[ConceptPath, ...]:
    """The concepts with another value after than before, in IR order."""
    return tuple(
        _path(universe, concept, old, new)
        for concept in universe.concepts
        if (concept in before or concept in after)
        and not equal_as_json(
            old := before.get(concept, UNSET), new := after.get(concept, UNSET)
        )
    )


def _spelled_again(entry: Concepts, aligned: Concepts) -> dict[ConceptPath, Any]:
    """The concepts that `align_headers` merged into another spelling of the same."""
    respelled = {path.lower() for path in aligned if path not in entry}
    again = {}
    for path, value in entry.items():
        if path in aligned:
            continue
        if path.lower() in respelled:  # The first one only changed its spelling
            respelled.remove(path.lower())
        else:
            again[path] = value
    return again


def action(
    verb: Verb,
    compared: Comparison,
    *,
    present: bool,
    replace: bool = False,
    force: bool = False,
) -> Action[Concepts]:
    """What a verb does to an entry; `present` says whether the target has it.

    `replace` concerns `save`, which then removes the entries only the target has;
    `apply --replace` removes none. `force` concerns `unapply`.
    """
    match verb, compared.relation:
        case "diff", _:
            kind = "none"
        case "remove", Relation.ONLY_RIGHT:
            kind = "none"  # An entry nobody named
        case "remove", _:
            kind = "remove" if present else "none"
        case _, Relation.INEXPRESSIBLE:
            kind = "skip"
        case "unapply", Relation.SAME:
            kind = "remove"
        case "unapply", Relation.DIFFERS if force:
            kind = "remove"
        case "save", Relation.ONLY_RIGHT if replace:
            kind = "remove"
        case "apply" | "add" | "save", Relation.ONLY_LEFT | Relation.DIFFERS:
            return Action(kind="put", spec=compared.held)
        case _:
            kind = "none"
    return Action(kind=kind)


def plan_entry[S: BaseModel](
    spec_type: type[S],
    verb: Verb,
    name: str,
    target: Target,
    hold: Hold = _hold_all,
    *,
    left: S | Undecodable | None,
    right: S | Undecodable | None,
    replace: bool = False,
    force: bool = False,
    refused: str | None = None,
) -> EntryPlan[S]:
    """Plan one entry of a place; `note` says why a side could not be used.

    `refused` is why the target cannot have the source's entry under this name.
    """
    if refused is None:
        mode = mode_of(verb, replace=replace)
        compared = relation(
            target, mode, hold, left=_concepts(left), right=_concepts(right)
        )
    else:
        compared = Comparison(relation=Relation.INEXPRESSIBLE)
    done = action(
        verb, compared, present=right is not None, replace=replace, force=force
    )
    reasons = [side.reason for side in (left, right) if isinstance(side, Undecodable)]
    return EntryPlan[spec_type](
        name=name,
        left=left,
        right=right,
        relation=compared.relation,
        changed=compared.changed,
        losses=compared.losses,
        action=Action[spec_type](
            kind=done.kind,
            spec=None if done.spec is None else spec_from(spec_type, done.spec),
        ),
        note=refused or next(iter(reasons), None),
    )


def _concepts(side: BaseModel | None) -> Concepts | Undecodable | None:
    if side is None or isinstance(side, Undecodable):
        return side
    return concepts_of(side)


@dataclass(frozen=True)
class PlanNames:
    """The names a plan lists.

    `sources` has every name the target holds or would hold, in order, with the
    source names that become it: none when only the target has it, and several when
    they collide. `refused` has the source names that the target cannot hold.
    """

    sources: dict[str, tuple[str, ...]]
    refused: dict[str, Refusal]


def plan_names(
    native_name: Callable[[str], str | Refusal],
    *,
    left: Iterable[str],
    right: Iterable[str],
) -> PlanNames:
    """List every name of either side once, the source's by what they become."""
    sources: dict[str, list[str]] = {name: [] for name in right}
    refused = {}
    for name in left:
        native = native_name(name)
        if isinstance(native, Refusal):
            refused[name] = native
        else:
            sources.setdefault(native, []).append(name)
    return PlanNames({name: tuple(sources[name]) for name in sorted(sources)}, refused)


def plan_place[S: BaseModel](
    verb: Verb,
    *,
    place: Place,
    location: Location,
    exists: bool,
    left: Mapping[str, S | Undecodable],
    right: Mapping[str, S | Undecodable],
    target: Target,
    native_name: Callable[[str], str | Refusal],
    hold: Callable[[str, S], ReadBack[S]],
    replace: bool = False,
    force: bool = False,
    spec_type: type[S] = ServerSpec,
) -> tuple[PlacePlan, tuple[Refusal, ...]]:
    """Plan a verb at one place that was read, its entries in name order.

    `hold(name, spec)` is what the target reads back of `spec` written under `name`,
    a name of the target's, with what writing it loses. A source name that is
    refused, or that becomes the same as another, is an entry `!` and a `Refusal`;
    the others go on.

    A name can be listed twice: when a source name is refused and the target holds
    an entry of that name, the plan has one entry `!` and one `·`. Do not key the
    entries by name.
    """
    names = plan_names(native_name, left=left, right=right)
    refusals = [
        Refusal(reason=refusal.reason, place=place, name=name)
        for name, refusal in names.refused.items()
    ]

    def entry(
        name: str,
        source: S | Undecodable | None,
        held: S | Undecodable | None,
        refused: str | None = None,
    ) -> EntryPlan[S]:
        return plan_entry(
            spec_type,
            verb,
            name,
            target,
            _bound(hold, name, spec_type),
            left=source,
            right=held,
            replace=replace,
            force=force,
            refused=refused,
        )

    entries = []
    for name, sources in names.sources.items():
        held = right.get(name)
        if len(sources) > 1:
            listed = ", ".join(f"'{source}'" for source in sources)
            reason = f"{listed} have one name on the target, '{name}'"
            refusals += [
                Refusal(reason=reason, place=place, name=source) for source in sources
            ]
            entries.append(entry(name, None, held, reason))
            continue
        planned = entry(name, left[sources[0]] if sources else None, held)
        if sources and sources[0] != name:
            renamed = ConceptLoss(
                concept="name", reason=f"the target calls '{sources[0]}' '{name}'"
            )
            planned = planned.model_copy(update={"losses": (renamed, *planned.losses)})
        entries.append(planned)
    entries += [
        entry(name, left[name], None, refusal.reason)
        for name, refusal in names.refused.items()
    ]
    return (
        PlacePlan(
            place=place,
            location=location,
            exists=exists,
            entries=tuple(sorted(entries, key=lambda entry: entry.name)),
        ),
        tuple(refusals),
    )


def _bound[S: BaseModel](
    hold: Callable[[str, S], ReadBack[S]],
    name: str,
    spec_type: type[S],
) -> Hold:
    """`hold` of one name, on concepts."""

    def held(concepts: Concepts) -> ReadBack[Concepts]:
        outcome = hold(name, spec_from(spec_type, concepts))
        if isinstance(outcome, Inexpressible):
            return outcome
        spec, losses = outcome
        return concepts_of(spec), losses

    return held


def exit_code(places: Iterable[PlacePlan]) -> int:
    """`diff`'s exit code: how the two sides, as sets of entries, relate.

    0 equal, 1 left inside right, 3 right inside left, 4 overlap, 5 disjoint. A name
    on both sides is an overlap, whatever its content. A place that could not be read
    counts for nothing here: the caller exits 2.
    """
    left = right = both = False
    for entry in (entry for place in places for entry in place.entries):
        held = entry.right is not None
        left |= entry.relation not in (Relation.SAME, Relation.ONLY_RIGHT)
        right |= held and entry.relation is not Relation.SAME
        both |= held and entry.relation is not Relation.ONLY_RIGHT
    if left and right:
        return 4 if both else 5
    if left:
        return 3
    return 1 if right else 0
