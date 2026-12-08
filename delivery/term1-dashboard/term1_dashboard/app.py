"""Streamlit application shell.

Run with::

    streamlit run delivery/term1-dashboard/app.py

The shell owns four things and nothing else: the mode (demonstration or
connected), the language chrome, the navigation, and the banners. Screen bodies
live in ``views/``.

Two modes, chosen explicitly and never switched by a fallback:

* **A — standalone fabricated demonstration.** The pinned IBEE fixtures, the
  visual design, the design study and the reviewer evidence. The sidebar can
  preview a role because nothing is authenticated; every write is refused.
* **B — connected educational application.** The served D5-C application. The
  session issued by the backend owns the role, so the sidebar has no role
  selector at all -- only the screens that role may open. A failed request is
  rendered as a failure and never answered from a fixture.

Role isolation still holds in both modes. In the demonstration, the sidebar builds
its screen list from :func:`term1_dashboard.state.nav_options`, which returns
patient screens for ``role == "patient"`` and doctor screens for
``role == "doctor"``, so a patient-role session has no route to the design study
or to any scientific screen. In connected mode the role comes from the backend and
:data:`term1_dashboard.views.connected.screens_for` filters the same way.
"""
from __future__ import annotations

import streamlit as st

from term1_dashboard import client, state
from term1_dashboard.i18n import catalog
from term1_dashboard.ibee import fixtures
from term1_dashboard.ui import components as ui
from term1_dashboard.ui import theme
from term1_dashboard.views import connected, doctor, evidence, patient, patient_b_study


def _language_control() -> str:
    """The language radio, identical in both modes.

    Changing the language re-renders the payload already in hand. It issues no
    request in connected mode (the scientific read is fetched once for both
    languages) and cannot execute inference in either mode.
    """

    language = state.language()
    st.caption(state.t("app.sidebar_language"))
    language_labels = [catalog.LANGUAGE_LABELS[code] for code in catalog.LANGUAGES]
    choice = st.radio(
        state.t("app.language_label"),
        options=language_labels,
        index=language_labels.index(catalog.LANGUAGE_LABELS[language]),
        label_visibility="collapsed",
        key=f"language_radio_{language}_{client.mode()}",
    )
    chosen = catalog.LANGUAGES[language_labels.index(choice)]
    if chosen != language:
        state.set_language(chosen)
        st.query_params["lang"] = chosen
        st.rerun()
    # Language changes presentation only.
    return chosen


def _mode_switch() -> None:
    """The mode control. Visible, explicit, and never automatic."""

    st.caption(state.t("connected.mode_label"))
    current = client.mode()
    options = (client.MODE_DEMO, client.MODE_CONNECTED)
    labels = (state.t("connected.mode_demo"), state.t("connected.mode_connected"))
    choice = st.radio(
        state.t("connected.mode_label"),
        options=labels,
        index=options.index(current),
        label_visibility="collapsed",
        key=f"mode_switch_{current}",
    )
    chosen = options[labels.index(choice)]
    if chosen != current:
        client._drop_transport()
        conn = client.connection()
        conn.mode = chosen
        conn.role = ""
        conn.user_id = ""
        st.session_state.pop("connected_screen", None)
        st.rerun()
    st.caption(state.t("connected.mode_demo_note") if current == client.MODE_DEMO
               else state.t("connected.mode_connected_note"))


def _demo_sidebar(language: str) -> None:
    ROLE_LABEL_KEYS = {
        "patient": "app.role_patient",
        "doctor": "app.role_doctor",
        "design": "app.role_design",
        "evidence": "app.role_evidence",
    }

    st.caption(state.t("app.mode_label"))
    role_keys = list(state.ROLES)
    role_labels = [state.t(ROLE_LABEL_KEYS[key]) for key in role_keys]
    role_choice = st.radio(
        state.t("app.mode_label"),
        options=role_labels,
        index=role_keys.index(state.role()),
        label_visibility="collapsed",
        key=f"role_radio_{state.role()}",
    )
    role_choice = role_keys[role_labels.index(role_choice)]
    if role_choice != state.role():
        state.set_role(role_choice)
        st.rerun()

    st.divider()
    options = state.nav_options()
    if options:
        st.caption(state.t("app.sidebar_nav"))
        nav_labels = list(state.nav_labels())
        current = state.screen_key()
        index = options.index(current) if current in options else 0
        chosen_label = st.radio(
            state.t("app.sidebar_nav"),
            options=nav_labels,
            index=index,
            label_visibility="collapsed",
            key=f"nav_{state.role()}_{current}",
        )
        chosen = options[nav_labels.index(chosen_label)]
        if chosen != current:
            state.set_screen(chosen)
            st.rerun()
    else:
        st.caption(state.t("app.read_only_tag"))
        st.caption(state.t("app.sidebar_nav"))
        st.markdown(
            f"• {state.t('patient_b.gate_title') if state.role() == 'design' else state.t('evidence.title')}"
        )

    st.divider()
    ui.language_indicator(language)


