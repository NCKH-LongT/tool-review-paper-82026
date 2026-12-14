"""Orchestrate one review job, with at most one repair and no additional billing."""
from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from app import review_prompts as prompts
from app.config import ALLOWED_STRICTNESS, PROJECT_AGENT_PATH, REVIEW_SPEC_PATH
from app.evidence import PARSER_VERSION, ReviewError, extract_evidence
from app.review_checks import (
    InvalidReview, assemble, check_analysis, check_english, parse, prose,
)
from app.review_schemas import Analysis, Audit, Custom, English, Translation, schema


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def rubric(job):
    return job.get("review_instructions") or (
        "PROJECT AGENT:\n" + PROJECT_AGENT_PATH.read_text(encoding="utf-8") +
        "\n\nCANONICAL SPECIFICATION:\n" + REVIEW_SPEC_PATH.read_text(encoding="utf-8")
    )


def options(job):
    return {key: {"value": job[key], "source": "user", "required": key == "venue_constraints"}
            for key in ("venue_constraints", "style_preferences") if job.get(key)}


def check_context(model, prompt, images):
    # Deployment policy, not an assertion about any particular model's actual tokenizer.
    limits = json.loads(os.getenv("REVIEW_MODEL_LIMITS", "{}"))
    limit = int(limits.get(model, os.getenv("REVIEW_CONTEXT_BUDGET", "500000")))
    estimate = len(prompt.encode("utf-8")) + 4096 * len(images) + 16384
    if estimate > limit:
        raise ReviewError("context")
    return estimate


class ReviewPipeline:
    def __init__(self, generate, provider: str, model: str, job: dict | None):
        self.generate = generate
        self.provider = provider
        self.model = model
        self.job = job or {}
        self.template = rubric(self.job)
        self.custom = self.job.get("output_format") == "markdown"
        self.calls = []
        self.failures = []
        self.repair = ""
        self.stage = "extraction"

    def ask(self, stage, contract, instruction, payload, images=None, use_template=True):
        self.stage = stage
        images = images or {}
        system = prompts.COMMON
        if use_template:
            system += "\nSelected review instructions:\n" + self.template
        system += "\nCurrent stage (return this JSON schema only):\n" + instruction
        text = compact(dict(strictness=self.strictness, constraints=options(self.job), **payload))
        if self.repair:
            text += "\nValidation feedback for this repair: " + compact(self.repair)
            self.repair = ""
        spec = schema(contract)
        estimate = check_context(self.model, system + text + compact(spec), images)
        record = dict(stage=stage, image_count=len(images), estimated_budget=estimate,
                      attempt=1 + len(self.failures))
        self.calls.append(record)
        started = time.monotonic()
        try:
            answer, usage, actual_model = self.generate(system, text, spec, images)
        except Exception as exc:
            raise ReviewError("provider") from exc
        finally:
            record["elapsed_seconds"] = round(time.monotonic() - started, 3)
        record.update(usage=usage, model=str(actual_model or self.model))
        try:
            raw = json.loads(answer)
        except (ValueError, TypeError, RecursionError):
            raise InvalidReview(f"{stage} must return a complete JSON object", "schema") from None
        return parse(contract, raw)

    def run(self, path: Path, strictness: str):
        if strictness not in ALLOWED_STRICTNESS:
            raise ValueError("Strictness không hợp lệ")
        self.strictness = strictness
        started = time.monotonic()
        source = extract_evidence(path)
        manuscript = {"source_chunks": list(source.chunks.values()), "page_manifest": source.pages}
        analysis = english = candidate = None
        while True:
            try:
                if analysis is None:
                    data = self.ask("analysis", Custom if self.custom else Analysis,
                                    prompts.CUSTOM if self.custom else prompts.ANALYZE, manuscript, source.images)
                    check_analysis(data, source)
                    analysis = data
                if self.custom:
                    candidate = analysis.model_dump()
                else:
                    if english is None:
                        en = self.ask("english", English, prompts.SCORE,
                                      {"analysis": analysis.model_dump(), "source_chunks": manuscript["source_chunks"]})
                        check_english(en, analysis, source)
                        english = en
                    if candidate is None:
                        vi = self.ask("translation", Translation, prompts.TRANSLATE,
                                      {"fields": list(prose(english).values())}, use_template=False)
                        candidate = assemble(analysis, english, vi.translations, source)
                audit_input = {**manuscript, "review": candidate}
                if not self.custom:
                    audit_input["analysis"] = analysis.model_dump()
                audit = self.ask("audit", Audit, prompts.AUDIT, audit_input, source.images)
                failed = [name for name, value in audit if value is False]
                if failed or audit.corrections:
                    candidate = None
                    if self.custom or not audit.evidence_supported or not audit.coverage_complete:
                        analysis = None
                    if analysis is None or set(failed) != {"translation_equivalent"}:
                        english = None
                    raise InvalidReview(compact({"failed": failed, "corrections": audit.corrections}))
                break
            except InvalidReview as exc:
                if self.failures:
                    raise ReviewError(exc.code) from exc
                self.failures.append({"stage": self.stage, "code": exc.code})
                self.repair = str(exc)[:4000]
        for item in analysis.visual_review:
            source.chunks[item.image_id]["extraction_status"] = item.status
            source.chunks[item.image_id]["visual_observation"] = item.observations
        for page in source.pages:
            if "image_id" in page:
                page["status"] = source.chunks[page["image_id"]]["extraction_status"]
        metadata = {k: self.job[k] for k in ("review_type_id", "review_type_name", "review_type_revision",
                    "output_format", "credit_cost", "billing_mode") if k in self.job}
        metadata.update(
            schema_version=2, parser_version=PARSER_VERSION, pipeline_version=prompts.VERSION,
            provider=self.provider, model=self.model,
            generation_settings={"store": False, "timeout_seconds": 240,
                                 "max_output_tokens": 16000 if self.provider == "openai" else "provider_default"},
            document_hash=source.document_hash, strictness=strictness, constraints=options(self.job),
            rubric_sha256=hashlib.sha256(self.template.encode("utf-8")).hexdigest(),
            calls=self.calls, call_count=len(self.calls), elapsed_seconds=round(time.monotonic() - started, 3),
            finished_at=datetime.now(timezone.utc).isoformat(), verification_scope="manuscript_only",
        )
        return dict(
            candidate, _review_type=dict(metadata, review_instructions=self.template),
            _analysis=analysis.model_dump(), _english=english.model_dump() if english else {},
            _artifacts={**source.artifacts(),
                        "validation_report": dict(status="passed", repaired=bool(self.failures),
                                                  failures=self.failures, audit=audit.model_dump()),
                        "review_coverage": {"checks": [item.model_dump() for item in analysis.coverage]}},
        )
