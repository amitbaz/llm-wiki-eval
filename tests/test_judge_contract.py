"""Contract test for docs/adr/0002: the judge drives the pinned DeepEval through private hooks.

Runs the real DeepEval with a stub LLM through DeepEval's custom-model hook, offline. If an upgrade
renames `claims`, `truths` or `_generate_verdicts`, or changes what they do, this fails.
"""

from dataclasses import dataclass, field

import pytest
from pydantic import BaseModel

from llm_wiki_eval.core import BrokenAnswerError, LLMCall, NotJudgedReason, Verdict
from llm_wiki_eval.judge import Judge


@dataclass
class StubLLM:
    answer: dict[str, object]
    name: str = "stub"
    prompts: list[str] = field(default_factory=list[str])
    shared: list[str] = field(default_factory=list[str])
    calls_made: tuple[LLMCall, ...] = ()

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        self.prompts.append(prompt)
        self.shared.append(shared)
        return schema.model_validate({"verdicts": [self.answer]})


@pytest.mark.parametrize(
    ("answer", "verdict"),
    [("yes", Verdict.SUPPORTED), ("no", Verdict.CONTRADICTED), ("borderline", Verdict.NOT_FOUND)],
)
def test_maps_deepeval_verdicts_to_ours(answer: str, verdict: Verdict) -> None:
    llm = StubLLM({"verdict": answer, "reason": "Because."})

    judgment = Judge(llm).judge("Widgets are red.", "Widgets are blue.")

    assert (judgment.verdict, judgment.reason) == (verdict, "Because.")


def test_judges_our_claim_against_our_passage_in_one_call() -> None:
    llm = StubLLM({"verdict": "no", "reason": "They are blue."})

    Judge(llm).judge("Widgets are red.", "Widgets are blue, said the maker.")

    [prompt] = llm.prompts  # DeepEval's own claim and truths extraction did not run
    assert "Widgets are red." in prompt
    assert "Widgets are blue, said the maker." in prompt


def test_the_part_shared_with_other_claims_ends_with_the_passage() -> None:
    """DeepEval puts the Claim after the passage; before it, no two Claims would share a start."""
    llm = StubLLM({"verdict": "yes"})

    Judge(llm).judge("Widgets are red.", "Widgets are blue, said the maker.", shared=True)

    [shared] = llm.shared
    assert shared.endswith("Widgets are blue, said the maker.")
    assert "Widgets are red." not in shared


def test_a_supported_verdict_without_a_reason_still_carries_one() -> None:
    judgment = Judge(StubLLM({"verdict": "yes"})).judge("Widgets are blue.", "Widgets are blue.")

    assert judgment.verdict is Verdict.SUPPORTED
    assert judgment.reason


@pytest.mark.parametrize("answers", [[], [{"verdict": "yes"}, {"verdict": "no"}]])
def test_an_answer_without_exactly_one_verdict_is_unreadable(
    answers: list[dict[str, object]],
) -> None:
    class ManyLLM(StubLLM):
        def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
            return schema.model_validate({"verdicts": answers})

    with pytest.raises(BrokenAnswerError) as broken:
        Judge(ManyLLM({})).judge("Widgets are red.", "Widgets are blue.")

    assert broken.value.reason is NotJudgedReason.UNREADABLE_ANSWER
