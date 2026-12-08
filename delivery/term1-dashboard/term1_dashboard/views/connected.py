"""Transport-mode selection, sign-in and the operational screens.

This module is the only place that decides *how* the dashboard is connected. It
is deliberately separate from ``views/patient.py``, ``views/doctor.py`` and
``views/patient_b_study.py``:

* the demonstration screens keep rendering the pinned IBEE fixtures exactly as
  reviewer-approved in UI01–UI04/UI-R1;
* the connected screens below render served responses only;
* the design study stays in the demonstration area and is never reachable from a
  connected patient or doctor session.

No screen here computes a scientific value. Where the served contract withholds
something, the screen says it withheld it.
"""
from __future__ import annotations

import datetime as _dt
import re
from typing import Any, Callable, Final

import streamlit as st

from .. import client, state
from ..i18n import catalog
from ..transport import (CAPABILITIES, D5C_DEPENDENCIES, ReturnedBodyError, TransportError,
                         UnsupportedCapability)
from ..transport import contract as c
from ..ui import components as ui
from ..ui import enterprise_format as ef

def T(en, ar): return ef.tr(state.language(), en, ar)
def FL(field): return ef.field_label(field, state.language())
def CAT(field, value): return ef.category(field, value, state.language())
def SL(value): return ef.status_label(value, state.language())
def ST(item): return SL(ef.effective_status(item))
def SRC(value): return ef.source_label(value, state.language())
def DL(value): return ef.date_label(value, state.language())

from . import doctor, patient_response, patient_science

PANEL_ORDER: Final[tuple[str, ...]] = ("age", "sex", "cp", "trestbps", "restecg")
MANDATORY: Final[frozenset[str]] = frozenset(("age", "sex", "cp"))
OPTIONAL: Final[frozenset[str]] = frozenset(("trestbps", "restecg"))
MISSING_REASONS: Final[tuple[str, ...]] = ("not_provided", "not_measured", "not_available_at_time", "unknown")

PATIENT_SCREENS: Final[tuple[str, ...]] = (
    "overview",
    "profile",
    "assessment",
    "assessments",
    "patient_science",
    "documents",
    "messages",
    "notifications",
    "history",
    "account",
)
DOCTOR_SCREENS: Final[tuple[str, ...]] = (
    "patients",
    "queue",
    "scientific",
    "enrolment",
    "history",
    "account",
)
ADMIN_SCREENS: Final[tuple[str, ...]] = ("admin", "account")

SCREEN_KEYS: Final[dict[str, str]] = {
    "overview": "connected.nav_overview",
    "profile": "connected.nav_profile",
    "assessment": "connected.nav_assessment",
    "assessments": "connected.nav_assessments",
    "patient_science": "connected.nav_patient_science",
    "documents": "connected.nav_documents",
    "messages": "connected.nav_messages",
    "notifications": "connected.nav_notifications",
    "history": "connected.nav_history",
    "account": "connected.nav_account",
    "patients": "connected.nav_patients",
    "queue": "connected.nav_review_queue",
    "scientific": "connected.nav_scientific",
    "enrolment": "connected.nav_enrolment",
    "admin": "connected.nav_admin",
}

#: The served review vocabulary, with the reason codes the backend accepts for
#: each decision (``constants.REASON_CODES_BY_DECISION``).
DECISION_REASONS: Final[dict[str, tuple[str, ...]]] = c.REASON_CODES_BY_DECISION

#: The served attestation codes (``constants.ATTESTATION_CODES``).
ATTESTATIONS: Final[tuple[str, ...]] = (
    "PRIOR_IN_PERSON_VISIT_DEMO",
    "PRIOR_TELEHEALTH_VISIT_DEMO",
)

#: The demo templates the backend admits by content (``fixture_manifest.json``).
DEMO_TEMPLATES: Final[dict[str, tuple[str, str]]] = {
    "RESTING_CARDIAC_DEMO_REPORT": ("CAI-DEMO-RESTING-CARDIAC-REPORT-V1", "resting cardiac demo report"),
    "UNRELATED_LAB_DEMO_REPORT": ("CAI-DEMO-UNRELATED-LABS-V1", "unrelated labs demo report"),
}


# --------------------------------------------------------------------- helpers
def screens_for(role: str) -> tuple[str, ...]:
    if role == "patient":
        return PATIENT_SCREENS
    if role == "doctor":
        return DOCTOR_SCREENS
    if role == "admin":
        return ADMIN_SCREENS
    return ()


def current_screen() -> str:
    role = client.role()
    options = screens_for(role)
    saved = st.session_state.get("connected_screen")
    if saved in options:
        return str(saved)
    return options[0] if options else ""


def set_screen(key: str) -> None:
    if key not in screens_for(client.role()):
        # A screen outside the session's role is refused, not silently applied.
        raise client.WrongRole(client.role(), key)
    st.session_state["connected_screen"] = key


def _error_block(error: BaseException) -> None:
    described = client.record_error(error)
    messages={"forbidden":T("Your account cannot perform this action.","حسابك لا يملك صلاحية تنفيذ الإجراء ده."),"ocr_inference_not_authorized":T("Report analysis is not authorized for this deployment.","تحليل التقرير غير مصرح به في النسخة دي."),"real_ai_not_authorized":T("Research analysis is currently unavailable.","التحليل البحثي غير متاح حاليًا."),"validation_failed":T("Check the submitted information and try again only after correcting it.","راجع البيانات المدخلة وصححها قبل المحاولة مرة تانية.")}
    ui.banner(messages.get(described.get("code"),T("The request could not be completed.","تعذر تنفيذ الطلب.")),tone="danger",glyph="✕")
    st.caption(T("Reference: ","مرجع الخطأ: ")+str(described.get("code") or "—")+(" · HTTP "+str(described["status"]) if described.get("status") else ""))
    if described.get("message"): st.caption(str(described["message"]))


def guarded(action: Callable[[], Any]) -> Any:
    """Run a page action, rendering a typed failure instead of falling back."""

    try:
        value = action()
    except client.WrongRole as error:
        _error_block(error)
        return None
    except UnsupportedCapability as error:
        _error_block(error)
        return None
    except TransportError as error:
        if error.code == "session_expired" or (error.status == 401):
            ui.banner(state.t("connected.session_expired"), tone="danger", glyph="✕")
            client.sign_out()
            st.rerun()
        elif error.code in ("upstream_unavailable", "not_connected"):
            ui.banner(state.t("connected.backend_unavailable"), tone="danger", glyph="✕")
            st.caption(str(error))
        else:
            _error_block(error)
        return None
    except c.RequestShapeError as error:
        st.error(str(error))
        return None
    client.clear_error()
    return value


def _last_error_notice() -> None:
    error = client.last_error()
    if not error:
        return
    with st.container():
        ui.banner(state.t("connected.error_title"), tone="warn", glyph="!")
        st.caption(f"code = {error['code']}" + (f" · status = {error['status']}" if error.get("status") else ""))
        if st.button(state.t("connected.dismiss"), key="dismiss_last_error"):
            client.clear_error()
            st.rerun()


# ------------------------------------------------------------- mode + sign-in
def mode_gate() -> None:
    """The first screen of the app: choose a mode, explicitly."""

    st.subheader(state.t("connected.mode_label"))
    options = (client.MODE_DEMO, client.MODE_CONNECTED)
    labels = (state.t("connected.mode_demo"), state.t("connected.mode_connected"))
    current = client.mode()
    choice = st.radio(
        state.t("connected.mode_label"),
        options=labels,
        index=options.index(current),
        key="mode_radio",
    )
    chosen = options[labels.index(choice)]
    st.caption(state.t("connected.mode_demo_note") if chosen == client.MODE_DEMO
               else state.t("connected.mode_connected_note"))

    if chosen == client.MODE_DEMO:
        if st.button(state.t("connected.enter_demo"), key="enter_demo", type="primary"):
            client.start_demo()
            st.rerun()
        return

    url = st.text_input(
        state.t("connected.base_url"),
        value=client.base_url(),
        key="connected_base_url_input",
        help=state.t("connected.base_url_help"),
    )
    if not url.strip():
        ui.banner(state.t("connected.no_backend"), tone="warn", glyph="!")
    if st.button(state.t("connected.enter_connected"), key="enter_connected", type="primary"):
        if not url.strip():
            st.error(state.t("connected.no_backend"))
        else:
            client._connection().base_url = url.strip().rstrip("/")
            client._set_mode(client.MODE_CONNECTED)
            st.rerun()


def signin_screen() -> None:
    conn = client.connection()
    st.subheader(state.t("connected.signin_title"))
    st.write(state.t("connected.signin_lead"))
    st.caption(f"base_url = {conn.base_url or client.base_url() or '—'}")

    with st.form("connected_signin", clear_on_submit=False):
        email = st.text_input(state.t("connected.email"), key="connected_email")
        password = st.text_input(state.t("connected.password"), type="password", key="connected_password")
        submitted = st.form_submit_button(state.t("connected.signin"), type="primary")
    if submitted:
        if "@" not in email or not password:
            st.error(state.t("patient.auth.validation_email"))
        else:
            def attempt() -> Any:
                return client.login(email, password)

            if guarded(attempt) is not None:
                st.rerun()
    if st.button(state.t("connected.enter_demo"), key="signin_back_to_demo"):
        client.start_demo()
        st.rerun()


