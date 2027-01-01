"""G9: a literal secret never reaches a profile, or Hatch's output, unasked.

Consumer: everyone who saves from a host. Detection and derived names are R04's
N9 (`__reports__/future_direction/04-profile_format_v0.md`): a secret missed here
is in the user's git history, and a harmless value taken for one blocks the save.
Every expected place and reference is written by hand.
"""

from typing import NamedTuple

import pytest

from hatch.ir.move import IDENTITY, Carriage
from hatch.ir.types import HostId, OAuth, Remote, ServerSpec, Stdio, Value
from hatch.profiles.value_syntax import parse, render

SERVER = "io.github.acme/search"


def stdio(*args: str, **env: str) -> ServerSpec:
    values = {key: parse(text) for key, text in env.items()}
    transport = Stdio(command=parse("npx"), args=map(parse, args), env=values)
    return ServerSpec(transport=transport)


def remote(url: str = "https://x/mcp", secret: str | None = None, **headers: str):
    """A remote server; `_` in a header's name stands for `-`."""
    return ServerSpec(
        transport=Remote(
            protocol="http",
            url=parse(url),
            headers={k.replace("_", "-"): parse(v) for k, v in headers.items()},
        ),
        oauth=None if secret is None else OAuth(client_secret=parse(secret)),
    )


class Row(NamedTuple):
    """A host entry and what N9 says of it.

    `redacted` maps each place of a literal secret to the text `--redact` gives
    it, or to `None` when two derived names collide and the save is refused.
    `suspect` are the concepts that only warn, and `kept` the places where the
    profile's reference stays, with its text.
    """

    entry: ServerSpec
    redacted: dict[str, str | None] = {}
    suspect: tuple[str, ...] = ()
    profile: ServerSpec | None = None
    kept: dict[str, str] = {}


ENV, HEADERS = "transport.env.", "transport.headers."
AUTHORIZATION = "IO_GITHUB_ACME_SEARCH_AUTHORIZATION"

