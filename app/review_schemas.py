"""Shared contracts for model responses and strict local validation."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, create_model

from app.config import ALLOWED_RECOMMENDATIONS

SCORE_KEYS = (
    "scientific_quality", "originality", "quality_of_writing", "topical_suitability",
    "completeness_of_references", "innovation_potential", "implementation_viability", "personal_expertise",
)
TOPICS = (
    "problem_gap_questions", "novelty", "methodology", "sampling_and_splits", "leakage",
    "baselines", "metrics", "ablation", "statistics", "results", "reproducibility",
    "internal_validity", "external_validity", "construct_validity", "conclusion_validity",
    "abstract_review", "structure_review", "abbreviation_review", "style_review",
    "related_work_review", "references", "practical_significance", "figures_and_tables",
)
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Score = Annotated[int, Field(ge=1, le=5)]
Refs = Annotated[list[Text], Field(min_length=1)]
Decision = Literal[ALLOWED_RECOMMENDATIONS]
Classification = Literal["Confirmed issue", "Potential issue", "Missing information", "Reviewer suggestion"]


class Contract(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Profile(Contract):
    title: Text
    authors: str
    paper_type: Text


class ReportProfile(Profile):
    research_problem: Text
    research_gap: Text
    contributions: list[Text]
    datasets: list[Text]
    baselines: list[Text]
    metrics: list[Text]


class Paper(ReportProfile):
    paper_type_basis: Text
    type_confidence: Literal["high", "medium", "low"]
    research_questions: list[Text]
    hypotheses: list[Text]
    methodology: Text
    experiments: list[Text]
    main_results: list[Text]
    limitations_declared_by_authors: list[Text]
    references: list[Text]


class Observation(Contract):
    image_id: Text
    status: Literal["readable", "partial", "unreadable"]
    observations: Text
    limitations: list[Text]
    essential_unreadable: bool


class Check(Contract):
    topic: Text
    status: Literal["assessed", "not_applicable", "not_reported", "cannot_assess"]
    assessment: Text
    evidence_ids: list[Text]


class SupportedText(Contract):
    text: Text
    evidence_ids: Refs


class Quote(Contract):
    chunk_id: Text
    text: Text


class Claim(Contract):
    claim_id: Text
    claim: Text
    central: bool
    evidence_ids: Refs
    assessment: Literal["Supported", "Partially Supported", "Unsupported", "Cannot Assess"]
    reason: Text


class Issue(Contract):
    issue_id: Text
    category: Literal["novelty", "methodology", "experiment", "reproducibility", "writing", "references"]
    classification: Classification
    severity: Literal["critical", "high", "medium", "low"]
    finding: Text
    evidence_ids: Refs
    quotes: list[Quote]
    checked_ids: list[Text]
    claim_ids: list[Text]
    impact: Text
    fatal: bool
    recommendation: Text


class Contribution(Contract):
    contribution_id: Text
    claim_ids: Refs
    claimed_novelty: Text
    prior_work_basis: Text
    claimed_difference: Text
    supporting_evidence_ids: Refs
    novelty_assessment: Text


class Comparison(Contract):
    method: Text
    protocol: Text
    split: Text
    metric: Text
    result: Text
    comparability: Text
    evidence_ids: Refs


class DataUse(Contract):
    stage: Text
    data_and_units: Text
    time_range: Text
    allowed_information: Text
    leakage_risk: Text
    evidence_ids: Refs


class Reproducibility(Contract):
    available: list[Text]
    missing: list[Text]
    uncertain: list[Text]


class Analysis(Contract):
    profile: Paper
    visual_review: list[Observation]
    coverage: list[Check]
    claims: Annotated[list[Claim], Field(min_length=1)]
    contribution_matrix: list[Contribution]
    baseline_comparison: list[Comparison]
    data_usage_ledger: list[DataUse]
    reproducibility: Reproducibility
    strengths: list[SupportedText]
    issues: list[Issue]


class Judgment(Contract):
    score: Score
    evidence_ids: Refs
    evidence: Text
    explanation: Text


class Journal(Contract):
    decision: Literal["Yes", "No"]
    explanation: Text


class Recommendation(Contract):
    decision: Decision
    rationale: Text


class Change(SupportedText):
    issue_ids: list[Text]


class English(Contract):
    criteria: create_model("Judgments", __base__=Contract, **{k: (Judgment, ...) for k in SCORE_KEYS})
    reproducibility_score: Score
    journal_publication: Journal
    overall_recommendation: Recommendation
    summary: Text
    strengths: Annotated[list[SupportedText], Field(min_length=2, max_length=5)]
    changes: Annotated[list[Change], Field(min_length=2, max_length=8)]
    tpc: Text


class Translation(Contract):
    """Only prose is translated. Keys, order, evidence links and scores are owned by the server."""
    translations: list[Text]


class Bilingual(Contract):
    en: Text
    vi: Text


class Criterion(Contract):
    score: Score
    evidence: Bilingual
    explanation: Bilingual


class JournalResult(Contract):
    decision: Literal["Yes", "No"]
    explanation: Bilingual


class Overall(Contract):
    decision: Decision
    rationale: Bilingual


class Remarks(Contract):
    summary: Bilingual
    strengths_en: Annotated[list[Text], Field(min_length=2, max_length=5)]
    strengths_vi: Annotated[list[Text], Field(min_length=2, max_length=5)]
    changes_en: Annotated[list[Text], Field(min_length=2, max_length=8)]
    changes_vi: Annotated[list[Text], Field(min_length=2, max_length=8)]
    tpc: Bilingual


class RepScore(Contract):
    score: Score
    available: list[Text]
    missing: list[Text]


class Conference(Contract):
    """Renderer contract, also used for older report fixtures."""
    profile: ReportProfile
    criteria: create_model("Criteria", __base__=Contract, **{k: (Criterion, ...) for k in SCORE_KEYS})
    journal_publication: JournalResult
    overall_recommendation: Overall
    remarks: Remarks
    issues: list[Issue]
    claims: list[Claim]
    reproducibility: RepScore


class Custom(Contract):
    profile: Profile
    report_markdown: Text
    evidence_ids: Refs
    visual_review: list[Observation]
    coverage: Annotated[list[Check], Field(min_length=1)]
    issues: list[Issue]


class Audit(Contract):
    evidence_supported: bool
    coverage_complete: bool
    corrections_actionable: bool
    decision_consistent: bool
    translation_equivalent: bool
    corrections: list[Text]


def schema(model: type[Contract]) -> dict:
    """Inline references for the provider. Avoid title annotations and redundant verbosity."""
    raw = model.model_json_schema()
    definitions = raw.pop("$defs", {})

    def expand(node):
        if isinstance(node, list):
            return [expand(x) for x in node]
        if not isinstance(node, dict):
            return node
        if "$ref" in node:
            return expand(definitions[node["$ref"].split("/")[-1]])
        return {k: expand(v) for k, v in node.items() if not (k == "title" and isinstance(v, str))}
    return expand(raw)