def password_gate() -> None:
    """A temporary-password account can do exactly three things: read, change, leave."""

    conn = client.connection()
    st.subheader(state.t("connected.change_password"))
    ui.banner(state.t("connected.password_change_required"), tone="warn", glyph="!")
    st.caption(state.t("connected.password_policy"))
    with st.form("connected_password_change"):
        current = st.text_input(state.t("connected.current_password"), type="password", key="pw_current")
        new = st.text_input(state.t("connected.new_password"), type="password", key="pw_new")
        repeat = st.text_input(state.t("connected.new_password"), type="password", key="pw_repeat")
        submitted = st.form_submit_button(state.t("connected.change_password"), type="primary")
    if submitted:
        if new != repeat:
            st.error(state.t("patient.auth.validation_consent"))
        else:
            def change() -> Any:
                return client.change_password(current, new)

            if guarded(change) is not None:
                st.success(state.t("connected.password_changed"))
                st.rerun()
    if st.button(state.t("connected.signout"), key="password_gate_signout"):
        client.sign_out()
        st.rerun()


# --------------------------------------------------------------- chrome pieces
def navigate_to(choice: str) -> None:
    if choice == current_screen():
        return
    # Validate role before changing screen or cache.
    set_screen(choice)
    client.clear_error()
    client.invalidate("assessments","assessment","review_queue","doctor_history","scientific","notifications","messages","history","documents","extraction","health_profile","assigned_patients","assignments")
    st.rerun()


def top_navigation(role: str) -> None:
    options=screens_for(role)
    if not options: return
    labels={"overview":T("Home","الرئيسية"),"profile":T("Health profile","الملف الصحي"),"assessment":T("New assessment","تقييم جديد"),"assessments":T("Assessments","التقييمات"),"patient_science":T("Results","النتائج"),"documents":T("Reports","التقارير"),"messages":T("Messages","الرسائل"),"notifications":T("Notifications","الإشعارات"),"history":T("History","السجل"),"account":T("Account","الحساب"),"patients":T("Patients","المرضى"),"queue":T("Review queue","المراجعات"),"scientific":T("Results & follow-up","النتائج والمتابعة"),"enrolment":T("Visits & invitations","الزيارات والدعوات"),"admin":T("Doctor accounts","حسابات الأطباء")}
    direct={"doctor":("patients","queue","scientific","enrolment","history"),"patient":("overview","profile","assessment","assessments","patient_science","documents"),"admin":("admin",)}.get(role,())
    direct=tuple(k for k in direct if k in options)
    extra=tuple(k for k in options if k not in direct and k!="account")
    current=current_screen()
    with st.container(key="enterprise_topnav",horizontal=True,vertical_alignment="center",gap=None,width="content"):
        for key in direct:
            if st.button(labels[key],key="topnav_"+key,type="primary" if key==current else "secondary",width="content"):
                navigate_to(key)
        if extra:
            more=labels[current] if current in extra else T("More","المزيد")
            with st.popover(more,help=T("More pages","صفحات أخرى")):
                for key in extra:
                    if st.button(labels[key],key="topnav_more_"+key,type="primary" if key==current else "secondary",use_container_width=True):
                        navigate_to(key)

def sidebar(role: str) -> tuple[str, ...]:
    options = screens_for(role)
    icons={"overview":"⌂", "profile":"♡", "assessment":"＋", "assessments":"▤", "patient_science":"◉", "documents":"▧", "messages":"✉", "notifications":"♧", "history":"◷", "account":"⚙", "patients":"♙", "queue":"✓", "scientific":"◉", "enrolment":"＋", "admin":"♙"}
    st.caption(T("WORKSPACE", "مساحة العمل"))
    for key in options:
        if st.button(icons.get(key,"•")+"  "+state.t(SCREEN_KEYS[key]), key="enterprise_nav_"+key,
                     type="primary" if key==current_screen() else "secondary", use_container_width=True):
            if key != current_screen():
                client.clear_error()
                client.invalidate("assessments", "assessment", "review_queue", "doctor_history", "scientific", "notifications", "messages", "history", "documents", "extraction", "health_profile", "assigned_patients", "assignments")
                set_screen(key)
                st.rerun()
    return options


def identity_card() -> None:
    conn=client.connection()
    label={"doctor":T("Doctor","الطبيب"),"patient":T("Patient","المريض"),"admin":T("Administrator","مسؤول النظام")}.get(conn.role, "—")
    ui.card(conn.display_name or label, ui.paragraph(SL(conn.status)), tight=True)


def sign_out_button(key: str = "sidebar_signout") -> None:
    if st.button(state.t("connected.signout"), key=key):
        client.sign_out()
        st.rerun()


# ------------------------------------------------------------- patient: profile
def _panel_widgets(profile: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], bool]:
    """The five-field editor over the served panel rules.

    Returns ``(inputs, units, missing_reasons, complete)``. Units are the only
    derived thing here, and they are derived from the *contract's* fixed unit
    tokens (years, mmHg), not from a model.
    """

    values: dict[str, Any] = {}
    reasons: dict[str, Any] = {}
    stored_inputs = profile.get("inputs") or {}
    stored_reasons = profile.get("missing_reasons") or {}
    reasons_valid = True

    left, right = st.columns(2)
    with left:
        age = st.number_input(
            FL("age"), min_value=0, max_value=120, step=1,
            value=stored_inputs.get("age"), key="panel_age",
        )
        values["age"] = int(age) if age is not None else None
        sex = st.selectbox(FL("sex"), options=[0, 1], index=[0, 1].index(stored_inputs["sex"]) if stored_inputs.get("sex") in [0,1] else None,
                           key="panel_sex", format_func=lambda v: CAT("sex",v))
        values["sex"] = int(sex) if sex is not None else None
        cp = st.selectbox(FL("cp"), options=[1, 2, 3, 4],
                          index=[1, 2, 3, 4].index(stored_inputs["cp"]) if stored_inputs.get("cp") in [1,2,3,4] else None,
                          key="panel_cp", format_func=lambda v: CAT("cp",v))
        values["cp"] = int(cp) if cp is not None else None
    with right:
        for field in ("trestbps", "restecg"):
            present = stored_inputs.get(field)
            record = st.checkbox(
                T("Not available: ","غير متاح: ")+FL(field),
                value=present is None,
                key=f"panel_missing_{field}",
                help=T("Use the recorded value; do not guess.","استخدم القيمة المسجلة ولا تخمن."),
            )
            if record:
                reason = st.selectbox(
                    state.t("patient.panel.missing_reason"), options=MISSING_REASONS,
                    index=MISSING_REASONS.index(stored_reasons.get(field, "not_provided")),format_func=ef.reason_label(state.language()),
                    key=f"panel_reason_{field}",
                )
                if reason == "not_provided":
                    # Structural omission is not an explicit missing measurement.
                    if present is not None:
                        reasons_valid = False
                else:
                    values[field] = None
                    reasons[field] = reason
            else:
                if field == "trestbps":
                    values[field] = st.number_input(FL(field), min_value=40, max_value=300, step=1,
                                                        value=present, key="panel_trestbps")
                    if values[field] is None: reasons_valid=False
                else:
                    values[field] = st.selectbox(FL(field), options=[0, 1, 2],
                                                     index=[0, 1, 2].index(present) if present in [0,1,2] else None,
                                                     key="panel_restecg", format_func=lambda v: CAT(field,v))
                    if values[field] is None: reasons_valid=False

    units = {field: "years" for field in ("age",) if values.get("age") is not None}
    if values.get("trestbps") is not None:
        units["trestbps"] = "mmHg"
    # Completeness follows the served rule: the profile is COMPLETE when the
    # three mandatory history fields are present. An optional field recorded as
    # missing keeps its reason and does not make the profile incomplete.
    complete = reasons_valid and all(values.get(field) is not None for field in sorted(MANDATORY))
    return values, units, reasons, complete


def _read_profile_for_editor() -> dict[str, Any]:
    try:
        return client.health_profile()
    except TransportError as error:
        if error.status == 404 and error.code == "health_profile_not_found":
            # Editor-only empty form; not a stored profile or a fallback result.
            return {"inputs": {}, "units": {}, "missing_reasons": {}}
        raise


def profile_screen() -> None:
    st.subheader(state.t("connected.profile.title"))
    st.write(T("Review or update your five recorded research inputs.","راجع أو حدّث البيانات البحثية الخمس المسجلة."))
    profile = guarded(_read_profile_for_editor)
    if profile is None:
        return
    initial = "health_profile_id" not in profile
    status = str(profile.get("status") or "")
    if initial:
        st.info("No stored profile yet. Enter the synthetic panel and save the first version."
                if state.language() == "en" else
                "لا يوجد ملف صحي محفوظ بعد. أدخل البيانات الاصطناعية واحفظ الإصدار الأول.")
    else:
        ui.card(
            state.t("connected.profile.title"),
            ui.kv(
                [
                    (state.t("connected.profile.version"), str(profile.get("version_number", "—"))),
                    (state.t("connected.profile.status"), SL(status)),

                    (state.t("patient.assessment.source"), SRC((profile.get("provenance") or {}).get("source_kind"))),
                ]
            ),

        )
    if status != "COMPLETE":
        ui.banner(state.t("connected.profile.incomplete"), tone="warn", glyph="!")

    st.markdown(f"#### {state.t('patient.panel.title')}")
    inputs, units, reasons, complete = _panel_widgets(profile)
    st.caption(T("Copy the recorded categories from the synthetic source; do not infer them from symptoms or ECG images.","انقل الفئات المسجلة من المصدر الاصطناعي ولا تستنتجها من الأعراض أو صور رسم القلب."))
    if st.button(state.t("connected.profile.save"), key="save_profile", type="primary"):
        if not complete:
            st.error(state.t("patient.panel.missing_reason_required"))
        else:
            def save() -> Any:
                return client.patch_health_profile(
                    inputs=inputs, units=units, missing_reasons=reasons,
                    version=None if initial else int(profile["version_number"]),
                )

            saved = guarded(save)
            if saved is not None:
                st.success(state.t("connected.profile.saved"))
                st.rerun()