DETECTION_ROWS = {
    "each_word_of_n9_in_any_case": Row(
        stdio(
            GH_TOKEN="s3cr3t",
            client_secret="s3cr3t",
            ApiKey="s3cr3t",
            DB_PASSWORD="s3cr3t",
            SSHPASS="s3cr3t",
            auth="s3cr3t",
            AWS_CREDENTIALS="s3cr3t",
        ),
        {
            f"{ENV}GH_TOKEN": "${GH_TOKEN}",
            f"{ENV}client_secret": "${CLIENT_SECRET}",
            f"{ENV}ApiKey": "${APIKEY}",
            f"{ENV}DB_PASSWORD": "${DB_PASSWORD}",
            f"{ENV}SSHPASS": "${SSHPASS}",
            f"{ENV}auth": "${AUTH}",
            f"{ENV}AWS_CREDENTIALS": "${AWS_CREDENTIALS}",
        },
    ),
    "other_keys_hold_none": Row(stdio(LOG_LEVEL="s3cr3t", COOKIE="s3cr3t")),
    "headers": Row(
        remote(X_Api_Key="s3cr3t", cookie="s3cr3t", Proxy_Authorization="s3cr3t"),
        {
            f"{HEADERS}X-Api-Key": "${IO_GITHUB_ACME_SEARCH_X_API_KEY}",
            f"{HEADERS}cookie": "${IO_GITHUB_ACME_SEARCH_COOKIE}",
            f"{HEADERS}Proxy-Authorization": (
                "${IO_GITHUB_ACME_SEARCH_PROXY_AUTHORIZATION}"
            ),
        },
    ),
    "other_headers_hold_none": Row(remote(Accept="s3cr3t", X_Cookie_Policy="s3cr3t")),
    "oauth_client_secret": Row(
        remote(secret="s3cr3t"),
        {"oauth.client_secret": "${IO_GITHUB_ACME_SEARCH_OAUTH_CLIENT_SECRET}"},
    ),
    "scheme_stays": Row(
        remote(Authorization="Bearer s3cr3t"),
        {f"{HEADERS}Authorization": f"Bearer ${{{AUTHORIZATION}}}"},
    ),
    "scheme_in_any_case_stays": Row(
        remote(Authorization="basic s3cr3t"),
        {f"{HEADERS}Authorization": f"basic ${{{AUTHORIZATION}}}"},
    ),
    "scheme_alone_is_no_secret": Row(remote(Authorization="Bearer ")),
    "scheme_before_a_reference_is_no_secret": Row(
        remote(Authorization="Bearer ${TOKEN}", secret="${SECRET}")
    ),
    "references_and_no_text_are_no_secret": Row(
        stdio(A_TOKEN="${X}", B_TOKEN="${X:-}", C_TOKEN="", D_TOKEN="${vscode:input:k}")
    ),
    "default_is_a_secret_and_its_variable_stays": Row(
        stdio(API_KEY="${MY_TOKEN:-s3cr3t}"), {f"{ENV}API_KEY": "${MY_TOKEN}"}
    ),
    "default_behind_a_scheme": Row(
        remote(Authorization="Bearer ${T:-s3cr3t}"),
        {f"{HEADERS}Authorization": "Bearer ${T}"},
    ),
    "text_beside_a_reference": Row(
        stdio(API_KEY="s3cr3t-${REGION}"), {f"{ENV}API_KEY": "${API_KEY}"}
    ),
    "name_that_starts_with_a_digit": Row(
        stdio(**{"3SCALE_KEY": "s3cr3t"}), {f"{ENV}3SCALE_KEY": "${_3SCALE_KEY}"}
    ),
    "env_names_collide": Row(
        stdio(TOKEN="s3cr3t", Token="0th3r"),
        {f"{ENV}TOKEN": None, f"{ENV}Token": None},
    ),
    "header_and_client_secret_collide": Row(
        remote(OAuth_Client_Secret="s3cr3t", secret="0th3r"),
        {f"{HEADERS}OAuth-Client-Secret": None, "oauth.client_secret": None},
    ),
    "name_redacted_by_an_earlier_save_collides": Row(
        stdio(TOKEN="s3cr3t"),
        {f"{ENV}TOKEN": None},
        profile=stdio(Token="${TOKEN}"),
    ),
    "reference_of_the_profile_stays_whatever_the_case_of_the_header": Row(
        remote(authorization="Bearer s3cr3t"),
        profile=remote(Authorization="Bearer ${GH}"),
        kept={f"{HEADERS}authorization": "Bearer ${GH}"},
    ),
    "secret_like_args_only_warn": Row(
        stdio("--api-key", "s3cr3t"), suspect=("transport.args",)
    ),
    "secret_like_arg_in_one_word": Row(
        stdio("-e", "TOKEN=s3cr3t"), suspect=("transport.args",)
    ),
    "secret_like_query_in_an_arg": Row(
        stdio("mcp-remote", "https://x/mcp?api_key=s3cr3t"),
        suspect=("transport.args",),
    ),
    "header_in_an_arg": Row(
        stdio("--header", "Authorization: Bearer s3cr3t"),
        suspect=("transport.args",),
    ),
    "args_without_a_literal_secret": Row(
        stdio("--api-key", "${KEY}", "--token=${T}", "--key", "-y", "keycloak", "x")
    ),
    "secret_like_query_only_warns": Row(
        remote("https://x/mcp?a=1&api_key=s3cr3t"), suspect=("transport.url",)
    ),
    "password_in_a_url": Row(
        remote("https://me:s3cr3t@x/mcp"), suspect=("transport.url",)
    ),
    "url_without_a_literal_secret": Row(
        remote("https://me:${PASS}@x:80/mcp?token=${T}&page=2")
    ),
}


