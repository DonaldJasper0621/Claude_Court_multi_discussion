"""Output contracts for every role, plus the persisted session record.

Every role answers through structured outputs against one of these models, so
the report renderer never parses free text.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Severity = Literal["low", "medium", "high"]


# --------------------------------------------------------------------------- #
# Coach pre-pass
# --------------------------------------------------------------------------- #


class IssueBranch(BaseModel):
    sub_question: str = Field(description="A sub-question of the central question.")
    sub_points: list[str] = Field(description="The points or evidence the material offers under this sub-question.")


class LogicBreak(BaseModel):
    claim: str
    where_in_material: str
    why_it_does_not_follow: str


class FrameworkUse(BaseModel):
    framework: str
    why_here: str = Field(description="Why this framework changes the answer for this specific material.")


class StructureAnalysis(BaseModel):
    one_line_restatement: str = Field(description="The whole argument in one sentence.")
    leads_with_answer: bool
    answer_first_note: str = Field(description="Where the answer currently sits and where it should sit.")
    central_question: str
    issue_tree: list[IssueBranch]
    mece_gaps: list[str] = Field(description="Sub-questions missing or overlapping.")
    logic_breaks: list[LogicBreak]
    frameworks_used: list[FrameworkUse] = Field(description="At most two.")


# --------------------------------------------------------------------------- #
# Advocate and Challenger
# --------------------------------------------------------------------------- #


class Strength(BaseModel):
    strength: str
    where_in_material: str


class Rebuttal(BaseModel):
    objection: str
    rebuttal: str
    supported_by_material: bool = Field(description="False if the rebuttal needs evidence the material does not contain.")
    evidence_needed: str = Field(description="Empty if supported_by_material is true.")


class AdvocateOutput(BaseModel):
    strongest_case: str = Field(description="One sentence a Director would repeat to a VP.")
    undersold_strengths: list[Strength]
    lead_with: str = Field(description="What to say in the first minute of the meeting.")
    objections_and_rebuttals: list[Rebuttal]


class Challenge(BaseModel):
    challenge: str
    where_in_material: str
    kind: Literal["demonstrated_flaw", "suspicion"]
    damage_if_raised_live: Severity
    what_would_close_it: str


class ChallengerOutput(BaseModel):
    the_question_they_hope_nobody_asks: str
    challenges: list[Challenge] = Field(description="Ordered by damage_if_raised_live, highest first.")


# --------------------------------------------------------------------------- #
# Panelists
# --------------------------------------------------------------------------- #


class Concern(BaseModel):
    concern: str
    where_in_material: str
    severity: Severity


class PanelistOutput(BaseModel):
    one_line_reaction: str
    stance: Literal["supportive", "neutral", "skeptical", "blocking"]
    top_concerns: list[Concern] = Field(description="One or two concerns, the ones you actually care about.")
    the_question: str = Field(description="The one thing you would say aloud in the meeting.")
    what_would_make_me_say_yes: str


# --------------------------------------------------------------------------- #
# Judge
# --------------------------------------------------------------------------- #


class LikelyQuestion(BaseModel):
    question: str
    asked_by: str
    why_they_ask: str
    suggested_answer: str = Field(description="Sayable in under thirty seconds.")


class Dissent(BaseModel):
    topic: str
    positions: list[str]
    root_cause: str


class JudgeBrief(BaseModel):
    verdict: Literal["go", "revise", "no_go"]
    headline: str = Field(description="One sentence, answer first.")
    decision: str = Field(description="In decide mode: the option chosen and why. Otherwise empty.")
    must_fix_before_sending: list[str]
    likely_questions: list[LikelyQuestion]
    consensus: list[str]
    dissent: list[Dissent]
    blind_spots: list[str] = Field(description="Things nobody on the panel raised but should have.")
    next_steps: list[str]


# --------------------------------------------------------------------------- #
# Grade (practice scenarios: compare the diagnosis with the sealed answer key)
# --------------------------------------------------------------------------- #


class GradeFinding(BaseModel):
    planted_cause: str = Field(description="One cause or trap from the answer key, in the key's words.")
    status: Literal["found", "partially_found", "missed"]
    evidence_in_analysis: str = Field(description="Where the analyst's work shows it, or empty if missed.")
    quantified: Literal["within_range", "outside_range", "not_quantified", "not_applicable"] = Field(
        description="Whether the analyst sized it and whether their figure falls inside the key's interval. Ranking against other causes is not required."
    )
    analyst_figure: str = Field(description="The analyst's own number or range for this cause, verbatim, or empty.")
    method_note: str = Field(
        description="If the analyst's method differs from the key's (different base month, denominator, decomposition), say what the difference is and whether it is reasonable."
    )
    note: str = Field(description="What they got right or wrong about it, specifically.")


class RedHerringCheck(BaseModel):
    red_herring: str
    status: Literal["ruled_out", "ignored", "believed"]
    note: str


class GradeReport(BaseModel):
    score_out_of_10: int
    headline: str = Field(description="One sentence: how close the diagnosis is to the truth.")
    causes: list[GradeFinding] = Field(description="One entry per planted cause and per trap in the answer key.")
    red_herrings: list[RedHerringCheck] = Field(description="One entry per red herring in the key.")
    method_assessment: str = Field(
        description="Does the analyst's method stand on its own: definitions stated, denominators consistent, cohorts cut, causation argued? Judge the method, not its agreement with the key."
    )
    method_gaps: list[str] = Field(description="Analytical habits that caused misses: wrong denominator, no cohorting, etc.")
    what_was_done_well: list[str]
    what_to_practice_next: list[str]
    model_answer_summary: str = Field(description="The diagnosis as it should have been written, in under 200 words.")


# --------------------------------------------------------------------------- #
# Evidence pass (full panel): one agent reads the files once for everyone
# --------------------------------------------------------------------------- #


class Citation(BaseModel):
    file: str = Field(description="Project-relative path as listed under '# Project files'.")
    location: str = Field(description="Line number(s), query clause, column, or row filter. Empty only if the whole file is meant.")
    shows: str = Field(description="What this location shows, in one sentence.")


class Fact(BaseModel):
    id: str = Field(description="F1, F2, ... in order. Reviewers cite these ids.")
    about: Literal["claim_in_material", "definition", "data_observation"] = Field(
        description="claim_in_material: a claim the material makes, checked against the files. definition: how a metric, "
        "population or window is actually defined in the files. data_observation: something in the data the material does not mention."
    )
    claim: str = Field(description="The material's claim in its own words, or empty for a data_observation.")
    finding: str = Field(description="What the files actually show. Neutral, no opinion on the recommendation.")
    status: Literal["confirmed", "contradicted", "partly_supported", "unverifiable"]
    sources: list[Citation]
    how_checked: str = Field(description="The query, count or reading that produced the finding, briefly.")


class FactsSheet(BaseModel):
    material_in_one_line: str
    facts: list[Fact] = Field(description="Every checkable claim, the key metric definitions, and anything in the data a reviewer would need.")
    customer_impact: bool = Field(
        description="True if the recommendation would change something customers experience: pricing, limits, eligibility, "
        "collections treatment, segmentation used for treatment, communications."
    )
    customer_impact_note: str
    files_read: list[str]
    not_checked: list[str] = Field(description="What could not be checked from the files and why.")


# --------------------------------------------------------------------------- #
# Quick review: one agent, several angles, files read once
# --------------------------------------------------------------------------- #

Angle = Literal["data_method", "logic_decision", "business_economics", "risk_compliance"]


class ReviewPoint(BaseModel):
    point: str
    kind: Literal["demonstrated_flaw", "suspicion"]
    severity: Severity
    evidence: list[Citation] = Field(description="Empty only for a suspicion; then say in what_would_close_it what would settle it.")
    changes_conclusion: bool = Field(description="True if, left unfixed, it changes the conclusion, the recommendation, or a number it rests on.")
    what_would_close_it: str


class AngleReview(BaseModel):
    angle: Angle
    points: list[ReviewPoint] = Field(description="The one to three points that matter from this angle. Empty if the draft is sound from here.")


class DroppedPoint(BaseModel):
    point: str
    why_dropped: str = Field(description="What in the files or the material answers it.")


class Defense(BaseModel):
    strongest_case_for_the_draft: str = Field(description="The best honest case that the draft is right as written.")
    dropped: list[DroppedPoint] = Field(description="Points you raised or considered and then dropped because the evidence answers them.")


class QuickReview(BaseModel):
    verdict: Literal["go", "revise", "no_go"]
    headline: str = Field(description="One sentence, answer first.")
    risk_angle_applies: bool
    risk_angle_reason: str
    angles: list[AngleReview] = Field(description="data_method, logic_decision, business_economics, and risk_compliance only if it applies.")
    defense: Defense
    must_fix: list[str] = Field(description="Only points with evidence that change the conclusion, ordered by importance, each naming its file and location.")
    likely_questions: list[LikelyQuestion]
    checked: list[str] = Field(description="What you opened or ran and what it showed, one line each.")
    not_checked: list[str]


# --------------------------------------------------------------------------- #
# Coach post-pass
# --------------------------------------------------------------------------- #


class SCQA(BaseModel):
    situation: str
    complication: str
    question: str
    answer: str


class StorylineItem(BaseModel):
    title: str = Field(description="Slide or section headline, written as the message itself.")
    key_message: str
    why_here: str


class Storyline(BaseModel):
    one_line_restatement: str
    opening_scqa: SCQA
    recommended_storyline: list[StorylineItem]
    changes_from_original: list[str]
    so_what_ladder: list[str] = Field(description="Finding, then successive so-whats, ending in a decision or action.")
    frameworks_used: list[FrameworkUse] = Field(description="At most two.")


# --------------------------------------------------------------------------- #
# Session record
# --------------------------------------------------------------------------- #


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_input_tokens: int = 0
    cache_creation_input_tokens: int = 0

    def add(self, other: "Usage") -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.cache_read_input_tokens += other.cache_read_input_tokens
        self.cache_creation_input_tokens += other.cache_creation_input_tokens


class CallMeta(BaseModel):
    role_id: str
    model: str
    seconds: float
    usage: Usage
    error: Optional[str] = None


class PanelistResult(BaseModel):
    role_id: str
    role_name: str
    output: Optional[PanelistOutput] = None
    error: Optional[str] = None


class DebriefAnswer(BaseModel):
    question: str
    predicted_for: str
    asked: bool


class Debrief(BaseModel):
    recorded_at: str
    outcome_in_room: str
    predicted: list[DebriefAnswer]
    unpredicted: list[str]
    notes: str


class Session(BaseModel):
    id: str
    created_at: str
    mode: str
    mode_title: str
    input_text: str
    worry: Optional[str] = None
    panel_ids: list[str]
    mock: bool = False
    output_language: str = "en"
    context_paths: list[str] = Field(default_factory=list, description="Project files the roles may read.")
    answer_key: Optional[str] = None  # path to a sealed answer key (grade mode)
    pipeline: Literal["legacy", "full", "quick"] = "legacy"  # sessions written before P2 are legacy
    storyline_requested: bool = False  # full pipeline: run the Coach storyline pass after the Judge

    structure: Optional[StructureAnalysis] = None
    facts: Optional[FactsSheet] = None
    quick: Optional[QuickReview] = None
    advocate: Optional[AdvocateOutput] = None
    challenger: Optional[ChallengerOutput] = None
    panel: list[PanelistResult] = Field(default_factory=list)
    judge: Optional[JudgeBrief] = None
    grade: Optional[GradeReport] = None
    storyline: Optional[Storyline] = None

    calls: list[CallMeta] = Field(default_factory=list)
    errors: dict[str, str] = Field(default_factory=dict)
    debrief: Optional[Debrief] = None

    def total_usage(self) -> Usage:
        total = Usage()
        for call in self.calls:
            total.add(call.usage)
        return total
