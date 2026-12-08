from __future__ import annotations
import streamlit as st
from term1_dashboard.ui import theme

PALETTE = {
    "ink":"#f8f5f6", "ink_soft":"#ead6df", "muted":"#cfb3c0",
    "line":"#6b3d50", "line_soft":"#462936", "paper":"#291720",
    "paper_tint":"#160c12", "navy":"#351923", "navy_soft":"#4b1c30",
    "blue":"#f3cad7", "blue_soft":"#3e2231", "green":"#7fe0aa",
    "green_soft":"#183b2b", "amber":"#f4c67c", "amber_soft":"#47301e",
    "red":"#a2273a", "red_soft":"#4d202c", "red_line":"#9e425c",
    "violet":"#d8c2ff", "violet_soft":"#3d2c53",
}

def apply(language):
    direction="rtl" if language=="ar-EG" else "ltr"
    common = "<style>[data-testid='stMainBlockContainer'],[data-testid='stSidebar']{direction:"+direction+"}</style>"+CSS+(RTL if direction=="rtl" else "")
    dark = theme.css(language, {**theme.COLORS, **PALETTE})+common+DARK_LEGEND_CSS+DARK_BUTTON_CSS
    light = theme.css(language, {**theme.COLORS, **LIGHT_PALETTE})+common+LIGHT_CSS+LIGHT_LEGEND_CSS+LIGHT_BUTTON_CSS
    render_appearance(dark, light)

CSS="""<style>
.stApp{background:radial-gradient(ellipse at 92% 0%,#401c2b 0,transparent 38%),#160c12;color:#f8f5f6}
[data-testid='stSidebar']{background:linear-gradient(165deg,#29141e,#1c1018);border-inline-end:1px solid #633447}
.block-container{max-width:1450px;padding-top:1.6rem;padding-bottom:2rem}
.cai-masthead{background:linear-gradient(110deg,#321721,#641f39);border:1px solid #824259;box-shadow:0 8px 28px #0004;border-radius:20px;padding:22px 26px}
.cai-masthead p{color:#edd2dc}.cai-card,.cai-metric{background:linear-gradient(145deg,#321e29,#25151e);border-color:#684052;border-radius:17px;box-shadow:0 8px 22px #0002}
.cai-banner{color:#ffe6b7}.cai-banner-info{color:#f6d9e3}.cai-banner-ok{color:#b8f4d0}.cai-banner-danger{color:#ffbcca}.cai-banner-violet{color:#e1d0ff}
.tone-neutral,.tone-muted{background:#38232e;border-color:#694252}.tone-pending{background:#47301e;color:#f4c67c;border-color:#88613b}.tone-danger{color:#ffbcca;background:#4d202c;border-color:#9e425c}
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{border-radius:12px;min-height:40px;border:1px solid #82465e;font-weight:650;transition:transform .15s ease,box-shadow .15s ease}
.stButton>button[kind='primary'],.stFormSubmitButton>button[kind='primary']{background:#b3264d;color:#fff;border-color:#d65b7b}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px);box-shadow:0 4px 12px #c3264d33;border-color:#e66e90}
.stApp input,.stApp textarea{color:#f8f5f6}.stApp [data-testid='stForm']{border-color:#684052;border-radius:16px}
.stApp a{color:#ff9db6}.cai-report{color:#2a2a24}.cai-score-dial{background:conic-gradient(#d64a70 0 var(--pct),var(--cai-line-soft) var(--pct) 100%)}.cai-scale-mark{background:#d64a70}
.cai-brand-shared{font-size:1.2rem;font-weight:800;margin:0 0 1rem;color:#fff}.cai-brand-shared b{color:#ff5978}
.cai-brand-shared span{display:inline-block;animation:brandPulse 2.4s ease-in-out infinite;color:#ff5978;margin-inline-end:.3rem}
@keyframes brandPulse{0%,100%{transform:scale(1)}12%{transform:scale(1.14)}24%{transform:scale(1)}36%{transform:scale(1.06)}}
@media(prefers-reduced-motion:reduce){.cai-brand-shared span{animation:none}.stButton>button,.stFormSubmitButton>button{transition:none}}
@media(max-width:800px){.block-container{padding-inline:1rem}.cai-kv{grid-template-columns:1fr}.cai-kv dt{white-space:normal}}
</style>"""

