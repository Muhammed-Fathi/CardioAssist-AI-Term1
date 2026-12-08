"""Presentation-only narrative from the authorized result, never a clinical rule."""
from math import isfinite
from . import enterprise_format as ef

def text(value):
    if isinstance(value, dict): return str(value.get('text') or '')
    return str(value or '')

def summarize(cards, language):
    """Use only served ranks, directions and submitted values, no invented classification."""
    rows=[]
    for card in cards or []:
        field=card.get('feature_id'); submitted=card.get('submitted_value') or {}; c=card.get('model_contribution') or {}
        direction=c.get('direction'); rank=c.get('rank_among_nonzero_contributions'); mag=c.get('relative_magnitude')
        if submitted.get('state')!='present': value=ef.tr(language,'Not available','غير متاح')
        else:
            raw=submitted.get('value',submitted.get('raw'))
            value=ef.category(field,raw,language) if raw is not None else str(submitted.get('display') or '—')
            if submitted.get('unit'):
                unit=str(submitted['unit'])
                if language=='ar-EG': unit={'years':'سنة','mmHg':'ملم زئبق'}.get(unit,unit)
                value+=' '+unit
        movement={'positive':('Moved the model output upward','حرّك مخرج النموذج لأعلى'),'negative':('Moved the model output downward','حرّك مخرج النموذج لأسفل'),'neutral':('No recorded contribution','لا توجد مساهمة مسجلة'),'zero':('No recorded contribution','لا توجد مساهمة مسجلة')}.get(direction,('Contribution unavailable','المساهمة غير متاحة'))
        rows.append(dict(field=field,label=ef.field_label(field,language),value=value,direction=direction,movement=ef.tr(language,*movement),rank=rank if type(rank) is int and rank>0 else None,magnitude=mag if type(mag) in (float,int) and isfinite(mag) and 0<=mag<=1 else None,meaning=text(card.get('general_medical_relevance')),heart=text(card.get('heart_relationship') or card.get('cardiovascular_body_relevance')),source=submitted.get('provenance'),limitations=card.get('limitations'),references=card.get('knowledge_references') or []))
    return rows

def ranked(rows):
    return sorted((r for r in rows if r['rank'] is not None and r['direction'] in ('positive','negative')),key=lambda r:r['rank'])

def render(cards,language,role):
    import streamlit as st
    from . import components as ui
    def t(en,ar): return ef.tr(language,en,ar)
    rows=summarize(cards,language); top=ranked(rows)[:3]
    st.markdown('### '+t('What shaped this result?','إيه اللي أثّر في النتيجة؟'))
    if top:
        names=t(', ','، ').join(r['label'] for r in top)
        st.write(t('The strongest recorded contributors for this result were: ','أكبر العوامل المساهمة في النتيجة دي كانت: ')+names+'.')
    else:
        st.info(t('No ranked non-zero contributions are available for this result.','مفيش عوامل مؤثرة مرتبة متاحة للنتيجة دي.'))
    for r in ranked(rows):
        suffix=t(' · Rank ',' · الترتيب ')+str(r['rank'])
        glyph={'positive':'↑','negative':'↓'}.get(r['direction'],'•')
        bar='' if r['magnitude'] is None else '<div class="cai-contrib-track" aria-hidden="true"><div class="cai-contrib-fill" style="width:'+str(100*r['magnitude'])+'%"></div></div>'
        ui.render('<div class="cai-insight"><span class="glyph" aria-hidden="true">'+glyph+'</span><div class="copy"><strong>'+ui.esc(r['label'])+'</strong> <span class="cai-factor-value">'+ui.esc(r['value'])+'</span><p>'+ui.esc(r['movement']+suffix+(' · '+t('Relative contribution: ','المساهمة النسبية: ')+format(r['magnitude']*100,'.1f')+'%' if r['magnitude'] is not None else ''))+'</p>'+bar+'</div></div>')
    st.caption(t('Bar length shows relative model contribution, not a clinical risk percentage.','طول الشريط بيوضح المساهمة النسبية في النموذج، مش نسبة خطر طبي.'))
    st.caption(t('Directions describe the research model relative to its reference data, not medical effects or disease risk.','الاتجاهات دي بتوصف النموذج البحثي مقارنة ببياناته المرجعية، مش تأثير طبي أو نسبة إصابة.'))
    st.markdown('### '+t('Input details','تفاصيل البيانات'))
    for r in rows:
        with st.expander(r['label']+' · '+r['value'], expanded=False):
            st.write(r['meaning'] or t('Meaning unavailable.','الشرح غير متاح.'))
            if r['heart']: st.write(r['heart'])
            st.write(r['movement'])
            limits=r['limitations']; limits=[limits] if isinstance(limits,str) else limits or []
            for line in limits: st.caption(str(line))
            for ref in r['references']:
                st.caption(str(ref.get('title') or '')+' · '+t('Content review pending','مراجعة المحتوى معلقة') if ref.get('content_review_status')=='PENDING_CLINICAL_CONTENT_REVIEW' else str(ref.get('title') or ''))
    st.markdown('### '+t('Research context' if role=='doctor' else 'Understanding your result','سياق التقييم البحثي' if role=='doctor' else 'إزاي تفهم النتيجة؟'))
    if role=='doctor':
        st.write(t('The recorded inputs and their source are shown above. For a new educational review, compare confirmed report values with the synthetic report and consider the model limitations.','البيانات المسجلة ومصدرها موضحين فوق. عند تسجيل مراجعة تعليمية جديدة، قارن القيم المؤكدة بالتقرير الاصطناعي وراجع حدود النموذج.'))
    else:
        st.write(t('Check that the recorded values match your submitted synthetic information. Read the recorded review and follow-up notes, if available.','اتأكد إن القيم المسجلة مطابقة للبيانات الاصطناعية اللي دخلتها. اقرأ حالة المراجعة ورسائل المتابعة لو متاحة.'))
