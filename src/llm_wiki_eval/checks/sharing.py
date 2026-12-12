"""Which judge calls to make one after another, so that later ones find the Raw Source text they
share with earlier ones in the provider's prompt cache."""

from collections.abc import Sequence

type CallTexts = tuple[str, ...]
"""The Raw Source texts of one judge call: one, or several judged against together."""


def judging_order(judged_against: Sequence[Sequence[CallTexts]]) -> list[int]:
    """The positions of Claims in the order to judge them in, given the texts of each one's calls.

    Claims judged against the same texts follow the first of them, since a provider keeps a cached
    prompt only for minutes.
    """
    users = _users(judged_against)
    return sorted(
        range(len(judged_against)),
        key=lambda position: min(
            (users[texts][0] for texts in judged_against[position]), default=0
        ),
    )


def shared_texts(judged_against: Sequence[Sequence[CallTexts]]) -> set[CallTexts]:
    """The texts of more than one Claim's calls. Caching others costs extra, and nothing reads
    them."""
    return {texts for texts, claims in _users(judged_against).items() if len(claims) > 1}


def _users(judged_against: Sequence[Sequence[CallTexts]]) -> dict[CallTexts, list[int]]:
    """The positions of the Claims judged against each text."""
    users: dict[CallTexts, list[int]] = {}
    for position, calls in enumerate(judged_against):
        for texts in calls:
            users.setdefault(texts, []).append(position)
    return users