RTL="""<style>
.stApp{direction:rtl;font-family:Tahoma,Arial,sans-serif}.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label{text-align:right}.stApp input[type=email],.stApp input[type=password],.stApp code{direction:ltr;text-align:left}
[data-testid='stSidebar']{direction:rtl}[data-testid='stSidebar'] button{text-align:right}.cai-kv dd{overflow-wrap:anywhere}
</style>"""
CSS += """<style>
.block-container{padding-top:3rem!important;max-width:1360px}
[data-testid='stSidebar'] [data-testid='stSidebarContent']{padding-top:.3rem}
.cai-masthead{padding:14px 22px!important;margin-bottom:.4rem}.cai-masthead h1{font-size:1.45rem!important;margin:0}.cai-masthead p{margin:.3rem 0}.cai-chips:empty{display:none}
[data-testid='stSidebar'] .stButton button{justify-content:flex-start;min-height:36px;border-radius:9px;font-size:.92rem;box-shadow:none;white-space:normal}
[data-testid='stSidebar'] .stButton button[kind='secondary']{background:transparent;border-color:transparent;color:#f0dce5}
[data-testid='stSidebar'] .stButton button:hover{background:#542337;border-color:#99506b;transform:none}
[data-testid='stCaptionContainer'],.cai-muted,.cai-kv dt{color:#d1b8c5!important}
.cai-kv dd{overflow-wrap:anywhere}.cai-card{padding:16px 20px!important}.cai-score-dial{width:146px;height:146px}
.stApp [data-testid='stMetric']{background:#291720;border:1px solid #6b3d50;border-radius:15px;padding:16px}
.stApp button:focus-visible,.stApp a:focus-visible{outline:2px solid #ff9ab8;outline-offset:3px}
.cai-shap-track{background:#442e3c!important}.cai-shap-fill.positive{background:#39b9bc!important}.cai-shap-fill.negative{background:#d65978!important}
</style>"""

CSS += """<style>
[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl'],[data-testid='stSidebarCollapseButton']{display:none!important}
.block-container{max-width:1500px!important;padding-top:1.15rem!important;padding-inline:clamp(1rem,4vw,4rem)!important}
.st-key-enterprise_topbar{border-bottom:1px solid #643547;padding-bottom:.6rem;margin-bottom:.4rem}
.st-key-enterprise_topbar .cai-brand-shared{margin:0;font-size:1.55rem;letter-spacing:-.03em}
.st-key-enterprise_topbar .stButton button{min-height:36px}
.st-key-enterprise_topnav [role='radiogroup']{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.st-key-enterprise_topnav [role='radiogroup'] label{padding:8px 13px;margin:0;border:1px solid transparent;border-radius:11px;background:#291720;transition:background .15s ease,border .15s ease;white-space:normal;cursor:pointer}
.st-key-enterprise_topnav [role='radiogroup'] label:hover{background:#492333;border-color:#99506b}
.st-key-enterprise_topnav [role='radiogroup'] label:has(input:checked){background:#7c2641;border-color:#e46887}
.st-key-enterprise_topnav [role='radiogroup'] label:focus-within{outline:2px solid #ff9ab8;outline-offset:2px}
.cai-masthead{background:radial-gradient(ellipse at 90% 10%,#83304a88,transparent 50%),linear-gradient(110deg,#321721,#4a1d2e);padding:18px 24px!important}
.cai-insight{display:flex;align-items:center;gap:16px;border:1px solid #684052;background:linear-gradient(125deg,#301b26,#21131b);border-radius:15px;padding:14px 18px;margin:8px 0;min-width:0}
.cai-insight .glyph{font-size:1.6rem;font-weight:750;min-width:36px;text-align:center;color:#f0b7ca}.cai-insight .copy{flex:1;min-width:0}.cai-insight strong{color:#fff5f9;font-size:1rem}.cai-insight p{color:#e6cad6;margin:.25rem 0;font-size:.9rem}.cai-contrib-track{height:5px;border-radius:5px;background:#503141;overflow:hidden;margin-top:.5rem}.cai-contrib-fill{height:100%;background:#dc6186;border-radius:5px;transition:width .25s ease}
@media(max-width:650px){.st-key-enterprise_topnav [role='radiogroup'] label{font-size:.8rem;padding:7px 8px}.cai-insight{padding:10px 12px;gap:8px}}
@media(prefers-reduced-motion:reduce){.cai-contrib-fill,.st-key-enterprise_topnav [role='radiogroup'] label{transition:none}}
</style>"""