def _demo_body(language: str) -> None:
    ROLE_LABEL_KEYS = {
        "patient": "app.role_patient",
        "doctor": "app.role_doctor",
        "design": "app.role_design",
        "evidence": "app.role_evidence",
    }
    role_label = state.t(ROLE_LABEL_KEYS[state.role()])
    ui.masthead(
        state.t("app.title"),
        state.t("app.tagline"),
        [
            ("◆", state.t("app.synthetic_tag")),
            ("▤", f"IBEE {fixtures.IBEE_REVISION[:8]}"),
            ("⌘", f"{role_label}"),
            ("⇄", catalog.LANGUAGE_LABELS[language]),
        ],
    )
    ui.banner(state.t("app.demo_banner"), tone="warn", glyph="!")

    if state.role() == "patient":
        patient.render()
    elif state.role() == "doctor":
        doctor.render()
    elif state.role() == "design":
        patient_b_study.render()
    else:
        evidence.render()


def _connected_body(language: str) -> None:
    conn = client.connection()
    role_label = conn.role or state.t("common.not_available")
    ui.masthead(
        state.t("app.title"),
        state.t("connected.mode_connected"),
        [
            ("⇄", role_label),
            ("▤", conn.base_url or "—"),
            ("⇢", "D5-C"),
            ("⇄", catalog.LANGUAGE_LABELS[language]),
        ],
    )
    if client.signed_in():
        ui.banner(state.t("connected.mode_connected_note"), tone="info", glyph="ⓘ")
        if conn.password_change_required:
            ui.banner(state.t("connected.password_change_required"), tone="warn", glyph="!")
    else:
        ui.banner(state.t("connected.signin_lead"), tone="info", glyph="ⓘ")
    connected.render_connected()


def main() -> None:
    st.set_page_config(page_title="CardioAssist AI",page_icon="🫀",layout="wide",initial_sidebar_state="collapsed")
    state.init()
    if not client.connected():
        client._drop_transport()
        client.connection().mode=client.MODE_CONNECTED
    language=state.language()
    if not client.signed_in():
        from term1_dashboard.views import enterprise_entry
        enterprise_entry.render()
        return
    from term1_dashboard.ui import enterprise_theme
    enterprise_theme.apply(language)
    ar=language=="ar-EG"
    roles={"doctor":("Doctor Portal","بوابة الطبيب"),"patient":("Patient Portal","بوابة المريض"),"admin":("Admin Portal","بوابة المسؤول")}
    role=client.role()
    if role not in roles:
        client.sign_out()
        st.error("Access unavailable" if not ar else "الدخول غير متاح")
        return
    label=roles[role][int(ar)]
    # Real Streamlit buttons/popovers; navigation stays inside the authenticated role.
    with st.container(key="enterprise_topbar"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center", gap="small"):
            st.markdown("""<div class="cai-nav-brand"><svg viewBox="0 0 40 40" width="38" height="38" fill="none" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#3b1b2b"/><path d="M20 31 8.8 20A7.2 7.2 0 0 1 19 9.8l1 1 1-1A7.2 7.2 0 0 1 31.2 20L20 31Z" stroke="#ff7699" stroke-width="1.8"/><path d="M7 19h8l3-5 4 10 3-5h8" stroke="#fce3eb" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg><span>CardioAssist <b>AI</b></span></div>""",unsafe_allow_html=True)
            if not client.connection().password_change_required:
                connected.top_navigation(role)
            with st.container(key="enterprise_actions", horizontal=True, vertical_alignment="center", gap="small", width="content"):
                if st.button("EN" if ar else "عربي", key="top_language", help="English" if ar else "العربية", icon=":material/language:", width="content"):
                    other="en" if ar else "ar-EG"
                    state.set_language(other); st.query_params["lang"]=other; st.rerun()
                with st.popover(label, icon=":material/account_circle:", help=label):
                    if client.connection().display_name:
                        st.caption(client.connection().display_name)
                    if not client.connection().password_change_required:
                        if st.button("My account" if not ar else "حسابي", icon=":material/person:", key="top_account", use_container_width=True):
                            connected.navigate_to("account")
                    connected.sign_out_button("top_signout")
    if client.connection().password_change_required:
        ui.banner(state.t("connected.password_change_required"),tone="warn",glyph="!")
    connected.render_connected()
    st.divider()
    st.caption("Educational research prototype · Synthetic inputs only · Not for clinical diagnosis or treatment." if not ar else "نموذج بحثي تعليمي · بيانات اصطناعية فقط · ليس للتشخيص أو العلاج السريري.")


if __name__ == "__main__":  # pragma: no cover - direct execution guard
    main()
