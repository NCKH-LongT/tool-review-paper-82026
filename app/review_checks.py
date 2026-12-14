"""Deterministic checks. Semantic support and translation are audited separately."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

from pydantic import ValidationError

from app.evidence import Evidence, ReviewError
from app.review_schemas import (
    Analysis, Conference, Contract, Custom, English, ReportProfile, SCORE_KEYS, TOPICS,
)


class InvalidReview(ValueError):
    def __init__(self, message: str, code: str = "consistency"):
        self.code = code
        super().__init__(message)


def require(condition, reason, code="consistency"):
    if not condition:
        raise InvalidReview(reason, code)


def parse(model: type[Contract], value):
    try:
        return model.model_validate(value)
    except ValidationError as exc:
        errors = [f"{'.'.join(map(str, e['loc']))}: {e['type']}" for e in exc.errors(include_input=False)[:12]]
        raise InvalidReview("Dữ liệu không hợp lệ: " + ", ".join(errors), "schema") from None


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).split())


def check_locations(text: str, source: Evidence):
    for token in re.findall(r"\bS\d+-C\d+\b", text):
        require(token in source.chunks, f"Unknown chunk {token}", "evidence")
    for number in re.findall(r"(?i)(?:\bpage\b|\btrang\b|\[p\.)\s*(\d+)\b", text):
        require(0 < int(number) <= len(source.pages), f"Invalid page {number}", "evidence")
    for page, ref in re.findall(r"\[(?:Page|Trang) (\d+), (S\d+-C\d+)\]", text):
        require(source.chunks[ref]["page_start"] == int(page), f"Page mismatch for {ref}", "evidence")


def _unique(values, label):
    require(len(values) == len(set(values)), f"Duplicate {label}")


def check_refs(ids, source):
    for key in ids:
        require(key in source.chunks, f"Unknown evidence ID {key}", "evidence")


def check_analysis(data: Analysis | Custom, source: Evidence):
    check_locations(data.model_dump_json(), source)
    visual = {item.image_id: item for item in data.visual_review}
    require(len(visual) == len(data.visual_review) and visual.keys() == source.images.keys(),
            "Report exactly one visual assessment per image ID", "evidence")
    for item in visual.values():
        if item.essential_unreadable or item.status == "unreadable":
            raise ReviewError("unreadable")
        if item.status == "partial":
            require(item.limitations, "Describe limitations on partial images", "evidence")
    topics = {item.topic: item for item in data.coverage}
    require(len(topics) == len(data.coverage), "Repeated coverage topic")
    for item in data.coverage:
        if item.status != "not_applicable":
            require(item.evidence_ids, f"{item.topic} needs source or searched IDs", "evidence")
        check_refs(item.evidence_ids, source)
    claims = {}
    if isinstance(data, Analysis):
        require(topics.keys() == set(TOPICS), "Correct coverage topics: " + str(set(TOPICS) ^ topics.keys()))
        for topic in ("problem_gap_questions", "novelty", "methodology", "results"):
            require(topics[topic].status != "not_applicable", f"Account for {topic} in the analysis")
        claims = {claim.claim_id: claim for claim in data.claims}
        require(len(claims) == len(data.claims), "Duplicate claim ID")
        require(any(c.central for c in data.claims), "Identify the central claim or research objective")
        require(len(data.contribution_matrix) == len(data.profile.contributions),
                "Give one contribution matrix row per contribution")
        _unique([row.contribution_id for row in data.contribution_matrix], "contribution ID")
        for row in data.contribution_matrix:
            require(set(row.claim_ids) <= claims.keys(), "Contribution references unknown claim", "evidence")
            check_refs(row.supporting_evidence_ids, source)
        for row in (*data.claims, *data.baseline_comparison, *data.data_usage_ledger, *data.strengths):
            check_refs(row.evidence_ids, source)
        if data.profile.baselines:
            require(data.baseline_comparison, "Record the reported baselines and their comparability")
        if data.profile.datasets and topics["sampling_and_splits"].status == "assessed":
            require(data.data_usage_ledger, "Record data usage at each stage")
    else:
        check_refs(data.evidence_ids, source)
        require(any(ref in data.report_markdown for ref in data.evidence_ids),
                "Provide a verifiable citation in the custom report", "evidence")
    _unique([item.issue_id for item in data.issues], "issue ID")
    _unique([normalized(item.finding).casefold() for item in data.issues], "finding")
    for item in data.issues:
        check_refs(item.evidence_ids + item.checked_ids, source)
        require(set(item.claim_ids) <= claims.keys(), "Issue references unknown claim", "evidence")
        if item.classification == "Missing information":
            require(item.checked_ids, "Specify the chunks searched for missing information", "evidence")
        if item.fatal:
            require(item.classification == "Confirmed issue" and item.severity == "critical",
                    "Only a confirmed critical flaw may be fatal")
            if isinstance(data, Analysis):
                require(any(claims[key].central for key in item.claim_ids), "Link fatal flaw to central claim")
        for quote in item.quotes:
            require(quote.chunk_id in item.evidence_ids, "Quote outside cited evidence", "evidence")
            original = source.chunks[quote.chunk_id]["text"]
            require(normalized(quote.text) in normalized(original), f"Quote mismatch in {quote.chunk_id}", "evidence")
        if item.severity in {"critical", "high"} and item.classification != "Missing information":
            require(item.quotes or any(key in visual for key in item.evidence_ids),
                    f"Major issue {item.issue_id} requires a verifiable quote or image", "evidence")


def check_english(en: English, analysis: Analysis, source: Evidence):
    check_locations(en.model_dump_json(), source)
    issues = {item.issue_id: item for item in analysis.issues}
    for key in SCORE_KEYS:
        check_refs(getattr(en.criteria, key).evidence_ids, source)
    for row in (*en.strengths, *en.changes):
        check_refs(row.evidence_ids, source)
    mentioned = set()
    for change in en.changes:
        require(set(change.issue_ids) <= issues.keys(), "Unknown issue in author changes", "evidence")
        for key in change.issue_ids:
            require(set(change.evidence_ids).intersection(issues[key].evidence_ids),
                    f"Author change must reference the evidence for {key}", "evidence")
            mentioned.add(key)
    major = {k for k, v in issues.items() if v.severity in {"critical", "high"}}
    require(major <= mentioned, f"Address the major issues {major - mentioned} in author changes")
    check_decision(analysis.issues, en.overall_recommendation.decision)


def check_decision(issues, decision):
    if decision in ("Accept", "Strong Accept"):
        require(not any(i.fatal for i in issues), "Acceptance contradicts a confirmed fatal flaw")


def check_translation(en, vi):
    for pattern in (r"\bS\d+-C\d+\b", r"(?<!\w)[+-]?\d+(?:[.,]\d+)*%?", r"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)*\b"):
        left, right = (Counter(v.replace(",", ".") for v in re.findall(pattern, t)) for t in (en, vi))
        # Vietnamese prose can introduce its own acronyms. Original acronyms must be retained.
        require((left <= right if "[A-Z]" in pattern else left == right),
                "Preserve numbers, scientific abbreviations and source IDs in each translated field")
    for value in (en, vi):
        require(not re.search(r"(?m)^\s*#{1,6}\s", value), "Remove embedded headings from form fields")


def validate_result(result: dict):
    """Check the public renderer data locally even for callers outside the pipeline."""
    item = parse(Conference, result)
    check_decision(item.issues, item.overall_recommendation.decision)
    pairs = [item.journal_publication.explanation, item.overall_recommendation.rationale,
             item.remarks.summary, item.remarks.tpc]
    for key in SCORE_KEYS:
        criterion = getattr(item.criteria, key)
        pairs.extend([criterion.evidence, criterion.explanation])
    for pair in pairs:
        check_translation(pair.en, pair.vi)
    for name in ("strengths", "changes"):
        en, vi = (getattr(item.remarks, f"{name}_{lang}") for lang in ("en", "vi"))
        require(len(en) == len(vi), f"Unequal {name} counts")
        for left, right in zip(en, vi):
            check_translation(left, right)


def prose(en: English):
    fields = {}
    for key, item in en.criteria:
        fields[key + ".evidence"] = item.evidence
        fields[key + ".explanation"] = item.explanation
    fields.update(journal=en.journal_publication.explanation, rationale=en.overall_recommendation.rationale,
                  summary=en.summary, tpc=en.tpc)
    for name in ("strengths", "changes"):
        for i, row in enumerate(getattr(en, name)):
            fields[f"{name}.{i}"] = row.text
    return fields


def location(refs, source: Evidence):
    labels = []
    for ref in dict.fromkeys(refs):
        chunk = source.chunks[ref]
        loc = chunk["source_locator"]
        page = chunk["page_start"]
        position = f"Page {page}" if page else f"Lines {loc['line_start']}-{loc['line_end']}"
        labels.append(f"[{position}, {ref}]")
    return " " + " ".join(labels)


def assemble(analysis: Analysis, en: English, translated: list[str], source: Evidence):
    fields = prose(en)
    require(len(fields) == len(translated), "Provide exactly one translation for every English field")
    vi = dict(zip(fields, translated))

    def pair(key, refs=None):
        suffix = location(refs, source) if refs else ""
        try:
            check_translation(fields[key], vi[key])
        except InvalidReview as exc:
            raise InvalidReview(f"Translation field {key}: {exc}") from exc
        for name in (*analysis.profile.datasets, *analysis.profile.baselines, *analysis.profile.metrics):
            if name in fields[key] and len(name) > 1 and (name.isupper() or any(ch.isdigit() for ch in name)):
                require(name in vi[key], f"Keep the original term {name} in translation of {key}")
        return {"en": fields[key] + suffix, "vi": vi[key] + suffix}

    criteria = {}
    for key, value in en.criteria:
        criteria[key] = dict(score=value.score, evidence=pair(key + ".evidence", value.evidence_ids),
                             explanation=pair(key + ".explanation"))
    remarks = dict(summary=pair("summary"), tpc=pair("tpc"))
    for name in ("strengths", "changes"):
        rows = [pair(f"{name}.{i}", row.evidence_ids) for i, row in enumerate(getattr(en, name))]
        for lang in ("en", "vi"):
            remarks[f"{name}_{lang}"] = [row[lang] for row in rows]
    result = dict(
        profile=analysis.profile.model_dump(include=set(ReportProfile.model_fields)),
        criteria=criteria, remarks=remarks,
        journal_publication=dict(decision=en.journal_publication.decision, explanation=pair("journal")),
        overall_recommendation=dict(decision=en.overall_recommendation.decision, rationale=pair("rationale")),
        claims=[row.model_dump() for row in analysis.claims], issues=[row.model_dump() for row in analysis.issues],
        reproducibility=dict(score=en.reproducibility_score, available=analysis.reproducibility.available,
                             missing=analysis.reproducibility.missing),
    )
    validate_result(result)
    check_locations(" ".join(translated), source)
    return result