# --------------------------------------------------------- patient: assessment
def _assignment_id() -> str:
    data = client.assignments()
    for item in data.get("assignments") or []:
        if item.get("active"):
            return str(item["assignment_id"])
    return ""


def assessment_screen() -> None:
    st.subheader(state.t("connected.assessment.title"))
    st.write(T("Review the saved values before submitting a research assessment.","راجع القيم المحفوظة قبل إرسال التقييم البحثي."))
    profile = guarded(client.health_profile)
    if profile is None:
        return
    if str(profile.get("status")) != "COMPLETE":
        ui.banner(state.t("connected.profile.incomplete"), tone="warn", glyph="!")
    assignment_id = _assignment_id()
    if not assignment_id:
        ui.banner(state.t("connected.assessment.no_assignment"), tone="warn", glyph="!")
        return
    ui.card(T("Saved profile ready for review","الملف المحفوظ جاهز للمراجعة"),ui.paragraph(T("Check the recorded inputs below before submitting.","راجع البيانات المسجلة قبل الإرسال.")))
    with st.expander(T("Assessment references","مراجع التقييم")):
        st.json({"assignment_id":assignment_id,"profile_version":profile.get("version_number"),"profile_sha256":profile.get("profile_sha256")})
    st.dataframe([{T("Field","البيان"):FL(k),T("Recorded value","القيمة المسجلة"):CAT(k,(profile.get("inputs") or {}).get(k))} for k in PANEL_ORDER],hide_index=True,width="stretch")
    st.info(T("Submitting sends a research assessment to the existing service. A result depends on current authorization and analysis availability; if unavailable, no result is generated.","الإرسال بيطلب تقييم بحثي من الخدمة الحالية. النتيجة بتعتمد على الصلاحية وتوفر التحليل؛ ولو غير متاح مش هتظهر نتيجة."))
    if st.button(state.t("connected.assessment.submit"), key="submit_assessment", type="primary", disabled=profile.get("status")!="COMPLETE"):
        def submit() -> Any:
            return client.create_assessment(assignment_id=assignment_id,
                                            health_profile_id=str(profile["health_profile_id"]))

        payload = guarded(submit)
        if payload is not None:
            st.success(state.t("connected.assessment.submitted"))
            st.caption(f"assessment_id = {payload.get('assessment_id')} · status = {payload.get('status')}")
            st.session_state["connected_assessment_id"] = payload.get("assessment_id")
            st.session_state.pop("enterprise_assessment_pick", None)
            set_screen("assessments")
            st.rerun()


def overview_screen() -> None:
    st.subheader(T("Your workspace","مساحة عملك"))
    st.write(T("Review your recorded assessments, reports and doctor follow-up.","تابع تقييماتك المسجلة وتقاريرك وملاحظات الطبيب."))
    data=guarded(client.assessments)
    if data is None: return
    items=data.get("items") or []
    cols=st.columns(4)
    for col,title,value in zip(cols,[T("Assessments","التقييمات"),T("Reviewed & accepted","تمت المراجعة والقبول"),T("Waiting for review","بانتظار المراجعة"),T("Analysis unavailable","التحليل غير متاح")],[len(items),sum(i.get("review_state")=="ACCEPTED" for i in items),sum(ef.effective_status(i)=="PENDING_REVIEW" for i in items),sum(i.get("status")=="INFERENCE_UNAVAILABLE" for i in items)]): col.metric(title,value)
    if items:
        latest=items[0]
        ui.card(T("Latest assessment","أحدث تقييم"),ui.kv([(T("Assessment workflow","مسار التقييم"),ST(latest)),(T("Date","التاريخ"),DL(latest.get("created_at"))),(T("Source","المصدر"),SRC(latest.get("source_kind"))),(T("Recorded review","المراجعة المسجلة"),SL(latest.get("review_state")))]))
    for col,(key,label) in zip(st.columns(3),[("assessments",T("Open assessments","افتح التقييمات")),("documents",T("Open reports","افتح التقارير")),("messages",T("Read follow-up","اقرأ المتابعة"))]):
        with col:
            if st.button(label,key="connected_home_"+key,use_container_width=True,type="primary" if key=="assessments" else "secondary"):
                client.invalidate("assessments","assessment","documents","messages");set_screen(key);st.rerun()


def assessments_screen() -> None:
    st.subheader(T("My assessments","تقييماتي"))
    data=guarded(client.assessments)
    if data is None: return
    items=data.get("items") or []
    if not items:
        st.info(T("No assessments yet.","لا توجد تقييمات بعد.")); return
    cols=st.columns(3)
    for col,title,num in zip(cols,[T("Assessments shown","التقييمات المعروضة"),T("Reviews accepted","المراجعات المقبولة"),T("Awaiting review","بانتظار المراجعة")],[len(items),sum(i.get("review_state")=="ACCEPTED" for i in items),sum(ef.effective_status(i)=="PENDING_REVIEW" for i in items)]):
        col.metric(title,num)
    st.dataframe([{T("Reference","المرجع"):str(i.get("assessment_id"))[:8],T("Workflow","مسار التقييم"):ST(i),T("Review","المراجعة"):SL(i.get("review_state")),T("Source","المصدر"):SRC(i.get("source_kind")),T("Date","التاريخ"):DL(i.get("created_at"))} for i in items],hide_index=True,width="stretch")
    labels=[f"{DL(i.get('created_at'))} · {ST(i)} · {str(i.get('assessment_id'))[:8]}" for i in items]
    known=st.session_state.get("connected_assessment_id")
    index=next((n for n,i in enumerate(items) if i.get("assessment_id")==known),0)
    choice=st.selectbox(T("Open assessment","افتح التقييم"),labels,index=index,key="enterprise_assessment_pick")
    selected=items[labels.index(choice)]; aid=str(selected["assessment_id"])
    detail=guarded(lambda:client.assessment(aid))
    if detail is None: return
    merged={**selected,**{k:v for k,v in detail.items() if v is not None}}
    status=ef.effective_status(merged)
    ui.card(T("Assessment details","تفاصيل التقييم"),ui.kv([(T("Workflow","مسار التقييم"),ST(merged)),(T("Date","التاريخ"),DL(merged.get("created_at"))),(T("Source","المصدر"),SRC(merged.get("source_kind"))),(T("Review","المراجعة"),SL(merged.get("review_state")))]))
    if st.button(T("Refresh assessment","تحديث التقييم"),key="refresh_assessment"):
        client.invalidate("assessments","assessment"); st.rerun()
    with st.expander(T("Technical record","السجل التقني")):
        st.json({k:merged.get(k) for k in ("assessment_id","status","review_state","review_version","source_kind","reason_code")})
    if merged.get("status")=="PENDING_REVIEW":
        patient_science_screen(aid)
    elif status=="INFERENCE_UNAVAILABLE":
        st.warning(T("Analysis was unavailable for this assessment. No research result exists.","لم يكن التحليل متاحًا لهذا التقييم ولا توجد نتيجة بحثية."))


def _ocr_confirmed_panel(document_id: str, extraction: dict[str, Any]) -> None:
    """Submit the confirmed extraction for an OCR-confirmed assessment.

    The body carries ``ocr_source`` = {document_id, extraction_id,
    extraction_version} and **no** ``panel_input``: the backend re-reads the five
    values from the confirmed extraction, so a caller cannot substitute manual
    values and the provenance cannot be relabelled manual.
    """

    capability = CAPABILITIES["assessments.create_ocr"]
    st.markdown(f"#### {state.t('connected.ocr_assessment.title')}")
    st.write(state.t("connected.ocr_assessment.lead"))
    st.caption(T("Uses the confirmed report values without substituting manual inputs.","يستخدم القيم المؤكدة من التقرير دون استبدالها بقيم يدوية."))
    with st.expander(T("Report reference","مرجع التقرير")):
        st.write(document_id); st.write(str(extraction.get("extraction_id"))); st.write(str(extraction.get("extraction_version")))
    st.info(T("A research result is produced only when the service is authorized and available. The confirmed report stays recorded even if analysis is unavailable.","النتيجة البحثية بتظهر بس لو الخدمة متاحة ومصرح بيها. التقرير المؤكد يفضل محفوظ لو التحليل غير متاح."))

    assignment_id = _assignment_id()
    if not assignment_id:
        ui.banner(state.t("connected.assessment.no_assignment"), tone="warn", glyph="!")
        return
    profile = guarded(client.health_profile)
    if profile is None:
        return
    if st.button(state.t("connected.ocr_assessment.submit"), key="submit_ocr_assessment",
                 type="primary"):
        payload = guarded(lambda: client.create_ocr_assessment(
            assignment_id=assignment_id,
            health_profile_id=str(profile["health_profile_id"]),
            document_id=document_id,
            extraction_id=str(extraction["extraction_id"]),
            extraction_version=int(extraction["extraction_version"]),
        ))
        if payload is not None:
            st.success(state.t("connected.ocr_assessment.submitted"))
            st.caption(f"assessment_id = {payload.get('assessment_id')} · "
                       f"input_mode = ocr_confirmed · status = {payload.get('status')}")
            st.session_state["connected_assessment_id"] = payload.get("assessment_id")
            st.session_state.pop("enterprise_assessment_pick", None)
            set_screen("assessments")
            st.rerun()


