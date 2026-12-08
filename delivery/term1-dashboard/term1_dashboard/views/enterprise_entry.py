from __future__ import annotations
import streamlit as st
from term1_dashboard import client, state
from term1_dashboard.ui.enterprise_theme import render_appearance
from term1_dashboard.transport import TransportError
from term1_dashboard.transport.contract import RequestShapeError

COPY={
'en':{'welcome':'Welcome to CardioAssist AI','lead':'A connected cardiovascular research and follow-up platform.','select':'Choose your portal','doctor':('Doctor','Review assessments and follow up with your assigned patients.'),'patient':('Patient','Explore your assessments, reports and follow-up messages.'),'admin':('Admin','Manage accounts and authorized access.'),'continue':'Continue as','signin':'Sign in','back':'All portals','email':'Email address','password':'Password','invalid':'Enter your email address and password.','error':'Unable to sign in. Check your credentials or contact your administrator.','mismatch':'This account belongs to a different portal. Select the correct portal and sign in again.','disclaimer':'Educational research prototype. Synthetic inputs only. Not for clinical diagnosis or treatment.','features':['Assessment & follow-up','Explainable AI','Role-based access'],'feature_text':['Connected workflows for assigned patients.','Research results with SHAP and LIME explanations.','Access determined by your authenticated account.']},
'ar-EG':{'welcome':'مرحبًا بك في CardioAssist AI','lead':'منصة بحثية مترابطة لتقييمات القلب والمتابعة.','select':'اختر بوابة الدخول','doctor':('الطبيب','راجع التقييمات وتابع المرضى المسندين إليك.'),'patient':('المريض','اطلع على التقييمات والتقارير ورسائل المتابعة.'),'admin':('مسؤول النظام','أدر الحسابات والصلاحيات المصرح بها.'),'continue':'الدخول بصفة','signin':'تسجيل الدخول','back':'كل البوابات','email':'البريد الإلكتروني','password':'كلمة المرور','invalid':'أدخل البريد الإلكتروني وكلمة المرور.','error':'تعذر تسجيل الدخول. راجع بيانات الدخول أو تواصل مع المسؤول.','mismatch':'هذا الحساب يتبع بوابة مختلفة. اختر البوابة الصحيحة وسجل الدخول مجددًا.','disclaimer':'نموذج بحثي تعليمي. بيانات اصطناعية فقط. ليس للتشخيص أو العلاج السريري.','features':['التقييم والمتابعة','ذكاء اصطناعي قابل للتفسير','صلاحيات حسب الدور'],'feature_text':['مسارات مترابطة للمرضى المسندين.','نتائج بحثية بتفسيرات SHAP وLIME.','الصلاحيات حسب الحساب المسجل.']}}
CSS="""<style>
.stApp{background:radial-gradient(ellipse at 84% 12%,#542334 0,transparent 38%),radial-gradient(ellipse at 12% 82%,#381321 0,transparent 45%),#160c12;color:#f8f5f6}
[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']{display:none!important}
[data-testid='stHeader']{background:transparent}
.block-container{max-width:1320px;padding:2rem 3rem 2rem}
.cai-brand{font-size:1.35rem;font-weight:800;letter-spacing:-.03em;color:#fff;border-bottom:1px solid #643344;padding:.2rem 0 1rem}.cai-brand b{color:#ff5978}
.cai-hero{display:grid;grid-template-columns:1.45fr 1fr;align-items:center;gap:1rem;min-height:235px;padding:1.1rem 0}.cai-hero h1{color:#fff7fa;font-size:clamp(2rem,4vw,3.5rem);line-height:1.07;margin:0 0 1rem;font-weight:800;letter-spacing:-.04em}.cai-hero p{color:#d8bdc8;font-size:1.12rem;max-width:620px}.cai-eyebrow{color:#ff9caf;letter-spacing:.12em;font-size:.8rem;font-weight:700;margin-bottom:.8rem}.cai-heart{width:100%;max-height:245px;overflow:visible}.cai-heart .pulse{transform-box:fill-box;transform-origin:center;animation:caiPulse 2.1s ease-in-out infinite}.cai-heart .trace{stroke-dasharray:160 600;animation:caiTrace 3s linear infinite}.cai-heart .ring{animation:caiRing 2.8s ease-in-out infinite;transform-origin:center;transform-box:fill-box}
@keyframes caiPulse{0%,100%{transform:scale(1)}12%{transform:scale(1.06)}24%{transform:scale(1)}36%{transform:scale(1.035)}}@keyframes caiTrace{from{stroke-dashoffset:760}to{stroke-dashoffset:0}}@keyframes caiRing{50%{opacity:.35}}@media(prefers-reduced-motion:reduce){.cai-heart *{animation:none!important}.stButton button{transition:none!important}}
.st-key-role_doctor,.st-key-role_patient,.st-key-role_admin{background:linear-gradient(150deg,#351923,#25131b);border:1px solid #704051;border-radius:22px;padding:1.15rem;box-shadow:0 12px 30px #0003;min-height:215px}.st-key-role_patient{background:linear-gradient(150deg,#522035,#29141e);border-color:#a34d69}.cai-role-icon{display:inline-flex;align-items:center;justify-content:center;background:#6d263c;border-radius:16px;width:56px;height:56px;color:#ffd6e1}.cai-role-icon.patient{background:#85314c;color:#ff97aa}.cai-role h3{font-size:1.45rem;color:#fff;margin:.6rem 0 .4rem}.cai-role p{color:#e3c9d2;min-height:52px;line-height:1.5;margin:0 0 .35rem}.stButton button,.stFormSubmitButton button{border-radius:12px;min-height:44px;border:1px solid #d65b7b;background:#a51e40;color:#fff;font-weight:700;transition:transform .15s,background .15s}.stButton button:hover,.stFormSubmitButton button:hover{background:#c3264d;color:#fff;transform:translateY(-1px)}.st-key-role_patient button{background:#b3264d;border-color:#e5708e}.st-key-role_patient button:hover{background:#ce345b}.stApp h2,.stApp h3,.stApp label,.stApp [data-testid='stCaptionContainer']{color:#f8edf1}.stApp input{background:#29151e!important;color:#fff!important}.stApp [data-testid='stForm']{border-color:#714454;background:#28151e;border-radius:20px;padding:1.5rem}.cai-feature{padding:.65rem 0;color:#e3c5d0}.cai-feature strong{color:#fff7fa}.cai-foot{border-top:1px solid #603342;color:#c9a9b6;font-size:.85rem;padding:1rem 0;margin-top:1.2rem}.cai-note{color:#c9a9b6;font-size:.83rem}
@media(max-width:800px){[data-testid='stAppViewBlockContainer']{padding:1rem}.cai-hero{grid-template-columns:1fr}.cai-heart{max-height:170px}.cai-role p{min-height:0}}
</style>"""
HEART='''<svg class="cai-heart" viewBox="0 0 520 250" role="img" aria-label="Decorative heart illustration, not a patient ECG"><defs><linearGradient id="heartFill" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#fb718b"/><stop offset="1" stop-color="#7c2147"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g fill="none" stroke="#e57391" opacity=".24"><circle cx="260" cy="125" r="110"/><circle cx="260" cy="125" r="97" stroke-dasharray="3 7"/><circle class="ring" cx="260" cy="125" r="85" stroke-width="2"/></g><path d="M0 130 H80 l12 -14 12 14 h18 l10 -26 12 55 14 -90 12 61 H520" fill="none" stroke="#824154" stroke-width="2"/><path class="trace" d="M0 130 H80 l12 -14 12 14 h18 l10 -26 12 55 14 -90 12 61 H350 l12 -14 12 14 h18 l10 -26 12 55 14 -90 12 61 H520" fill="none" stroke="#ff819e" stroke-width="3" filter="url(#glow)"/><g class="pulse"><path d="M260 207 C220 180 173 145 173 100 C173 54 225 40 260 79 C295 40 347 54 347 100 C347 145 300 180 260 207Z" fill="url(#heartFill)" stroke="#ff94a7" stroke-width="2"/><path d="M195 124h30l11 -16 14 30 14 -49 14 35h47" stroke="#ffe4ed" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="4"/></g></svg>'''
ICONS={'doctor':'<path d="M5 3v8a5 5 0 0 0 10 0V3M3 3h4m6 0h4m-7 13v2a4 4 0 0 0 8 0v-3"/><circle cx="18" cy="12" r="3"/>','patient':'<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0l-1 1-1-1a5.5 5.5 0 0 0-7.8 7.8l8.8 8.8 8.8-8.8a5.5 5.5 0 0 0 0-7.8Z"/><path d="M3 12h5l2-4 3 8 2-4h6"/>','admin':'<path d="m12 3 8 4v5c0 5-3 8-8 10-5-2-8-5-8-10V7z"/><path d="m8 12 3 3 5-6"/>'}
def render():
    lang=state.language(); t=COPY.get(lang,COPY['en']); direction='rtl' if lang=='ar-EG' else 'ltr'
    render_appearance(CSS, CSS+LIGHT_CSS)
    if lang == "ar-EG":
        st.markdown("<style>.stApp{font-family:Tahoma,Arial,sans-serif;direction:rtl}.stApp input{direction:ltr}</style>",unsafe_allow_html=True)
    st.markdown('<style>[data-testid="stMainBlockContainer"]{direction:'+direction+'}</style>',unsafe_allow_html=True)
    a,b=st.columns([5,1])
    with a: st.markdown('<div class="cai-brand">♡ CardioAssist <b>AI</b></div>',unsafe_allow_html=True)
    with b:
        if st.button('English' if lang=='ar-EG' else 'العربية',key='enterprise_lang',use_container_width=True):
            other='en' if lang=='ar-EG' else 'ar-EG'; state.set_language(other); st.query_params['lang']=other; st.rerun()
    selected=st.session_state.get('enterprise_portal')
    if selected not in ('doctor','patient','admin'):
        st.markdown(f'<div class="cai-hero"><div><div class="cai-eyebrow">CardioAssist AI</div><h1>{t["welcome"]}</h1><p>{t["lead"]}</p></div>{HEART}</div>',unsafe_allow_html=True)
        st.subheader(t['select'])
        for col,role in zip(st.columns(3),('doctor','patient','admin')):
            with col:
                with st.container(key='role_'+role):
                    title,desc=t[role]; svg='<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'+ICONS[role]+'</svg>'
                    st.markdown(f'<div class="cai-role"><span class="cai-role-icon {role}">{svg}</span><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
                    if st.button(t['continue']+' '+title+'  →',key='portal_'+role,use_container_width=True):
                        st.session_state['enterprise_portal']=role; st.rerun()
        st.write('')
        for col,i in zip(st.columns(3),range(3)):
            with col: st.markdown(f'<div class="cai-feature"><strong>{t["features"][i]}</strong><br>{t["feature_text"][i]}</div>',unsafe_allow_html=True)
    else:
        if st.button('← '+t['back'],key='enterprise_back'):
            st.session_state.pop('enterprise_portal',None); st.rerun()
        _,middle,_=st.columns([1,2,1])
        with middle:
            st.subheader(t[selected][0]+' · '+t['signin'])
            with st.form('enterprise_login_'+selected,clear_on_submit=True):
                email=st.text_input(t['email']); password=st.text_input(t['password'],type='password'); submitted=st.form_submit_button(t['signin'],use_container_width=True,type='primary')
            if submitted:
                if '@' not in email or not password: st.error(t['invalid'])
                else:
                    try:
                        client.login(email,password)
                        if not client.signed_in() or client.role()!=selected:
                            client.sign_out(); st.error(t['mismatch'])
                        else:
                            st.session_state.pop('enterprise_portal',None); st.rerun()
                    except TransportError:
                        if client.signed_in(): client.sign_out()
                        st.error(t['error'])
        if selected == "patient":
            ar=lang=="ar-EG"
            def label(en, artext): return artext if ar else en
            with st.expander(label("Have an invitation? Create a patient account", "لديك دعوة؟ أنشئ حساب مريض")):
                with st.form("enterprise_invited_patient",clear_on_submit=True):
                    code=st.text_input(label("Invitation access code","رمز الدعوة"))
                    identifier=st.text_input(label("Synthetic subject identifier","معرف المشارك الاصطناعي"))
                    email=st.text_input(t["email"])
                    password=st.text_input(t["password"],type="password")
                    consent=st.checkbox(label("I acknowledge the educational synthetic-data scope.","أقر بنطاق الاستخدام التعليمي للبيانات الاصطناعية."))
                    submit=st.form_submit_button(label("Create invited account","إنشاء حساب بالدعوة"))
                if submit:
                    if not consent or not all((code,identifier,email,password)):
                        st.error(label("Complete all fields and acknowledge the scope.","أكمل جميع الحقول وأقر بالنطاق."))
                    else:
                        try:
                            client.register_patient(access_code=code,identifier=identifier,email=email,password=password,consent_ack=consent)
                            if client.signed_in():
                                client.refresh_session()
                                if client.role()!="patient":
                                    client.sign_out(); st.error(t["mismatch"])
                                else:
                                    st.session_state.pop("enterprise_portal",None); st.rerun()
                            else:
                                st.success(label("Account created. Sign in with your new credentials.","تم إنشاء الحساب. سجل الدخول ببياناتك الجديدة."))
                        except (TransportError,RequestShapeError):
                            if client.signed_in(): client.sign_out()
                            st.error(label("Registration could not be completed. Check your invitation and account details.","تعذر التسجيل. راجع الدعوة وبيانات الحساب."))
    st.markdown(f'<div class="cai-foot">CardioAssist AI · {t["disclaimer"]}</div>',unsafe_allow_html=True)


LIGHT_CSS = """<style>
.stApp{background:#F8FAFC;color:#172033}
.cai-brand{color:#172033;border-color:#E2E8F0}.cai-brand b{color:#B4233B}
.cai-hero h1{color:#172033}.cai-hero p{color:#475569}.cai-eyebrow{color:#B4233B}
.st-key-role_doctor,.st-key-role_patient,.st-key-role_admin{background:#FFFFFF;border-color:#E2E8F0;box-shadow:0 4px 16px #1720330d}
.st-key-role_patient{background:#FFFFFF;border-color:#E8B9C2}
.cai-role-icon,.cai-role-icon.patient{background:#FCE7EB;color:#B4233B}
.cai-role h3{color:#172033}.cai-role p{color:#475569}
.stButton button,.stFormSubmitButton button,.st-key-role_patient button{background:#B4233B;border-color:#B4233B;color:#FFFFFF}
.stButton button:hover,.stFormSubmitButton button:hover,.st-key-role_patient button:hover{background:#8F1B30;color:#FFFFFF}
.stApp h2,.stApp h3,.stApp label{color:#172033}.stApp [data-testid='stCaptionContainer']{color:#475569}
.stApp input{background:#FFFFFF!important;color:#172033!important}.stApp [data-testid='stForm']{border-color:#E2E8F0;background:#FFFFFF}
.cai-feature,.cai-foot,.cai-note{color:#475569}.cai-feature strong{color:#172033}.cai-foot{border-color:#E2E8F0}
.cai-heart .trace{stroke:#B4233B}.cai-heart stop:first-child{stop-color:#D95A73}.cai-heart stop:last-child{stop-color:#B4233B}
</style>"""