@pytest.mark.parametrize("row", DETECTION_ROWS.values(), ids=DETECTION_ROWS)
def test_g9_detection(row: Row) -> None:
    """A plain save names each literal secret; `--redact` puts its reference there."""
    from hatch.ir.move import concepts_of
    from hatch.profiles.redaction import Saved, SaveMode, SaveRefused, save

    def saved_as(mode: SaveMode) -> Saved | SaveRefused:
        return save(
            SERVER,
            mode=mode,
            replace=False,
            source_carriage=IDENTITY,
            profile_entry=row.profile,
            host_entry=row.entry,
        )

    plain, redacted = saved_as(SaveMode.PLAIN), saved_as(SaveMode.REDACT)
    collides = None in row.redacted.values()
    held = concepts_of(row.entry) | {k: parse(v) for k, v in row.kept.items()}

    if row.redacted:
        assert isinstance(plain, SaveRefused), plain
        assert set(plain.concepts) == set(row.redacted)
    else:
        assert isinstance(plain, Saved), plain
        assert concepts_of(plain.spec) == held
    if collides:
        assert isinstance(redacted, SaveRefused), redacted
        assert set(row.redacted) <= set(redacted.concepts)
    else:
        assert isinstance(redacted, Saved), redacted
        expected = {place: parse(text) for place, text in row.redacted.items()}
        assert concepts_of(redacted.spec) == held | expected
        told = {(note.concept, note.kind) for note in redacted.notes}
        assert told == {(place, "redacted") for place in row.redacted} | {
            (concept, "suspect") for concept in row.suspect
        } | {(place, "kept") for place in row.kept}
    for shown in [o for o in (plain, redacted) if isinstance(o, SaveRefused)]:
        assert "s3cr3t" not in repr(shown) and "0th3r" not in repr(shown)


def trimmed(transport: str, concept: str, value: Value) -> Value:
    """What a host that trims its values shows."""
    return parse(render(value).strip()) if concept.startswith(ENV) else value


TRIMMING = Carriage(transport=lambda transport: transport, concept=trimmed)


class SaveRow(NamedTuple):
    """A save over a profile entry, and all it gives: entry, notes and losses."""

    mode: str
    profile: ServerSpec
    entry: ServerSpec
    saved: ServerSpec
    notes: tuple[tuple[str, str], ...] = ()
    losses: tuple[str, ...] = ()
    replace: bool = False
    carriage: Carriage = IDENTITY


SAVE_ROWS = {
    "replace_keeps_only_the_references": SaveRow(
        "plain",
        profile=stdio(TOKEN="${T}", LOG="info"),
        entry=stdio(TOKEN="s3cr3t"),
        saved=stdio(TOKEN="${T}"),
        notes=((f"{ENV}TOKEN", "kept"),),
        replace=True,
    ),
    "keep_stores_the_literal": SaveRow(
        "keep",
        profile=stdio(LOG="info"),
        entry=stdio(TOKEN="s3cr3t"),
        saved=stdio(TOKEN="s3cr3t", LOG="info"),
    ),
    "literal_the_host_shows_differently_is_held": SaveRow(
        "plain",
        profile=stdio(TOKEN=" s3cr3t "),
        entry=stdio(TOKEN="s3cr3t"),
        saved=stdio(TOKEN=" s3cr3t "),
        carriage=TRIMMING,
    ),
    "null_in_a_bag_is_a_stated_loss": SaveRow(
        "plain",
        profile=stdio(),
        entry=stdio().model_copy(
            update={"extensions": {HostId.CODEX: {"a": None, "b": 1}}}
        ),
        saved=stdio().model_copy(update={"extensions": {HostId.CODEX: {"b": 1}}}),
        losses=("extensions.codex.a",),
    ),
}


@pytest.mark.parametrize("row", SAVE_ROWS.values(), ids=SAVE_ROWS)
def test_g9_save(row: SaveRow) -> None:
    """Every option of a save counts, and everything it drops is told."""
    from hatch.profiles.redaction import Saved, SaveMode, save

    outcome = save(
        SERVER,
        mode=SaveMode(row.mode),
        replace=row.replace,
        source_carriage=row.carriage,
        profile_entry=row.profile,
        host_entry=row.entry,
    )

    assert isinstance(outcome, Saved), outcome
    assert outcome.spec == row.saved
    assert tuple((note.concept, note.kind) for note in outcome.notes) == row.notes
    assert tuple(loss.concept for loss in outcome.losses) == row.losses