# ------------------------------------------------- patient: scientific read
def patient_science_screen(assessment_id: str | None = None) -> None:
    """The patient scientific read: strict two-shape consumer, fail closed.

    The backend's answer decides everything. There is no switch on this screen
    that can produce science: if the backend serves the pending route it will
    answer either a status-only document or a validated IBEE-R2 patient
    document; anything else is rendered as a refusal with no content.
    """

    st.subheader(state.t("patient.science.title"))
    st.write(T("Explore the recorded research result and its contributing features.","اطلع على النتيجة البحثية المسجلة والعوامل المساهمة فيها."))

    capability = CAPABILITIES["patient.scientific_read"]
    probe = state.patient_science_endpoint_probe()
    if not capability.available and not (
        capability.state == "PENDING_D5_D" and probe
    ):
        ui.banner(state.t("patient.science.pending_banner"), tone="warn", glyph="⊘")
        ui.card(
            state.t("patient.science.pending_title"),
            ui.kv(
                [
                    ("capability", "patient.scientific_read"),
                    ("state", capability.state),
                    ("method", str(capability.method or "—")),
                    ("path", str(capability.path or "—")),
                    ("dependency", str(capability.d5c_dependency or "—")),
                ]
            ),
        )
        st.caption(state.t("patient.science.pending_lead"))
        patient_science.render_status_only(None)
        return

    if capability.state == "PENDING_D5_D" and not probe:
        # Default build: the pinned inventory has no route, so nothing is sent.
        ui.banner(state.t("patient.science.pending_banner"), tone="warn", glyph="⊘")
        return

    if assessment_id is None:
        data = guarded(client.assessments)
        items = (data or {}).get("items") or []
        if not items:
            ui.banner(state.t("connected.assessment.none"), tone="info", glyph="ⓘ")
            return
        labels = [
            f"{DL(item.get('created_at'))} · {ST(item)} · {str(item.get('assessment_id'))[:8]}"
            for item in items
        ]
        known = st.session_state.get("connected_assessment_id")
        index = next(
            (position for position, item in enumerate(items)
             if str(item.get("assessment_id")) == str(known)),
            0,
        )
        choice = st.selectbox(state.t("patient.assessment.assessment_id"),
                              options=labels, index=index, key="patient_science_pick")
        assessment_id = str(items[labels.index(choice)]["assessment_id"])

    language = state.language()
    # Language affects presentation only; the server still authorizes the read.

    def read() -> Any:
        return client.patient_scientific_read(assessment_id, language,
                                               route_available=probe)

    try:
        document = read()
    except UnsupportedCapability as error:
        ui.banner(state.t("patient.science.pending_banner"), tone="warn", glyph="⊘")
        st.caption(str(error))
        patient_science.render_status_only(None)
        return
    except ReturnedBodyError as error:
        result = patient_science.PatientScience(
            patient_science.KIND_REFUSED, language, refusal="malformed_json", detail=str(error)
        )
        patient_science.render_refusal(result)
        return
    except TransportError as error:
        if error.code == "not_served":
            refusal = "not_served"
        else:
            refusal = {
                401: "unauthenticated",
                403: "forbidden",
                404: "not_found",
            }.get(int(error.status or 0), "upstream_unavailable")
        result = patient_science.PatientScience(
            patient_science.KIND_REFUSED, language, refusal=refusal,
            detail=f"{error.code}: {error}",
        )
        patient_science.render_refusal(result)
        return

    result = patient_science.classify(document, language=language)
    if result.renders_science:
        patient_science.render(result.document or {}, language=language)
    elif result.renders_status:
        patient_science.render_status_only(result.document)
    else:
        patient_science.render_refusal(result)


# ---------------------------------------------------------- patient: documents
def documents_screen() -> None:
    st.subheader(state.t("connected.documents.title"))
    st.write(T("Upload a supported synthetic report, extract its values and review them before confirmation.","ارفع تقريرًا اصطناعيًا مدعومًا واستخرج القيم وراجعها قبل التأكيد."))
    st.caption(T("Only supported synthetic report templates. Confirm extracted values before requesting analysis.","قوالب التقارير الاصطناعية المدعومة فقط. أكد القيم المستخرجة قبل طلب التحليل."))

    with st.expander(state.t("connected.documents.upload"), expanded=False):
        kind_label = st.selectbox(state.t("connected.documents.template"),
                                  options=[v[1] for v in DEMO_TEMPLATES.values()],
                                  key="upload_template_label")
        kind = next(k for k, v in DEMO_TEMPLATES.items() if v[1] == kind_label)
        uploaded = st.file_uploader(state.t("connected.documents.file"),
                                    type=["pdf", "png", "jpg", "jpeg"], key="upload_file")
        st.caption(state.t("connected.documents.upload_media"))
        if st.button(state.t("connected.documents.upload"), key="do_upload", type="primary"):
            if uploaded is None:
                st.error(state.t("connected.documents.file"))
            else:
                content = uploaded.getvalue()
                media = c.UPLOAD_EXTENSIONS.get(uploaded.name.rsplit(".", 1)[-1].lower(), "")
                if media not in c.UPLOAD_MEDIA_TYPES or len(content) > c.UPLOAD_MAX_BYTES:
                    st.error(state.t("connected.documents.upload_media"))
                else:
                    def upload() -> Any:
                        return client.upload_document(
                            filename=uploaded.name, content=content, media_type=media,
                            document_kind=kind, fixture_template_id=DEMO_TEMPLATES[kind][0],
                        )

                    payload = guarded(upload)
                    if payload is not None:
                        st.success(state.t("connected.documents.uploaded"))
                        st.caption(f"document_id = {payload.get('document_id')} · status = {payload.get('status')}")

    data = guarded(client.documents)
    if data is None:
        return
    items = data.get("items") or []
    st.markdown(f"#### {state.t('connected.documents.list')}")
    if not items:
        ui.banner(state.t("connected.documents.none"), tone="info", glyph="ⓘ")
        return
    labels = [f"{DL(item.get('created_at'))} · {T('Resting cardiac report','تقرير القلب أثناء الراحة') if item.get('document_kind')=='RESTING_CARDIAC_DEMO_REPORT' else T('Other supported report','تقرير مدعوم آخر')} · {str(item.get('document_id'))[:8]}" for item in items]
    choice = st.selectbox(state.t("connected.documents.list"), options=labels, key="document_pick")
    document = items[labels.index(choice)]
    document_id = str(document["document_id"])

    ui.card(T("Report details","تفاصيل التقرير"),ui.paragraph(SL(document.get("latest_extraction_status") or document.get("status"))))
    with st.expander(T("Technical document details","التفاصيل التقنية للمستند")):
        ui.card(
            state.t("connected.documents.metadata"),
            ui.kv(
                [
                    ("document_id", document_id),
                    (state.t("common.status"), str(document.get("status"))),
                    ("document_kind", str(document.get("document_kind"))),
                    ("fixture_template_id", str(document.get("fixture_template_id"))),
                    ("declared_media_type", str(document.get("declared_media_type"))),
                    ("byte_size", str(document.get("byte_size"))),
                    ("content_sha256", str(document.get("content_sha256"))),
                    ("latest_extraction_status", str(document.get("latest_extraction_status") or "—")),
                ]
            ),
        )

    if st.button(state.t("connected.documents.download"), key="download_document"):
        loaded = guarded(lambda: client.document_bytes(document_id))
        if loaded is not None:
            content, media = loaded
            st.success(state.t("connected.documents.downloaded"))
            st.download_button(
                state.t("connected.documents.download"),
                data=content,
                file_name=f"{document_id}.{ 'pdf' if media == 'application/pdf' else ('png' if media == 'image/png' else 'jpg')}",
                mime=media or "application/octet-stream",
                key="download_document_button",
            )

    if document.get("latest_extraction_status")=="CONFIRMED_BY_PATIENT":
        st.caption(T("This extraction has been confirmed. The existing confirmed values are preserved.","تم تأكيد الاستخراج. القيم المؤكدة الحالية محفوظة."))
    col_extract, col_confirm = st.columns(2)
    with col_extract:
        if st.button(state.t("connected.documents.extract"), key="run_extract", type="primary", disabled=document.get("latest_extraction_status")=="CONFIRMED_BY_PATIENT"):
            payload = guarded(lambda: client.extract_document(document_id))
            if payload is not None:
                status = str(payload.get("extraction_status") or "")
                if status == "UNSUPPORTED_TEMPLATE":
                    ui.banner(state.t("connected.documents.unsupported_template"), tone="warn", glyph="⊘")
                else:
                    st.success(state.t("connected.documents.extracted"))
                    if status == "NEEDS_MANUAL_REVIEW":
                        st.caption(state.t("connected.documents.needs_review"))

    def read_extraction():
        try: return client.extraction(document_id)
        except TransportError as error:
            if error.status==404 and error.code=="extraction_not_found": return {}
            raise
    extraction_payload = guarded(read_extraction)
    if extraction_payload is None:
        return
    if not extraction_payload:
        ui.banner(state.t("connected.documents.extraction_none"), tone="info", glyph="ⓘ")
        return
    fields = extraction_payload.get("fields") or []
    st.markdown("#### "+T("Extracted report values","القيم المستخرجة من التقرير"))
    st.caption(SL(extraction_payload.get("extraction_status")))
    rows = [
        {
            state.t("connected.documents.field"): FL(field.get("field_name")),
            state.t("connected.documents.raw"): field.get("raw_text"),
            state.t("connected.documents.value"): CAT(field.get("field_name"),field.get("confirmed_value_json") if extraction_payload.get("is_confirmed") else field.get("typed_value_json")),
            state.t("connected.documents.parse"): field.get("parse_status"),
            state.t("connected.documents.confidence"): field.get("confidence"),
            state.t("common.source"): field.get("provenance_kind"),
        }
        for field in fields
    ]
    simple = [{state.t("connected.documents.field"): row[state.t("connected.documents.field")], state.t("connected.documents.value"): row[state.t("connected.documents.value")], T("OCR confidence (0–1)","ثقة الاستخراج (٠–١)"): row[state.t("connected.documents.confidence")]} for row in rows]
    st.dataframe(simple, hide_index=True, width="stretch")
    st.caption(T("OCR confidence describes extraction only, not clinical or model reliability.","ثقة الاستخراج تخص قراءة التقرير فقط، وليست ثقة طبية أو ثقة النموذج."))
    with st.expander(T("Extraction details","تفاصيل الاستخراج")):
        st.dataframe(rows, hide_index=True, width="stretch")
    st.caption(state.t("connected.documents.not_clinician_verified"))

    # The served extraction is a draft: ``confirmed_value_json`` is null for every
    # field until the patient confirms it. The dashboard therefore asks for the
    # five values (pre-filled from the draft's typed value) and a missing reason
    # for anything left empty. It never confirms a value the patient did not see.
    draft = {str(row.get("field_name")): row for row in fields if str(row.get("field_name")) in PANEL_ORDER}
    if extraction_payload.get("is_confirmed"):
        st.success(T("Extracted values confirmed.","تم تأكيد القيم المستخرجة."))
        _ocr_confirmed_panel(document_id, extraction_payload)
        return
    with st.form("extraction_confirm_form_"+str(extraction_payload.get("extraction_id")), clear_on_submit=False):
        st.markdown(f"#### {state.t('connected.documents.confirm')}")
        st.caption(state.t("connected.documents.confirm_lead"))
        editor_values: dict[str, int | None] = {}
        editor_reasons: dict[str, str] = {}
        for name in PANEL_ORDER:
            row = draft.get(name) or {}
            typed = row.get("typed_value_json")
            try:
                typed_int = int(typed) if typed is not None else None
            except (TypeError, ValueError):
                typed_int = None
            left, right = st.columns(2)
            with left:
                if name in ef.CATEGORIES:
                    codes=list(ef.CATEGORIES[name]); selected=st.selectbox(FL(name),codes,index=codes.index(typed_int) if typed_int in codes else None,format_func=lambda v,n=name:CAT(n,v),key=f"confirm_value_{extraction_payload.get('extraction_id')}_{name}",help=str(row.get("raw_text") or ""))
                    raw="" if selected is None else str(selected)
                else:
                    raw=st.text_input(FL(name),value="" if typed_int is None else str(typed_int),key=f"confirm_value_{extraction_payload.get('extraction_id')}_{name}",help=str(row.get("raw_text") or ""))
            with right:
                editor_reasons[name] = st.selectbox(
                    FL(name)+" · "+state.t("patient.panel.missing_reason"),
                    options=list(MISSING_REASONS),
                    index=list(MISSING_REASONS).index("not_provided"),format_func=ef.reason_label(state.language()),
                    key=f"confirm_reason_{extraction_payload.get('extraction_id')}_{name}",
                    help=state.t("connected.documents.confirm_hint"),
                )
            stripped = raw.strip()
            if not stripped:
                editor_values[name] = None
            elif re.fullmatch(r"-?\d{1,4}", stripped):
                editor_values[name] = int(stripped)
            else:
                editor_values[name] = None
                editor_reasons[name] = "__invalid__"

        confirmed_clicked = st.form_submit_button(
            state.t("connected.documents.confirm"), type="primary",
            disabled=bool(extraction_payload.get("is_confirmed")),
        )

    if confirmed_clicked:
        confirmed: dict[str, Any] = {k: v for k, v in editor_values.items() if v is not None}
        reasons: dict[str, Any] = {k: v for k, v in editor_reasons.items() if k not in confirmed}
        units: dict[str, Any] = {k: ("years" if k == "age" else "mmHg")
                                 for k in ("age", "trestbps") if k in confirmed}
        if any(reason == "__invalid__" for reason in reasons.values()):
            st.error(state.t("patient.panel.validation_error_numeric"))
        elif any(field in MANDATORY and field not in confirmed for field in MANDATORY):
            st.error(state.t("patient.panel.validation_error_required"))
        elif any(reason not in MISSING_REASONS for reason in reasons.values()):
            st.error(state.t("patient.panel.missing_reason_required"))
        else:
            payload = guarded(lambda: client.confirm_document(
                document_id,
                extraction_id=str(extraction_payload["extraction_id"]),
                extraction_version=int(extraction_payload["extraction_version"]),
                inputs=confirmed, units=units, missing_reasons=reasons,
            ))
            if payload is not None:
                st.success(state.t("connected.documents.confirmed"))
                st.caption(f"confirmed_values_sha256 = {payload.get('confirmed_values_sha256')}")
                st.rerun()

    # The confirmed extraction is the only way OCR values may reach inference,
    # and it is submitted as *identities*, never as caller-supplied values.
    if extraction_payload.get("is_confirmed"):
        _ocr_confirmed_panel(document_id, extraction_payload)