# R3: native navigation controls with an understated underline, no radio glyphs.
CSS += """<style>
[data-testid='stMainBlockContainer'],[data-testid='stAppViewBlockContainer'],.block-container{padding-top:1.25rem!important;max-width:1560px!important}
.st-key-enterprise_topbar{background:#21121b;border:1px solid #523042;border-radius:15px;padding:10px 16px!important;margin:0 0 1.1rem!important;box-shadow:0 8px 28px #0002}
.cai-nav-brand{display:flex;align-items:center;gap:9px;white-space:nowrap;font-size:1.18rem;font-weight:750;letter-spacing:-.035em;color:#fff;min-height:40px}
.cai-nav-brand b{color:#ff7898}.cai-nav-brand svg{flex:none}
.st-key-enterprise_topnav{flex:0 1 auto!important;min-width:0}
.st-key-enterprise_topnav .stButton button{background:transparent!important;border:0!important;border-bottom:2px solid transparent!important;border-radius:0!important;min-height:40px!important;padding:5px 9px!important;font-weight:600!important;box-shadow:none!important;white-space:nowrap;color:#e7cfd9!important;font-size:.88rem!important;transform:none!important}
.st-key-enterprise_topnav .stButton button[kind='primary'],.st-key-enterprise_topnav .stButton button[data-testid='stBaseButton-primary']{color:#ff9ab6!important;border-bottom-color:#fa6d91!important;background:#42202f!important;border-radius:7px 7px 0 0!important}
.st-key-enterprise_topnav .stButton button:hover{color:#fff!important;background:#38202d!important;border-bottom-color:#b65a79!important}
.st-key-enterprise_actions .stButton button,.st-key-enterprise_actions [data-testid='stPopoverButton'],.st-key-enterprise_topnav [data-testid='stPopoverButton']{min-height:36px!important;border-radius:8px!important;background:#291720!important;border:1px solid #684052!important;font-size:.85rem!important;white-space:nowrap;padding:4px 9px!important;box-shadow:none!important}
.st-key-enterprise_actions{flex:0 0 auto!important}
.st-key-doctor_patient_summary{max-width:360px}.st-key-doctor_patient_summary [data-testid='stMetric']{padding:12px 16px!important}
.st-key-doctor_patient_directory .cai-card{max-width:850px;padding:12px 18px!important}.st-key-doctor_patient_directory .cai-card p{margin:.35rem 0!important}
@media(max-width:900px){.st-key-enterprise_topbar{padding:8px 12px!important}.st-key-enterprise_topnav .stButton button{padding:4px 7px!important}.cai-nav-brand{font-size:1.1rem}}
</style>"""

# Keep native Appearance menu available; hide only decoration.
CSS += """<style>
html body [data-testid='stDecoration'] {
  display:none!important; visibility:hidden!important; opacity:0!important;
  pointer-events:none!important; background:none!important; box-shadow:none!important;
  height:0!important; min-height:0!important; padding:0!important;
}
.st-key-enterprise_topbar {
  position:relative!important; z-index:110!important;
  background:#26151f!important; opacity:1!important;
  border:1px solid #754457!important; border-radius:15px!important;
  padding:10px 16px!important; margin:0 0 1.1rem!important;
  box-shadow:0 6px 22px #0003!important;
}
.st-key-enterprise_topbar .cai-nav-brand{color:#fff7fa!important;transform:translateY(-8px)}
.st-key-enterprise_topnav .stButton button {color:#f0dce5!important;opacity:1!important}
.st-key-enterprise_topnav .stButton button[kind='primary'],
.st-key-enterprise_topnav .stButton button[data-testid='stBaseButton-primary']{
  color:#ffb1c6!important;background:#482131!important;border-bottom-color:#ff789b!important;
}
.st-key-enterprise_actions .stButton button,
.st-key-enterprise_actions [data-testid='stPopoverButton'],
.st-key-enterprise_topnav [data-testid='stPopoverButton']{color:#f5e5ec!important}
@media(max-width:900px){.st-key-enterprise_topbar{padding:8px 10px!important}}
</style>"""

