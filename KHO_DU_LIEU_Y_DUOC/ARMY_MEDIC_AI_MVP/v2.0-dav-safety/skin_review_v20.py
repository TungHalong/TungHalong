"""DEMO structured observation and escalation gate; no image, diagnosis or treatment data."""
FLAGS=('breathing','consciousness','shock','major_bleeding','rapid_deterioration')
OPTIONS={
 'region':['unknown','head_neck','trunk','limbs','hands_feet','skin_folds','multiple','other'],
 'appearance':['unknown','redness','scaling','papules','vesicles','erosion','other'],
 'course':['unknown','new','stable','worsening','recurrent'],
 'symptoms':['unknown','itch','pain','both','neither'],
 'image_state':['unknown','not_taken','technical_issue','synthetic_preview']
}
NOTICE='Chỉ bảng kiểm DEMO và mô tả quan sát, không chẩn đoán, không đánh giá an toàn lâm sàng của ảnh. Có dấu hiệu nguy hiểm: liên hệ cấp cứu/chuyển tuyến theo quy trình, không chờ ảnh hoặc AI.'
SOURCE='https://www.who.int/publications/i/item/basic-emergency-care-approach-to-the-acutely-ill-and-injured'
def meta():return {'flags':list(FLAGS),'options':OPTIONS,'source':SOURCE,'notice':NOTICE,'ai_gate':'BLOCKED_UNVALIDATED'}
def review(d):
 if type(d)!=dict or set(d)!={'flags','observations'}:raise ValueError('Chỉ nhận bảng kiểm DEMO, không ảnh hoặc thông tin định danh')
 f,o=d['flags'],d['observations']
 if type(f)!=dict or set(f)!=set(FLAGS) or any(type(v)!=str or v not in ('yes','no','unknown') for v in f.values()):raise ValueError('Cần đủ có/không/chưa rõ')
 if type(o)!=dict or set(o)!=set(OPTIONS) or any(type(o[k])!=str or o[k] not in OPTIONS[k] for k in OPTIONS):raise ValueError('Mô tả không hợp lệ')
 present=[k for k in FLAGS if f[k]=='yes'];unknown=[k for k in FLAGS if f[k]=='unknown'];missing=[k for k in OPTIONS if o[k]=='unknown']
 status='urgent_review' if present else 'incomplete' if unknown or missing else 'human_review_required'
 return {'level':status,'flag_yes':present,'flag_unknown':unknown,'missing_observations':missing,'observations':o.copy(),'ai_gate':'BLOCKED_UNVALIDATED','clinical_clearance':False,'diagnosis':None,'stored':False,'notice':NOTICE,'source':SOURCE}