# --------------------------------------------------- messages / notifications
def messages_screen() -> None:
    st.subheader(state.t("connected.messages.title"))
    st.write(T("Follow-up notes sent to your account by your doctor.","ملاحظات المتابعة المرسلة إلى حسابك من الطبيب."))
    data = guarded(client.messages)
    if data is None:
        return
    items = data.get("items") or []
    if not items:
        ui.banner(state.t("connected.messages.none"), tone="info", glyph="ⓘ")
        return
    for item in items:
        ui.card(
            DL(item.get("created_at")),
            ui.quoted_markup(str(item.get("body") or "")),
            eyebrow=state.t("patient.messages.from_doctor"),
        )
        prescription = item.get("prescription_json")
        if prescription:
            st.markdown("**"+T("Educational follow-up items","عناصر المتابعة التعليمية")+"**")
            for entry in prescription.get("items") or []:
                st.markdown(f"- {entry}")
        st.caption(
            SL(item.get("delivery_state"))
        )


def notifications_screen() -> None:
    st.subheader(state.t("connected.notifications.title"))
    st.write(T("Updates and messages delivered inside your account.","التحديثات والرسائل المستلمة داخل حسابك."))
    data = guarded(client.notifications)
    if data is None:
        return
    items = data.get("items") or []
    if not items:
        ui.banner(state.t("connected.notifications.none"), tone="info", glyph="ⓘ")
        return
    rows = [
        {
            T("Notification","الإشعار"): {"system_review_recorded":T("Doctor review recorded","تم تسجيل مراجعة الطبيب"),"FOLLOW_UP_AVAILABLE":T("New follow-up message","رسالة متابعة جديدة")}.get(item.get("type"),item.get("type")),
            state.t("common.status"): SL(item.get("delivery_state")),
            state.t("common.date"): DL(item.get("created_at")),
            state.t("connected.notifications.read_at"): DL(item.get("read_at")),
            T("Read status","حالة القراءة"): T("Read","تمت القراءة") if item.get("read_at") or item.get("delivery_state")=="READ" else T("Not read","غير مقروء"),
        }
        for item in items
    ]
    st.dataframe(rows, hide_index=True, width="stretch")
    labels = [f"{rows[n][T('Notification','الإشعار')]} · {DL(item.get('created_at'))} · {str(item.get('notification_id'))[:8]}" for n,item in enumerate(items)]
    choice = st.selectbox(state.t("connected.notifications.title"), options=labels, key="notification_pick")
    item = items[labels.index(choice)]
    already_read = bool(item.get("read_at")) or item.get("delivery_state")=="READ"
    if already_read:
        st.caption(state.t("connected.notifications.marked"))
    if st.button(state.t("connected.notifications.mark_read"), key="mark_read", type="primary", disabled=already_read):
        payload = guarded(lambda: client.mark_notification_read(
            str(item["notification_id"]), int(item.get("version") or 0)
        ))
        if payload is not None:
            client.invalidate("notifications", "history")
            st.rerun()


def history_screen() -> None:
    st.subheader(state.t("connected.history.title"))
    st.write(T("Your recorded assessment and follow-up activity.","سجل التقييمات والمتابعات المحفوظة."))
    if client.role() == "doctor":
        patients = guarded(client.assigned_patients)
        if not patients:
            return
        items = patients.get("items") or []
        if not items:
            ui.banner(state.t("connected.doctor.no_patients"), tone="info", glyph="ⓘ")
            return
        labels = [f"{item.get('patient_label')} · {str(item.get('assignment_id'))[:8]}" for item in items]
        choice = st.selectbox(state.t("connected.doctor.patients"), options=labels, key="history_assignment")
        data = guarded(lambda: client.doctor_history(str(items[labels.index(choice)]["assignment_id"])))
    else:
        data = guarded(client.history)
    if data is None:
        return
    items = data.get("items") or []
    if not items:
        ui.banner(state.t("connected.history.none"), tone="info", glyph="ⓘ")
        return
    for row in items:
        kind=row.get("kind")
        title={"ASSESSMENT":T("Assessment created","تم إنشاء تقييم"),"REVIEW":T("Doctor review","مراجعة الطبيب"),"MESSAGE":T("Follow-up message","رسالة متابعة"),"NOTIFICATION":T("Notification","إشعار")}.get(kind,str(kind or "—"))
        ui.render('<div class="cai-history-event"><strong>'+ui.esc(title)+'</strong><span>'+ui.esc(DL(row.get("recorded_at") or row.get("created_at")))+'</span><span>'+ui.esc(SL(row.get("decision") or row.get("delivery_state") or row.get("status")))+'</span></div>')
    with st.expander(T("Technical history","السجل التقني")):
        st.dataframe(items,hide_index=True,width="stretch")


