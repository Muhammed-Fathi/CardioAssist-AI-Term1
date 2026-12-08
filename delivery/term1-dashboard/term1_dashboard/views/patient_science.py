"""The patient scientific read: a strict, fail-closed consumer of two shapes.

Central's pending route is::

    GET /v1/me/assessments/{assessment_id}/scientific-read?language=en|ar-EG

It answers with the presentation document itself, and only two documents are
permitted:

1. the **existing IBEE status-only patient presentation** (the ordinary
   ``patient_display_state: STATUS_ONLY`` projection), or
2. the **IBEE-R2 patient scientific contract**
   ``cardioassist.term1.explanation_patient_b/v2`` with
   ``presentation_status: PATIENT_B_SCIENTIFIC_RESEARCH_PRESENTATION`` and
   ``patient_display_state: SCIENTIFIC_RESEARCH_ONLY``.

Everything else — a malformed body, an unknown ``schema_version``, a
``/v2`` document that fails its schema, a missing document, a 401/403/404, a
5xx — is a refusal. A refusal renders **no scientific content at all**: no
score, no card, no direction, no fixture.

Two rules this module exists to enforce:

* **Nothing is computed.** Values, directions, shares, ranks and explanations
  are printed from the served document. The only client-side transformations are
  formatting a served number for display and choosing which served language
  envelope to show.
* **Nothing is granted.** There is no flag, query parameter, role switch or
  session key that can turn a status-only answer into a scientific one. The
  classification below depends solely on the bytes the backend returned.

The schema is a byte-identical copy of IBEE-R2
(``7cc7e507…``/``term1_explanations/schema/patient_b.schema.json``); its
provenance is recorded in ``data/ibee/patient_b_v2/SOURCES.json``.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Final

#: The contract version this consumer implements.
PATIENT_B_SCHEMA_VERSION: Final[str] = "cardioassist.term1.explanation_patient_b/v2"
PATIENT_B_PRESENTATION_STATUS: Final[str] = "PATIENT_B_SCIENTIFIC_RESEARCH_PRESENTATION"
PATIENT_B_DISPLAY_STATE: Final[str] = "SCIENTIFIC_RESEARCH_ONLY"

#: The ordinary, still-authorized-nothing presentation.
STATUS_ONLY_STATES: Final[tuple[str, ...]] = ("STATUS_ONLY",)

#: The status-only presentation's own contract version, from the same pin.
PRESENTATION_SCHEMA_VERSION: Final[str] = "cardioassist.term1.explanation_presentation/v1"
PRESENTATION_STATUS_ONLY: Final[str] = "PATIENT_DISPLAY_UNAUTHORIZED"

#: Exactly the five panel features, in the served order.
FEATURE_ORDER: Final[tuple[str, ...]] = ("age", "sex", "cp", "trestbps", "restecg")

#: Classification outcomes. Only ``SCIENTIFIC_R2`` may render science.
KIND_SCIENTIFIC_R2: Final[str] = "SCIENTIFIC_R2"
KIND_STATUS_ONLY: Final[str] = "STATUS_ONLY"
KIND_REFUSED: Final[str] = "REFUSED"

#: Refusal codes, each with its own sentence on screen.
REFUSAL_CODES: Final[tuple[str, ...]] = (
    "not_served",
    "unauthenticated",
    "forbidden",
    "not_found",
    "upstream_unavailable",
    "malformed_json",
    "unknown_schema_version",
    "schema_invalid",
    "not_an_object",
    "unexpected_presentation",
)

SCHEMA_DIR: Final[Path] = (
    Path(__file__).resolve().parent.parent / "data" / "ibee" / "patient_b_v2"
)
SCHEMA_PATH: Final[Path] = SCHEMA_DIR / "patient_b.schema.json"
PRESENTATION_SCHEMA_PATH: Final[Path] = SCHEMA_DIR / "presentation.schema.json"


# --------------------------------------------------------------------- schema
_SCHEMA_CACHE: dict[str, Any] = {}


def presentation_schema() -> dict[str, Any]:
    """The status-only presentation schema, from the same pin."""

    if "presentation" not in _SCHEMA_CACHE:
        _SCHEMA_CACHE["presentation"] = json.loads(
            PRESENTATION_SCHEMA_PATH.read_text(encoding="utf-8")
        )
    return _SCHEMA_CACHE["presentation"]


def patient_b_schema() -> dict[str, Any]:
    """The pinned R2 schema, read once.

    Imported lazily so the dashboard still starts on a machine without
    ``jsonschema``: the consumer then refuses every scientific document rather
    than rendering an unvalidated one.
    """

    if "schema" not in _SCHEMA_CACHE:
        _SCHEMA_CACHE["schema"] = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return _SCHEMA_CACHE["schema"]


def _validator(document: dict[str, Any] | None = None):  # pragma: no cover - import guard
    """A validator for whichever of the two pinned schemas is in play."""

    try:
        from jsonschema import Draft202012Validator
    except ImportError:  # pragma: no cover
        return None
    presentation = (document or {}).get("schema_version") == PRESENTATION_SCHEMA_VERSION
    return Draft202012Validator(presentation_schema() if presentation else patient_b_schema())


# ---------------------------------------------------------------- classification
@dataclass(frozen=True)
class PatientScience:
    """The classified answer, plus the one document that may be rendered."""

    kind: str
    language: str
    document: dict[str, Any] | None = None
    refusal: str = ""
    detail: str = ""
    notes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def renders_science(self) -> bool:
        return self.kind == KIND_SCIENTIFIC_R2 and self.document is not None

    @property
    def renders_status(self) -> bool:
        return self.kind == KIND_STATUS_ONLY and self.document is not None


def classify(document: Any, *, language: str) -> PatientScience:
    """Classify one served body. Fail closed; never upgrade a document."""

    if not isinstance(document, dict):
        return PatientScience(KIND_REFUSED, language, refusal="not_an_object",
                              detail=type(document).__name__)

    if document.get("language") != language:
        return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation", detail="language mismatch")
    version = document.get("schema_version")
    if version == PATIENT_B_SCHEMA_VERSION:
        if document.get("presentation_status") != PATIENT_B_PRESENTATION_STATUS:
            return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                                  detail=str(document.get("presentation_status")))
        if document.get("patient_display_state") != PATIENT_B_DISPLAY_STATE:
            return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                                  detail=str(document.get("patient_display_state")))
        if document.get("role") not in (None, "patient"):
            return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                                  detail=str(document.get("role")))
        validator = _validator()
        if validator is None:  # pragma: no cover - dependency absent
            return PatientScience(KIND_REFUSED, language, refusal="schema_invalid",
                                  detail="jsonschema is not installed")
        errors = sorted(validator.iter_errors(document), key=lambda error: list(error.path))
        if errors:
            first = errors[0]
            # A patient-facing refusal reports *where*, never the validator's
            # message: the message names schema members and would read as content.
            location = "/".join(str(part) for part in first.absolute_path) or "(root)"
            return PatientScience(KIND_REFUSED, language, refusal="schema_invalid",
                                  detail=f"invalid at {location} ({len(errors)} finding(s))")
        if len(document.get("feature_cards") or []) != 5:
            # Belt and braces: the schema already pins exactly five.
            return PatientScience(KIND_REFUSED, language, refusal="schema_invalid",
                                  detail="feature_cards must contain all five features")
        return PatientScience(KIND_SCIENTIFIC_R2, language, document=document)

    if version == PRESENTATION_SCHEMA_VERSION:
        return _classify_status_only(document, language)

    if isinstance(version, str) and version:
        if version.startswith("cardioassist.term1.explanation_patient_b"):
            # A patient-B version this client does not implement. Do not guess.
            return PatientScience(KIND_REFUSED, language, refusal="unknown_schema_version",
                                  detail=version)
        if "explanation" in version or version.startswith("cardioassist."):
            return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                                  detail=version)

    return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                          detail=str(version) if version else "no schema_version")


def _classify_status_only(document: dict[str, Any], language: str) -> PatientScience:
    """Shape A: the status-only presentation, validated as strictly as shape B.

    IBEE-R2's own ``presentation.schema.json`` already enforces the redaction for
    ``role: patient`` — an empty ``binding``, zero ``feature_explanations``, a
    null ``scientific``/``overall_explanation``/``result_binding`` and
    ``patient_display_state: STATUS_ONLY``. Validating against it is therefore the
    whole check; a document that smuggles a score, a card or a binding id cannot
    pass. A *doctor* projection of the same schema is refused: it carries the
    identifiers a patient must never see.
    """

    if document.get("role") != "patient":
        return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                              detail=f"role={document.get('role')!r}")
    if document.get("patient_display_state") != STATUS_ONLY_STATES[0]:
        return PatientScience(KIND_REFUSED, language, refusal="unexpected_presentation",
                              detail=str(document.get("patient_display_state")))
    validator = _validator(document)
    if validator is None:  # pragma: no cover - dependency absent
        return PatientScience(KIND_REFUSED, language, refusal="schema_invalid",
                              detail="jsonschema is not installed")
    errors = sorted(validator.iter_errors(document), key=lambda error: list(error.path))
    if errors:
        first = errors[0]
        location = "/".join(str(part) for part in first.absolute_path) or "(root)"
        return PatientScience(KIND_REFUSED, language, refusal="schema_invalid",
                              detail=f"invalid at {location} ({len(errors)} finding(s))")
    return PatientScience(KIND_STATUS_ONLY, language, document=document)


# ------------------------------------------------------------------- rendering
def _format_score(value: Any) -> str:
    """Print a served number. No rounding away of the served digits."""

    if isinstance(value, float):
        return repr(value)
    return str(value)


def _served_text(value: Any) -> str:
    return "" if value is None else str(value)


def _contribution_line(contribution: dict[str, Any]) -> tuple[str, str]:
    """Direction and magnitude, both taken from the document."""

    direction = _served_text(contribution.get("direction"))
    magnitude = contribution.get("relative_magnitude")
    share = contribution.get("relative_absolute_attribution_share")
    rank = contribution.get("rank_among_nonzero_contributions")
    strength = _served_text(contribution.get("strength"))
    bits = [f"direction = {direction}"]
    if magnitude is not None:
        bits.append(f"relative_magnitude = {_format_score(magnitude)}")
    if share is not None:
        bits.append(f"relative_absolute_attribution_share = {_format_score(share)}")
    bits.append("rank_among_nonzero_contributions = "
                + ("—" if rank is None else str(rank)))
    bits.append(f"strength = {strength}")
    return _served_text(contribution.get("direction_text")), " · ".join(bits)


def _submitted_line(submitted: dict[str, Any]) -> str:
    state = _served_text(submitted.get("state"))
    if state == "present":
        bits = [f"display = {_served_text(submitted.get('display'))}"]
        if submitted.get("unit"):
            bits.append(f"unit = {submitted['unit']}")
        if submitted.get("verified_category_description"):
            bits.append(f"verified category = {submitted['verified_category_description']}")
        if submitted.get("provenance"):
            bits.append(f"provenance = {submitted['provenance']}")
        return " · ".join(bits)
    return (f"missing · reason = {_served_text(submitted.get('missing_reason')) or '—'}"
            + (f" · provenance = {submitted['provenance']}" if submitted.get("provenance") else ""))


def render(document: dict[str, Any], *, language: str) -> None:
    """Draw one validated R2 patient document. Nothing here computes science."""

    import streamlit as st

    from .. import state
    from ..ui import components as ui

    from ..ui import enterprise_format as ef, research_summary
    import math
    def t(en,ar): return ef.tr(language,en,ar)
    score=document.get("research_score") or {}
    try:
        value=float(score["value"])
        if not math.isfinite(value) or not 0<=value<=1: raise ValueError("invalid score")
    except (TypeError,ValueError,KeyError,OverflowError):
        st.error(t("Research result could not be displayed.","تعذر عرض النتيجة البحثية.")); return
    review=document.get("doctor_review") or {}
    ui.card(ef.status_label(review.get("state"),language),ui.paragraph(_served_text(review.get("text"))),tight=True)
    ui.card(t("Your research result explained","شرح نتيجتك البحثية"),ui.paragraph(t("The research model used the five recorded inputs. This is not a diagnosis or a personal disease probability.","النموذج البحثي استخدم البيانات الخمس المسجلة. دي مش نتيجة تشخيص أو نسبة إصابة شخصية.")))
    research_summary.render(document.get("feature_cards") or [],language,"patient")
    ui.banner(t("Educational research only. Not for diagnosis, triage, treatment or self-assessment.","للأبحاث التعليمية فقط، وليس للتشخيص أو الفرز الطبي أو العلاج أو التقييم الذاتي."),tone="warn")
    with st.expander(t("Research score and explanation details","القيمة البحثية وتفاصيل التفسير")):
        st.write(_format_score(score.get("value"))+" / 1")
        st.write(_served_text(score.get("accessible_explanation")))
        st.caption(t("This is not a personal probability or a risk category.","دي مش نسبة إصابة شخصية أو فئة خطر."))
        for row in research_summary.summarize(document.get("feature_cards"),language):
            if row["magnitude"] is not None:
                st.caption(row["label"]+" · "+t("Relative model contribution: ","المساهمة النسبية في النموذج: ")+format(row["magnitude"],".4f"))
        lime=document.get("lime") or {}
        st.write(_served_text(lime.get("status_text")))
    with st.expander(t("Scientific limitations and source","القيود العلمية والمصدر")):
        for limit in document.get("limitations") or []: st.write(str(limit))
        for section in ("source","provenance"):
            item=document.get(section) or {}
            if item.get("text"): st.write(str(item["text"]))
        for notice in document.get("notices") or []: st.caption(str(notice))


def render_refusal(result: PatientScience) -> None:
    """Explain a refusal. No score, card, direction or fixture appears."""

    import streamlit as st

    from .. import state
    from ..ui import components as ui

    ui.banner(state.t("patient.science.refused_banner"), tone="danger", glyph="✕")
    explanation = (
        state.t(f"patient.science.refusal.{result.refusal}")
        if result.refusal in REFUSAL_CODES
        else state.t("patient.science.refusal.generic")
    )
    # Emitted as a plain Markdown block, not inside any HTML helper: an unclosed
    # raw-HTML wrapper would nest it, and a patient reading a refusal must see the
    # sentence itself.
    st.markdown(explanation)
    st.caption(state.t("patient.science.no_fallback"))
    rows = [("refusal", result.refusal or "—")]
    if result.detail:
        rows.append(("detail", result.detail))
    st.markdown(ui.kv(rows), unsafe_allow_html=True)


def render_status_only(document: dict[str, Any] | None) -> None:
    """The ordinary patient projection: status and review state only.

    The fields come from the served document, so the screen cannot show a status
    the backend did not send. Nothing is inferred when a value is absent.
    """

    import streamlit as st

    from .. import state
    from ..ui import components as ui

    from ..ui import enterprise_format as ef
    language=state.language()
    ui.banner(ef.tr(language,"A research explanation is not available for this assessment.","التفسير البحثي غير متاح للتقييم ده."),tone="info",glyph="ⓘ")
    if document:
        status=document.get("status") or {}; assessment=document.get("assessment") or {}; review=assessment.get("review") or {}
        if status.get("text"): st.write(str(status["text"]))
        if review.get("text"): st.write(str(review["text"]))
        with st.expander(ef.tr(language,"Status details","تفاصيل الحالة")):
            st.write(ef.status_label(review.get("state"),language)); st.write(ef.status_label(assessment.get("status"),language))
            for notice in document.get("notices") or []: st.caption(str(notice))


__all__ = [
    "FEATURE_ORDER",
    "KIND_REFUSED",
    "KIND_SCIENTIFIC_R2",
    "KIND_STATUS_ONLY",
    "PATIENT_B_DISPLAY_STATE",
    "PATIENT_B_PRESENTATION_STATUS",
    "PATIENT_B_SCHEMA_VERSION",
    "PRESENTATION_SCHEMA_VERSION",
    "PatientScience",
    "classify",
    "patient_b_schema",
    "presentation_schema",
    "render",
    "render_refusal",
    "render_status_only",
]