# E02: bounded shared content polish; keep the accepted navbar unchanged.
CSS += """<style>
[data-testid='stHeading'] a[href^='#'],[data-testid='stHeadingWithActionElements'] a[href^='#']{display:none!important}
[data-testid='stCaptionContainer'] p,[data-testid='stCaptionContainer'] span,.cai-small{color:#cbb3bf!important;opacity:1!important}
.cai-insight{padding:8px 14px;margin:4px 0;gap:10px;border-radius:10px}
.cai-insight .copy{text-align:start!important}.cai-insight .copy strong{display:inline-block;text-align:start!important}.cai-insight .copy p{text-align:start!important;margin:3px 0!important}
.cai-factor-value{display:inline-block;unicode-bidi:isolate;color:#f0c9d9;margin-inline-start:10px;font-size:.9rem}
.cai-history-event{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap;border:1px solid #684052;border-radius:10px;background:#291720;padding:10px 14px;margin:4px 0;text-align:start}
.cai-history-event strong{flex:1 1 180px;color:#fff5f9}.cai-history-event span{color:#e6cad6;unicode-bidi:isolate}
.st-key-doctor_patient_directory [data-testid='stVerticalBlockBorderWrapper']{padding-bottom:8px}
@media(max-width:650px){.cai-history-event{gap:5px}.cai-history-event strong{flex-basis:100%}}
</style>"""


# Native Streamlit theme is per browser/session; no process-wide palette mutation.
def is_light():
    return st.context.theme.type != "dark"

LIGHT_PALETTE = {
    "ink":"#172033", "ink_soft":"#475569", "muted":"#475569",
    "line":"#E2E8F0", "line_soft":"#E2E8F0", "paper":"#FFFFFF",
    "paper_tint":"#F8FAFC", "navy":"#B4233B", "navy_soft":"#8F1B30",
    "teal":"#B4233B", "teal_soft":"#FCE7EB", "teal_line":"#E8B9C2",
    "amber":"#92400E", "amber_soft":"#FEF3C7", "amber_line":"#E5C98A",
    "red":"#B91C1C", "red_soft":"#FEE2E2", "red_line":"#F0B8C0",
    "blue":"#1D4F91", "blue_soft":"#E8EEF8", "green":"#166534",
    "green_soft":"#E6F2EA", "violet":"#4B3F8F", "violet_soft":"#ECEBF7",
}

# Layout and native controls remain shared. The menu is available in both modes.
CSS += """<style>
[data-testid='stHeader']{background:transparent!important}
[data-testid='stMainBlockContainer'],[data-testid='stAppViewBlockContainer'],.block-container{padding-top:3.1rem!important}
.st-key-enterprise_topbar{z-index:1!important}
</style>"""