def account_screen() -> None:
    st.subheader(state.t("connected.account.title"))
    st.write(state.t("connected.account.lead"))
    payload = guarded(client.me)
    conn = client.connection()
    if payload is None: return
    label={"doctor":T("Doctor","طبيب"),"patient":T("Patient","مريض"),"admin":T("Administrator","مسؤول النظام")}.get(conn.role,"—")
    ui.card(conn.display_name or label,ui.kv([(T("Role","الدور"),label),(T("Account status","حالة الحساب"),SL(payload.get("status"))),(T("Session expires","انتهاء الجلسة"),DL(conn.signed_in_at))]))
    with st.expander(T("Account reference","مرجع الحساب")):
        st.write(conn.user_id or "—")
        if payload.get("email"): st.write(payload["email"])
    if conn.password_change_required:
        ui.banner(state.t("connected.password_change_required"), tone="warn", glyph="!")
    sign_out_button("account_signout")


# ----------------------------------------------------------------- doctor views
def _doctor_patient_label(item: dict[str, Any]) -> str:
    # The served label is authoritative; never manufacture a person's name.
    return str(item.get("patient_label") or T("Assigned participant", "المشارك المرتبط"))


def _open_doctor_patient(assignment_id: str, screen: str) -> None:
    st.session_state["connected_doctor_assignment_id"] = assignment_id
    st.session_state.pop("connected_assessment_id", None)
    st.session_state.pop("assignment_pick", None)
    st.session_state.pop("queue_pick", None)
    st.session_state.pop("scientific_pick_" + assignment_id, None)
    navigate_to(screen)


def patients_screen() -> None:
    st.subheader(state.t("connected.doctor.patients"), anchor=False)
    st.write(T("Choose an assigned patient to review assessments or open stored research results.",
               "اختار المريض المرتبط بيك علشان تراجع التقييمات أو تفتح النتائج البحثية المحفوظة."))
    data = guarded(client.assigned_patients)
    if data is None:
        return
    items = data.get("items") or []
    if not items:
        ui.banner(state.t("connected.doctor.no_patients"), tone="info", glyph="ⓘ")
        return
    active = sum(item.get("active") is True for item in items)
    with st.container(key="doctor_patient_summary"):
        st.metric(T("Assigned patients", "المرضى المرتبطون"), len(items),
                  help=T("Patients returned by the current authorized directory.",
                         "المرضى اللي رجعهم دليل المرضى المصرح به حاليًا."))
    st.markdown("#### " + T("Patient directory", "دليل المرضى"))
    with st.container(key="doctor_patient_directory"):
        for item in items:
            aid = str(item.get("assignment_id") or "")
            enabled = bool(aid) and item.get("active") is True
            with st.container(border=True):
                info, review, results = st.columns([2, 1, 1], vertical_alignment="center")
                with info:
                    st.text(_doctor_patient_label(item))
                    ui.badge_row([(T("Active assignment", "ربط نشط") if enabled else T("Assignment unavailable", "الربط غير متاح"), "ok" if enabled else "neutral", "")])
                with review:
                    if st.button(T("Review queue", "المراجعات"), key="doctor_dir_queue_"+aid, disabled=not enabled, use_container_width=True):
                        _open_doctor_patient(aid, "queue")
                with results:
                    if st.button(T("Results & follow-up", "النتائج والمتابعة"), key="doctor_dir_results_"+aid, disabled=not enabled, type="primary", use_container_width=True):
                        _open_doctor_patient(aid, "scientific")
    if active != len(items):
        st.caption(T("Only active assignments have workflow actions.", "الإجراءات متاحة للارتباطات النشطة فقط."))
    with st.expander(T("Technical references", "المراجع التقنية")):
        st.dataframe(items, hide_index=True, width="stretch")


def _select_assignment() -> tuple[str, str]:
    data = guarded(client.assigned_patients)
    if data is None:
        return "", ""
    items = [item for item in data.get("items") or [] if item.get("active") is True and item.get("assignment_id")]
    if not items:
        ui.banner(state.t("connected.doctor.no_patients"), tone="info", glyph="ⓘ")
        return "", ""
    by_id = {str(item["assignment_id"]): item for item in items}
    ids = list(by_id)
    previous = st.session_state.get("connected_doctor_assignment_id")
    if st.session_state.get("assignment_pick") not in ids:
        st.session_state.pop("assignment_pick", None)
    choice = st.selectbox(state.t("connected.doctor.patients"), options=ids,
                          index=ids.index(previous) if previous in ids else 0,
                          key="assignment_pick",
                          format_func=lambda aid: _doctor_patient_label(by_id[aid]) + " · " + aid[:8])
    if choice != previous:
        st.session_state.pop("connected_assessment_id", None)
        st.session_state["connected_doctor_assignment_id"] = choice
    return choice, _doctor_patient_label(by_id[choice])

def queue_screen() -> None:
    st.subheader(state.t("connected.doctor.queue"))
    st.write(state.t("connected.doctor.queue_lead"))
    assignment_id, patient_label = _select_assignment()
    if not assignment_id:
        return
    data = guarded(lambda: client.review_queue(assignment_id))
    if data is None:
        return
    items = data.get("items") or []
    if not items:
        ui.banner(state.t("connected.doctor.queue_empty"), tone="info", glyph="ⓘ")
        if st.button(T("Open stored results", "افتح النتائج المحفوظة"), key="doctor_empty_queue_results", type="primary"):
            navigate_to("scientific")
        return
    rows = [
        {
            T("Reference","المرجع"): str(item.get("assessment_id"))[:8],
            state.t("common.status"): SL(item.get("status")),
            state.t("patient.assessment.review_state"): SL(item.get("review_state")),
            state.t("common.date"): DL(item.get("created_at")),
        }
        for item in items
    ]
    st.dataframe(rows, hide_index=True, width="stretch")
    labels = [f"{DL(item.get('created_at'))} · {SL(item.get('status'))} · {str(item.get('assessment_id'))[:8]}" for item in items]
    choice = st.selectbox(state.t("patient.assessment.assessment_id"), options=labels, key="doctor_queue_pick_"+assignment_id)
    selected = items[labels.index(choice)]
    if st.button(state.t("connected.doctor.open"), key="open_from_queue", type="primary"):
        st.session_state["connected_assessment_id"] = selected["assessment_id"]
        st.session_state.pop("scientific_pick_"+assignment_id, None)
        navigate_to("scientific")
    _review_form(str(selected["assessment_id"]), patient_label)


def _review_form(assessment_id: str, patient_label: str) -> None:
    detail = guarded(lambda: client.assessment(assessment_id))
    if detail is None:
        return
    review_state = detail.get("review_state")
    review_version = detail.get("review_version")
    if detail.get("status") != "PENDING_REVIEW" or review_state != "NOT_REVIEWED" or review_version != 0:
        st.info(T("This assessment is not awaiting a first review. See its recorded status and results.",
                  "التقييم ده مش منتظر أول مراجعة. راجع الحالة والنتائج المسجلة."))
        return

    st.markdown(f"#### {state.t('connected.doctor.review_title')}")
    st.write(state.t("connected.doctor.review_lead"))
    st.caption(T("Current review: ","المراجعة الحالية: ")+SL(review_state))

    decision_label = st.radio(
        state.t("connected.doctor.decision"),
        options=[state.t("doctor.review.accepted"), state.t("doctor.review.rejected"), state.t("doctor.review.reassess")],
        key=f"decision_{assessment_id}",
    )
    decision = ("ACCEPTED", "REJECTED", "REASSESSMENT_REQUESTED")[
        [state.t("doctor.review.accepted"), state.t("doctor.review.rejected"),
         state.t("doctor.review.reassess")].index(decision_label)
    ]
    with st.form(f"review_form_{assessment_id}_{decision}"):
        reason = st.selectbox(state.t("connected.doctor.reason"),
                              options=list(DECISION_REASONS[decision]), key=f"reason_{assessment_id}_{decision}", format_func=ef.reason_label(state.language()))
        rationale = st.text_area(state.t("connected.doctor.rationale"), key=f"rationale_{assessment_id}",
                                 max_chars=c.RATIONALE_MAX)
        submitted = st.form_submit_button(state.t("connected.doctor.submit_review"), type="primary")
    if submitted:
        if not rationale.strip():
            st.error(state.t("connected.doctor.rationale"))
            return
        payload = guarded(lambda: client.record_review(
            assessment_id=assessment_id, decision=decision, reason_code=reason, rationale=rationale,
            expected_review_state=review_state, expected_review_version=review_version,
        ))
        if payload is not None:
            st.success(state.t("connected.doctor.review_recorded"))
            st.session_state["connected_doctor_notice"] = T("Review recorded successfully.", "تم تسجيل المراجعة بنجاح.")
            st.session_state["connected_review_id"] = payload.get("review_id")
            st.rerun()

    # Follow-up is available from the authorized scientific record and durable review history.


