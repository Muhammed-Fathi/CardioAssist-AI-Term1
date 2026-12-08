"""UI-only formatting. Do not infer clinical meaning or modify served data."""
from datetime import datetime

def tr(language, en, ar):
    return ar if language == "ar-EG" else en

FIELDS={"age":("Age (years)","العمر (بالسنوات)"),"sex":("Recorded sex","الجنس المسجل"),"cp":("Recorded chest-pain category","فئة ألم الصدر المسجلة"),"trestbps":("Resting blood pressure (mmHg)","ضغط الدم أثناء الراحة (ملم زئبق)"),"restecg":("Recorded resting ECG category","فئة رسم القلب المسجلة")}
CATEGORIES={"sex":{0:("Female","أنثى"),1:("Male","ذكر")},"cp":{1:("Typical angina","ذبحة صدرية نمطية"),2:("Atypical angina","ذبحة صدرية غير نمطية"),3:("Non-anginal pain","ألم غير ذبحي"),4:("Asymptomatic","بدون أعراض")},"restecg":{0:("Normal","طبيعي"),1:("ST-T wave abnormality","تغيرات موجة ST-T"),2:("Probable or definite left ventricular hypertrophy (Estes criteria)","تضخم البطين الأيسر المحتمل أو المؤكد (معايير Estes)")}}

def field_label(field, language):
    return tr(language,*FIELDS.get(field,(str(field),str(field))))

def category(field, value, language):
    if value is None: return "—"
    labels=CATEGORIES.get(field,{}).get(value) if isinstance(value,(int,str)) else None
    return tr(language,*labels) if labels else str(value)

STATUS={"ACCEPTED":("Review accepted","تم قبول المراجعة"),"REJECTED":("Review rejected","تم رفض المراجعة"),"REASSESSMENT_REQUESTED":("Reassessment requested","مطلوب إعادة التقييم"),"PENDING_REVIEW":("Awaiting doctor review","بانتظار مراجعة الطبيب"),"INFERENCE_UNAVAILABLE":("Analysis unavailable","التحليل غير متاح"),"INFERENCE_RUNNING":("Analysis in progress","التحليل جارٍ"),"NOT_REVIEWED":("Not reviewed","لم تتم المراجعة"),"COMPLETE":("Complete","مكتمل"),"CONFIRMED_BY_PATIENT":("Values confirmed","تم تأكيد القيم"),"STORED":("Stored","محفوظ"),"DELIVERED":("Delivered","تم التسليم"),"READ":("Read","تمت القراءة"),"ACTIVE":("Active","نشط")}

def effective_status(item):
    review=item.get("review_state")
    if item.get("status")=="PENDING_REVIEW" and review in ("ACCEPTED","REJECTED","REASSESSMENT_REQUESTED"): return review
    return item.get("status") or "—"

def status_label(value, language):
    return tr(language,*STATUS.get(value,(str(value or "—"),str(value or "—"))))

def source_label(value, language):
    options={"synthetic_demo_patient_manual":("Manual entry · synthetic","إدخال يدوي · اصطناعي"),"synthetic_demo_ocr_confirmed":("Confirmed report · synthetic","تقرير مؤكد · اصطناعي"),"ocr_confirmed":("Confirmed report","تقرير مؤكد")}
    return tr(language,*options.get(value,(str(value or "—"),str(value or "—"))))

def date_label(value, language="en"):
    if not value: return "—"
    try:
        date=datetime.fromisoformat(str(value).replace("Z","+00:00"))
        suffix = " UTC" if date.utcoffset() is not None and date.utcoffset().total_seconds()==0 else ""
        if language == "ar-EG":
            return "\u2066" + date.strftime("%Y-%m-%d · %H:%M") + suffix + "\u2069"
        return date.strftime("%d %b %Y · %H:%M") + suffix
    except (ValueError,TypeError): return str(value)

def history_assessment_ids(queue, history):
    return list(dict.fromkeys(str(i["assessment_id"]) for i in [*queue,*(r for r in history if r.get("kind") in ("ASSESSMENT","REVIEW"))] if i.get("assessment_id")))

def current_review_id(history, assessment_id, review_state):
    # Never substitute a session-only review ID. Refuse ambiguous or missing records.
    rows=[r for r in history if r.get("kind")=="REVIEW" and r.get("assessment_id")==assessment_id]
    if not rows: return None
    latest=rows[0] # served history newest-first
    if latest.get("decision")!=review_state: return None
    return latest.get("review_id")

REASONS={"not_provided":("Not provided","لم يتم تقديمها"),"not_measured":("Not measured","لم يتم قياسها"),"not_available_at_time":("Not available at the time","غير متاحة وقت التسجيل"),"unknown":("Unknown","غير معروف"),"REVIEW_COMPLETE":("Review completed","اكتملت المراجعة"),"OUT_OF_SCOPE":("Outside scope","خارج النطاق"),"UNSUPPORTED_INPUT":("Unsupported input","بيانات غير مدعومة"),"DUPLICATE_OR_SUPERSEDED":("Duplicate or superseded","مكرر أو تم استبداله"),"INPUT_CLARIFICATION_REQUESTED":("Clarify input values","مطلوب توضيح القيم"),"DOCUMENT_CLARIFICATION_REQUESTED":("Clarify report","مطلوب توضيح التقرير"),"UPDATED_INFORMATION_REQUESTED":("Request updated information","مطلوب بيانات محدثة")}
def reason_label(language):
    return lambda value:tr(language,*REASONS.get(value,(str(value),str(value))))
STATUS.update({"EXTRACTED_DRAFT":("Extracted, awaiting confirmation","تم الاستخراج وبانتظار التأكيد"),"NEEDS_MANUAL_REVIEW":("Needs manual review","يحتاج مراجعة يدوية"),"UNSUPPORTED_TEMPLATE":("Unsupported report template","قالب تقرير غير مدعوم")})