LIGHT_CSS = """<style>
.stApp{background:#F8FAFC;color:#172033}
[data-testid='stSidebar']{background:#FFFFFF;border-color:#E2E8F0}
.cai-masthead{background:#FFFFFF;border-color:#E2E8F0;box-shadow:0 4px 16px #17203309;color:#172033}
.cai-masthead h1,.cai-masthead p{color:#172033}.cai-chip{background:#FCE7EB;color:#B4233B;border-color:#E2E8F0}
.cai-card,.cai-metric,.stApp [data-testid='stMetric']{background:#FFFFFF;border-color:#E2E8F0;box-shadow:0 2px 8px #17203308}
.cai-banner{color:#92400E}.cai-banner-info{color:#1D4F91}.cai-banner-ok{color:#166534}.cai-banner-danger{color:#B91C1C}.cai-banner-violet{color:#4B3F8F}
.tone-neutral,.tone-muted{background:#F1F5F9;border-color:#E2E8F0;color:#475569}.tone-pending{background:#FEF3C7;color:#92400E;border-color:#E5C98A}.tone-danger{color:#B91C1C;background:#FEE2E2;border-color:#F0B8C0}
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{border-color:#CBD5E1}
.stButton>button[kind='primary'],.stFormSubmitButton>button[kind='primary']{background:#B4233B;color:#FFFFFF;border-color:#B4233B}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover{border-color:#B4233B;box-shadow:0 4px 12px #B4233B18}
.stApp input,.stApp textarea{color:#172033}.stApp [data-testid='stForm']{border-color:#E2E8F0}
.stApp a{color:#B4233B}.cai-report{color:#2a2a24}.cai-score-dial{background:conic-gradient(#B4233B 0 var(--pct),var(--cai-line-soft) var(--pct) 100%)}.cai-scale-mark{background:#B4233B}
.cai-brand-shared{color:#172033}.cai-brand-shared b,.cai-brand-shared span{color:#B4233B}
[data-testid='stSidebar'] .stButton button[kind='secondary']{color:#172033}[data-testid='stSidebar'] .stButton button:hover{background:#FCE7EB;border-color:#B4233B}
[data-testid='stCaptionContainer'],[data-testid='stCaptionContainer'] p,[data-testid='stCaptionContainer'] span,.cai-small,.cai-muted,.cai-kv dt{color:#475569!important}
.stApp button:focus-visible,.stApp a:focus-visible{outline-color:#B4233B}
.cai-shap-track{background:#E2E8F0!important}.cai-shap-fill.positive{background:#0F7B75!important}.cai-shap-fill.negative{background:#B4233B!important}
.cai-legend .sw[style*='#a2273a']{background:#B4233B!important}
.cai-insight{background:#FFFFFF;border-color:#E2E8F0}.cai-insight .glyph{color:#B4233B}.cai-insight strong{color:#172033}.cai-insight p{color:#475569}.cai-contrib-track{background:#E2E8F0}.cai-contrib-fill{background:#B4233B}
.st-key-enterprise_topbar{background:#FFFFFF!important;border-color:#E2E8F0!important;box-shadow:0 4px 16px #17203309!important}
.st-key-enterprise_topbar .cai-nav-brand{color:#172033!important}.cai-nav-brand b{color:#B4233B}.cai-nav-brand svg rect{fill:#FCE7EB}.cai-nav-brand svg path{stroke:#B4233B}
.st-key-enterprise_topnav .stButton button{color:#172033!important}
.st-key-enterprise_topnav .stButton button[kind='primary'],.st-key-enterprise_topnav .stButton button[data-testid='stBaseButton-primary']{color:#B4233B!important;background:#FCE7EB!important;border-bottom-color:#B4233B!important}
.st-key-enterprise_topnav .stButton button:hover{color:#B4233B!important;background:#FCE7EB!important;border-bottom-color:#B4233B!important}
.st-key-enterprise_actions .stButton button,.st-key-enterprise_actions [data-testid='stPopoverButton'],.st-key-enterprise_topnav [data-testid='stPopoverButton']{background:#FFFFFF!important;border-color:#CBD5E1!important;color:#172033!important}
.st-key-enterprise_topnav [role='radiogroup'] label{background:#FFFFFF}.st-key-enterprise_topnav [role='radiogroup'] label:hover,.st-key-enterprise_topnav [role='radiogroup'] label:has(input:checked){background:#FCE7EB;border-color:#B4233B}.st-key-enterprise_topnav [role='radiogroup'] label:focus-within{outline-color:#B4233B}
.cai-factor-value{color:#475569}.cai-history-event{background:#FFFFFF;border-color:#E2E8F0}.cai-history-event strong{color:#172033}.cai-history-event span{color:#475569}
</style>"""


# Theme switching is browser-local: Streamlit changes color-scheme before Python reruns.
# No session data, network traffic, authentication, or backend calls are involved.
DARK_LEGEND_CSS = """<style>
.cai-legend .sw[style*='#0f7b75']{background:#39b9bc!important}
.cai-legend .sw[style*='#a2273a']{background:#d65978!important}
</style>"""
LIGHT_LEGEND_CSS = """<style>
.cai-legend .sw[style*='#0f7b75']{background:#0F7B75!important}
.cai-legend .sw[style*='#a2273a']{background:#B4233B!important}
</style>"""