def _follow_up_form(assessment_id: str, review_id: str) -> None:
    st.markdown(f"#### {state.t('connected.doctor.follow_up_title')}")
    st.write(T("Send a note and educational follow-up items from the supported list. No treatment is prescribed.","ابعت ملاحظة وعناصر متابعة تعليمية من القائمة المدعومة. مفيش وصف علاج."))
    if not review_id:
        ui.banner(state.t("connected.doctor.needs_review_first"), tone="info", glyph="ⓘ")
        return
    with st.form(f"followup_form_{assessment_id}"):
        note = st.text_area(state.t("connected.doctor.note"), key=f"note_{assessment_id}",
                            max_chars=c.NOTE_MAX)
        items = st.multiselect(state.t("connected.doctor.prescription"),
                               options=list(c.EDUCATIONAL_DEMO_ITEMS), key=f"rx_{assessment_id}")
        submitted = st.form_submit_button(state.t("connected.doctor.send_follow_up"), type="primary")
    if submitted:
        if not note.strip():
            st.error(state.t("connected.doctor.note"))
            return
        payload = guarded(lambda: client.create_follow_up(
            assessment_id=assessment_id, review_id=review_id, note=note, prescription_items=items,
        ))
        if payload is not None:
            st.success(state.t("connected.doctor.follow_up_sent"))
            st.session_state["connected_doctor_notice"] = T("Follow-up saved.", "تم حفظ المتابعة.")
            st.rerun()


def scientific_screen() -> None:
    st.subheader(state.t("connected.scientific.title"))
    st.write(T("Open research results for your assigned patients, including completed reviews.","افتح نتائج الأبحاث للمرضى المسندين إليك، بما فيها المراجعات المكتملة."))

    assignment_id, patient_label = _select_assignment()
    if not assignment_id:
        return
    queue = guarded(lambda: client.review_queue(assignment_id))
    if queue is None:
        return
    items = queue.get("items") or []
    history=guarded(lambda:client.doctor_history(assignment_id))
    if history is None: return
    records=history.get("items") or []
    ids=ef.history_assessment_ids(items,records)
    if not ids:
        st.info(T("No assessment records found.","لا توجد تقييمات.")); return
    known = st.session_state.get("connected_assessment_id")
    dates = {}
    for row in [*items, *records]:
        if row.get("assessment_id") and (row in items or row.get("kind") == "ASSESSMENT"):
            date = row.get("created_at") or row.get("recorded_at")
            if date:
                dates.setdefault(str(row["assessment_id"]), DL(date))
    pick_key = "scientific_pick_" + assignment_id
    if st.session_state.get(pick_key) not in ids:
        st.session_state.pop(pick_key, None)
    choice = st.selectbox(T("Choose an assessment", "اختار التقييم"), ids,
                          index=ids.index(known) if known in ids else 0, key=pick_key,
                          format_func=lambda v: (dates[v] + " · " if v in dates else "") + v[:8])
    assessment_id=str(choice)
    st.session_state["connected_assessment_id"]=assessment_id

    envelope = guarded(lambda: client.scientific_read(assessment_id))
    if envelope is None:
        return

    classification = str(envelope.get("presentation_evidence_class") or "")
    fabricated = envelope.get("values_are_fabricated")
    presentation = str(envelope.get("scientific_presentation") or "")
    research = envelope.get("research_output")

    lifecycle = envelope.get("status")
    review_state = envelope.get("review_state")
    ui.card(T("Assessment status", "حالة التقييم"), ui.kv([
        (T("Assessment workflow", "مسار التقييم"), ST(envelope)),
        (T("Recorded review", "المراجعة المسجلة"), SL(review_state)),
    ]))
    if lifecycle == "PENDING_REVIEW" and review_state in ("ACCEPTED", "REJECTED", "REASSESSMENT_REQUESTED"):
        st.caption(T("The assessment workflow and recorded review are separate server fields.",
                     "حالة التقييم وقرار المراجعة قيمتين منفصلتين من النظام."))
    with st.expander(T("Research evidence details","تفاصيل الدليل البحثي")):
        ui.card(
            state.t("doctor.scientific.evidence_class"),
            ui.kv(
                [
                    (state.t("doctor.scientific.evidence_class"), classification or "—"),
                    (state.t("evidence.trusted_upstream"),
                     str(envelope.get("evidence_is_trusted_upstream")).lower()),
                    (state.t("evidence.basis"), str(envelope.get("evidence_basis") or "—")),
                    ("values_are_fabricated", "null (unknown)" if fabricated is None else str(fabricated).lower()),
                    ("scientific_presentation", presentation or "—"),
                    (state.t("common.status"), SL(envelope.get("status"))),
                    (state.t("patient.assessment.review_state"), SL(envelope.get("review_state"))),
                    (state.t("patient.assessment.review_version"),
                     "—" if envelope.get("review_version") is None else str(envelope.get("review_version"))),
                ]
            ),
            eyebrow=str(envelope.get("assessment_id") or ""),
        )

    if fabricated is None:
        st.caption(state.t("connected.scientific.unknown_provenance"))

    if research is None or presentation in ("WITHHELD_NO_RESULT", "WITHHELD_UNVERIFIED"):
        basis = str(envelope.get("evidence_basis") or "")
        # Two different truths, two different sentences: a withheld presentation
        # over a served result is not the same as no payload at all.
        if research is None and basis == "no_scientific_payload":
            ui.banner(state.t("connected.scientific.withheld_no_payload"), tone="warn", glyph="⊘")
        else:
            ui.banner(state.t("connected.scientific.withheld"), tone="warn", glyph="⊘")
            if presentation == "WITHHELD_UNVERIFIED" or research is not None:
                st.caption(state.t("connected.scientific.withheld_unverified"))
        return

    if fabricated is True:
        ui.banner(state.t("connected.scientific.fabricated_warning"), tone="violet", glyph="◇")
    elif fabricated is False:
        ui.banner(state.t("connected.scientific.genuine"), tone="ok", glyph="✓")

    # The presentation itself: whichever language envelope arrives is rendered
    # verbatim; the UI language only selects among the returned renderings.
    language = state.language()
    explanations = envelope.get("explanations") or {}
    presentation_payload = (
        explanations.get(language)
        or (envelope.get("presentation") if (envelope.get("presentation") or {}).get("language")==language else None)
        or {}
    )
    if not presentation_payload:
        ui.banner(state.t("connected.scientific.withheld"), tone="warn", glyph="⊘")
        return
    # The server supplied the presentation in the chosen language.
    rendered = _render_presentation(presentation_payload)
    if not rendered: return
    if envelope.get("review_state")=="NOT_REVIEWED" and envelope.get("status")=="PENDING_REVIEW":
        _review_form(assessment_id,patient_label)
    if envelope.get("review_state") in ("ACCEPTED","REASSESSMENT_REQUESTED"):
        rid=ef.current_review_id(records,assessment_id,envelope.get("review_state"))
        if rid and not any(r.get("kind")=="MESSAGE" and r.get("review_id")==rid for r in records):
            _follow_up_form(assessment_id, rid)
        elif rid:
            st.info(T("Follow-up already recorded.","تم تسجيل المتابعة بالفعل."))
        else:
            st.info(T("Current review reference not available in this history page.","مرجع المراجعة الحالية غير متاح في صفحة السجل."))


def _render_ibee_presentation(payload: dict[str, Any]) -> bool:
    """Render the live nested IBEE projection, never load a demo fixture."""
    from math import isfinite
    from ..ibee import contract

    try:
        if payload.get("role") != "doctor" or client.role() != "doctor" or payload.get("language") != state.language():
            raise ValueError("wrong role")
        if contract.scientific_invariants(payload):
            raise ValueError("scientific shape")
        scientific = payload["scientific"]
        score = scientific["research_score"]
        if not all(isfinite(float(x["value"])) for x in scientific["shap"]["attributions"]):
            raise ValueError("nonfinite SHAP")
        if not contract.magnitude_check(payload) or not contract.additivity_check(payload):
            raise ValueError("SHAP consistency")
        lime = scientific.get("lime")
        if lime and lime.get("availability") == "CERTIFIED" and not all(
            isfinite(float(x["weight"])) for x in lime["weights"]
        ):
            raise ValueError("nonfinite LIME")
        from ..ui import research_summary
        if not isfinite(float(score["value"])) or not 0<=float(score["value"])<=1:
            raise ValueError("invalid research score")
        st.markdown("### "+T("Assessment in plain language","ملخص التقييم"))
        ui.card(T("Research result available","النتيجة البحثية متاحة"),ui.kv([(T("Research score (0–1)","القيمة البحثية (٠–١)"),format(float(score["value"]),".3f"))])+ui.paragraph(T("This describes the research model output, not an individual probability or diagnosis.","دي قيمة مخرج النموذج البحثي، مش احتمال إصابة شخصي أو تشخيص.")),tight=True)
        research_summary.render(payload["feature_explanations"],state.language(),"doctor")
        ui.banner(T("Educational research only. Not for diagnosis, triage or treatment.","للأبحاث التعليمية فقط، وليس للتشخيص أو الفرز الطبي أو العلاج."),tone="warn")
        with st.expander(T("Scientific limitations and references","القيود والمراجع العلمية")):
            for limit in scientific.get("limitations") or []: st.write(str(limit))
            st.write(str(payload.get("content_review_notice") or ""))
            for notice in payload.get("notices") or []: st.caption(str(notice))
        if st.checkbox(T("Show advanced model details (SHAP, LIME and calibration)","عرض تفاصيل النموذج المتقدمة (SHAP وLIME والمعايرة)"),key="connected_doctor_advanced_"+str((payload.get("assessment") or {}).get("assessment_id") or "current")):
            doctor._overall_block(payload)
            doctor._score_block(payload)
            st.caption("calibrated_research_score = " + str(score["value"]))
            doctor._model_block(payload)
            binding = payload.get("result_binding") or {}
            st.caption("result_sha256 = " + str(binding.get("result_sha256", "—")))
            doctor._shap_block(payload)
            doctor._features_block(payload)
            doctor._lime_block(payload)
            doctor._calibration_block(payload)
            doctor._limitations_block(payload)
        return True
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        st.error("Scientific presentation refused: incompatible or incomplete IBEE payload. No replacement values used."
                 if state.language() == "en" else
                 "تعذر عرض التفسير العلمي: صيغة البيانات غير متوافقة أو ناقصة. لم تُستخدم قيم بديلة.")
        return False


def _render_presentation(payload: dict[str, Any]) -> bool:
    """Draw one IBEE presentation. Every value is printed; none is recomputed.

    The IBEE presentation carries ``scientific`` as the flat
    ``actual_integration.result_view`` mapping: ``calibrated_research_score``,
    ``raw_model_log_odds``, ``calibrated_log_odds``, ``model_id``,
    ``model_version``, ``protocol_id``, ``execution_profile``, ``result_sha256``
    and ``shap`` (``method``/``scale``/``base_value``/``attributions``/...).
    Nothing here divides, sums or rounds a served number.
    """

    scientific = payload.get("scientific") or {}
    if isinstance(scientific, dict) and "research_score" in scientific:
        return _render_ibee_presentation(payload)

    st.warning(T("This result format is not supported by the research presentation. No replacement result is shown.","صيغة النتيجة دي غير مدعومة في العرض البحثي. لن يتم عرض نتيجة بديلة."))
    return False

def enrolment_screen() -> None:
    st.subheader(state.t("connected.enrolment.title"))
    st.write(state.t("connected.enrolment.lead"))

    with st.form("visit_form"):
        visit_ref = st.text_input(state.t("connected.enrolment.visit_ref"), key="visit_ref")
        identifier = st.text_input(state.t("connected.enrolment.identifier"), value="",
                                    key="visit_identifier", help=state.t("connected.enrolment.identifier_help"))
        when = st.text_input(state.t("connected.enrolment.visit_at"),
                             value=_dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                             key="visit_at")
        attestation = st.selectbox(state.t("connected.enrolment.attestation"), options=list(ATTESTATIONS),
                                   format_func=lambda value: {"PRIOR_IN_PERSON_VISIT_DEMO":T("Previous in-person demo visit","زيارة تجريبية حضورية سابقة"),"PRIOR_TELEHEALTH_VISIT_DEMO":T("Previous remote demo visit","زيارة تجريبية عن بعد سابقة")}.get(value,value),
                                   key="visit_attestation")
        submitted = st.form_submit_button(state.t("connected.enrolment.create_visit"), type="primary")
    if submitted:
        payload = guarded(lambda: client.create_visit(
            visit_ref=visit_ref, subject_identifier=identifier, asserted_visit_at=when,
            attestation_code=attestation,
        ))
        if payload is not None:
            st.success(state.t("connected.enrolment.visit_created"))
            st.caption(f"visit_id = {payload.get('visit_id')} · subject_label = {payload.get('subject_label')}")

    visit = st.session_state.get("connected_visit") or {}
    if visit.get("visit_id"):
        st.markdown(f"#### {state.t('connected.enrolment.create_invitation')}")
        st.caption(f"visit_id = {visit['visit_id']} · visit_ref = {visit.get('visit_ref')}")
        if st.button(state.t("connected.enrolment.create_invitation"), key="create_invitation", type="primary"):
            payload = guarded(lambda: client.create_invitation(str(visit["visit_id"])))
            if payload is not None:
                st.session_state["connected_invitation"] = payload

    invitation = st.session_state.get("connected_invitation") or {}
    if invitation.get("access_code"):
        ui.card(
            state.t("connected.enrolment.access_code"),
            ui.kv([
                ("access_code", str(invitation["access_code"])),
                ("invitation_id", str(invitation.get("invitation_id"))),
                ("expires_at", str(invitation.get("expires_at"))),
                ("max_attempts", str(invitation.get("max_attempts"))),
            ]),
            eyebrow=state.t("app.synthetic_tag"),
        )
        ui.banner(state.t("connected.enrolment.code_warning"), tone="warn", glyph="!")

    ui.banner(T("Share the invitation securely with the intended synthetic participant. They create their account from the Patient portal.","شارك الدعوة بشكل آمن مع المشارك الاصطناعي المقصود، وهو ينشئ حسابه من بوابة المريض."),tone="info",glyph="ⓘ")
    with st.expander(T("Link an existing patient","ربط مريض مسجل")):
        with st.form("link_form",clear_on_submit=True):
            link_code=st.text_input(T("Invitation access code","رمز الدعوة"),key="link_code")
            link_identifier=st.text_input(T("Synthetic subject identifier","معرف المشارك الاصطناعي"),key="link_identifier")
            submitted=st.form_submit_button(T("Link patient","ربط المريض"),type="primary")
        if submitted:
            payload=guarded(lambda:client.link_patient(link_code,link_identifier))
            if payload is not None:
                client.invalidate("assigned_patients","assignments")
                st.success(state.t("connected.enrolment.linked"))


# ----------------------------------------------------------------------- admin
def admin_screen() -> None:
    st.subheader(state.t("connected.admin.title"))
    st.write(T("Create an authorized doctor account.","إنشاء حساب طبيب مصرح به."))
    st.caption(T("Use the permitted synthetic email domain: cardioassist.local.","استخدم نطاق البريد الاصطناعي المسموح: cardioassist.local."))
    st.caption(state.t("connected.temp_password_note"))
    form_col, _ = st.columns([3, 1])
    with form_col:
        with st.form("provision_form"):
            email = st.text_input(state.t("connected.email"), key="doctor_email", max_chars=254)
            name = st.text_input(state.t("connected.admin.display_name"), key="doctor_name", max_chars=128)
            submitted = st.form_submit_button(state.t("connected.admin.create"), type="primary")
    if submitted:
        email = email.strip()
        name = name.strip()
        if not re.fullmatch(r"[^@\s]+@cardioassist\.local", email, re.IGNORECASE) or not name:
            st.error(T("Enter a valid synthetic email and a display name.","ادخل بريد اصطناعي صحيح واسم عرض."))
            return
        payload = guarded(lambda: client.provision_doctor(email, name))
        if payload is not None:
            st.success(state.t("connected.admin.created"))
            with st.expander(T("Account references","مراجع الحساب")):
                st.caption(f"doctor_id = {payload.get('doctor_id')} · user_id = {payload.get('user_id')}")
            # The temp secret is shown once, in this run only, and is never put in
            # a widget key, a caption that survives a rerun, or session state.
            ui.banner(state.t("connected.temp_secret_warning"), tone="danger", glyph="!")
            st.code(str(payload.get("temp_secret") or ""), language=None)


# ------------------------------------------------------------------- capability
def capability_screen() -> None:
    st.subheader(state.t("connected.capability.title"))
    st.write(state.t("connected.capability.lead"))
    rows = client.capability_rows()
    st.dataframe(
        [
            {
                state.t("transport.capability"): row["capability"],
                "method": row["method"],
                "path": row["path"],
                state.t("connected.capability.state"): row["state"],
                state.t("connected.capability.reason"): row["reason"],
            }
            for row in rows
        ],
        hide_index=True,
        width="stretch",
    )
    st.markdown(f"#### {state.t('connected.pending.title')}")
    st.write(state.t("connected.pending.lead"))
    st.dataframe(
        [{"dependency": key, "why": why} for key, why in D5C_DEPENDENCIES],
        hide_index=True,
        width="stretch",
    )


SCREENS: Final[dict[str, Callable[[], None]]] = {
    "overview": overview_screen,
    "profile": profile_screen,
    "assessment": assessment_screen,
    "assessments": assessments_screen,
    "patient_science": patient_science_screen,
    "documents": documents_screen,
    "messages": messages_screen,
    "notifications": notifications_screen,
    "history": history_screen,
    "account": account_screen,
    "patients": patients_screen,
    "queue": queue_screen,
    "scientific": scientific_screen,
    "enrolment": enrolment_screen,
    "admin": admin_screen,
}


def sidebar_identity_and_nav() -> None:
    """The sidebar in connected mode: identity, role-scoped nav, sign out.

    There is deliberately no role selector here. The role is whatever the
    backend's session says it is, and the navigation is derived from it.
    """

    identity_card()
    # One note, printed once, next to the identity card that explains itself.
    # The session still exclusively owns role selection.
    if client.connection().password_change_required:
        st.caption(state.t("connected.password_change_required"))
        sign_out_button("sidebar_signout")
        return
    sidebar(client.role())
    st.divider()
    sign_out_button("sidebar_signout")


def render_connected() -> None:
    """One connected script run, after the mode gate has chosen connected mode."""

    if not client.signed_in():
        signin_screen()
        return
    capability_screen_choice = False
    if client.connection().password_change_required:
        password_gate()
        return
    if capability_screen_choice:
        capability_screen()
        return
    key = current_screen()
    if client.role() == "doctor":
        notice = st.session_state.pop("connected_doctor_notice", None)
        if notice:
            st.success(notice)
    screen = SCREENS.get(key)
    if screen is None:
        st.error(f"unknown connected screen: {key}")
        return
    screen()


__all__ = [
    "ADMIN_SCREENS",
    "DECISION_REASONS",
    "DEMO_TEMPLATES",
    "DOCTOR_SCREENS",
    "PATIENT_SCREENS",
    "SCREENS",
    "capability_screen",
    "current_screen",
    "mode_gate",
    "render_connected",
    "sidebar_identity_and_nav",
    "screens_for",
    "set_screen",
    "signin_screen",
]