THEME_SYNC_SCRIPT = """<script>
(() => {
  const key = "__caiAppearanceSync";
  if (typeof window[key] === "function") window[key]();
  let timer = 0;
  let missing = 0;
  const sync = () => {
    const app = document.querySelector(".stApp");
    const sheets = document.querySelectorAll("style[data-cai-appearance]");
    if (!app || sheets.length === 0) {
      if (++missing >= 30) stop();
      return;
    }
    missing = 0;
    const scheme = getComputedStyle(app).colorScheme.trim();
    if (scheme !== "light" && scheme !== "dark") return;
    // One active stylesheet family per browser. No synthetic widget clicks.
    for (const sheet of sheets) {
      const media = sheet.dataset.caiAppearance === scheme ? "all" : "not all";
      if (sheet.media !== media) sheet.media = media;
    }
  };
  const stop = () => {
    window.clearInterval(timer);
    document.removeEventListener("visibilitychange", sync);
    if (window[key] === stop) delete window[key];
  };
  window[key] = stop;
  document.addEventListener("visibilitychange", sync);
  timer = window.setInterval(() => { if (!document.hidden) sync(); }, 100);
  sync();
})();
</script>"""


def render_appearance(dark_css, light_css):
    # Use the server-reported mode only as the first-paint fallback.
    initial = "light" if is_light() else "dark"
    def mark(css, mode):
        media = "all" if mode == initial else "not all"
        return css.replace("<style>", f'<style data-cai-appearance="{mode}" media="{media}">')
    st.html(mark(dark_css, "dark")+mark(light_css, "light"))
    st.html(THEME_SYNC_SCRIPT, unsafe_allow_javascript=True)


# F5-02-T06: action hierarchy; shared palette, native roles preserved.
DARK_BUTTON_CSS = "<style>\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='primary'],[data-testid$='-primary']):enabled{background:#C3264D;border-color:#C3264D;color:#FFFFFF}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='primary'],[data-testid$='-primary']):enabled:hover{background:#A51E40;border-color:#A51E40;color:#FFFFFF}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):enabled{background:#291720;border-color:#DC6186;color:#F8F5F6}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):enabled:hover,.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):is(.st-key-connected_home_messages *):enabled{background:#462936;border-color:#DC6186;color:#F8F5F6}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):is(.st-key-connected_home_messages *):enabled:hover{background:#291720;border-color:#DC6186;color:#F8F5F6}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='tertiary'],[data-testid$='-tertiary']):enabled{color:#F8F5F6;background:transparent;border-color:transparent}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='tertiary'],[data-testid$='-tertiary']):enabled:hover{background:#462936;color:#F8F5F6}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):disabled{background:#38232E;color:#CFB3C0;border-color:#6B3D50;opacity:1;cursor:not-allowed;transform:none;box-shadow:none}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):focus-visible{outline:2px solid #DC6186;outline-offset:3px}\n@media(prefers-reduced-motion:reduce){.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *){transition:none} .stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):hover{transform:none}}\n</style>"
LIGHT_BUTTON_CSS = "<style>\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='primary'],[data-testid$='-primary']):enabled{background:#B4233B;border-color:#B4233B;color:#FFFFFF}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='primary'],[data-testid$='-primary']):enabled:hover{background:#8F1B30;border-color:#8F1B30;color:#FFFFFF}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):enabled{background:#FFFFFF;border-color:#B4233B;color:#B4233B}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):enabled:hover,.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):is(.st-key-connected_home_messages *):enabled{background:#FCE7EB;border-color:#B4233B;color:#B4233B}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='secondary'],[data-testid$='-secondary']):is(.st-key-connected_home_messages *):enabled:hover{background:#FFFFFF;border-color:#B4233B;color:#B4233B}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='tertiary'],[data-testid$='-tertiary']):enabled{color:#B4233B;background:transparent;border-color:transparent}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):is([kind='tertiary'],[data-testid$='-tertiary']):enabled:hover{background:#FCE7EB;color:#B4233B}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):disabled{background:#E2E8F0;color:#475569;border-color:#CBD5E1;opacity:1;cursor:not-allowed;transform:none;box-shadow:none}\n.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):focus-visible{outline:2px solid #B4233B;outline-offset:3px}\n@media(prefers-reduced-motion:reduce){.stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *){transition:none} .stApp :is(.stButton,.stFormSubmitButton,.stDownloadButton)>button:not(.st-key-enterprise_topbar *):hover{transform:none}}\n</style>"
