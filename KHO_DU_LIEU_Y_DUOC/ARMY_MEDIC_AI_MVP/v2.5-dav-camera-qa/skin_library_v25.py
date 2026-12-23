"""Structured, unranked educational retrieval, never differential diagnosis."""
FLAGS={'airway':'Khó thở hoặc sưng môi/lưỡi/họng','mucosa':'Phỏng rộp/bong da hoặc loét niêm mạc diện rộng','eye':'Đau mắt hoặc thay đổi thị lực','systemic':'Lan nhanh kèm tình trạng toàn thân xấu','consciousness':'Thay đổi ý thức'}
TAGS={'itch':'Ngứa','scale':'Vảy','blister':'Mụn nước/phỏng','papule':'Nốt nổi','pigment':'Đổi màu','pain':'Đau','swelling':'Sưng','fever':'Sốt','face':'Vùng mặt','exposure':'Có phơi nhiễm','sensory':'Giảm cảm giác'}
MAP={'REF-SCABIES':['itch','papule','exposure'],'REF-TINEA':['scale','itch'],'REF-PEDIS':['scale','itch'],'REF-CRURIS':['scale','itch'],'REF-IMPETIGO':['blister','papule'],'REF-CELLULITIS':['swelling','pain','fever'],'REF-ZOSTER':['blister','pain'],'REF-CONTACT':['itch','blister','exposure'],'REF-ECZEMA':['itch','scale'],'REF-PSORIASIS':['scale'],'REF-HEATRASH':['papule','itch','exposure'],'REF-VERSICOLOR':['scale','pigment','itch'],'REF-MPOX':['blister','pain','itch','fever','exposure'],'REF-INSECT':['swelling','itch','papule','pain','exposure'],'REF-HIVES':['itch','swelling','papule'],'REF-HSV':['blister','pain'],'REF-ROSEA':['scale','itch'],'REF-BOILS':['papule','pain','swelling','fever'],'REF-SJS':['blister','pain','fever'],'REF-LEPROSY':['pigment','sensory'],'REF-ROSACEA':['face','papule']}
NOTICE='Tra cứu tài liệu theo dấu hiệu người dùng tự chọn; không xếp hạng khả năng mắc bệnh, không chẩn đoán, không xác nhận an toàn. Chỉ DEMO; không nhập thông tin cá nhân.'
SOURCES=['https://www.nhs.uk/conditions/hives/','https://www.nhs.uk/conditions/stevens-johnson-syndrome/','https://www.nhs.uk/conditions/rosacea/','https://www.who.int/publications/i/item/basic-emergency-care-approach-to-the-acutely-ill-and-injured']
def meta():return {'flags':FLAGS,'tags':TAGS,'notice':NOTICE,'sources':SOURCES,'clinical_ai':'BLOCKED_UNVALIDATED'}
def review(c,d):
 if type(d)!=dict or set(d)!={'flags','tags'}:raise ValueError('Chỉ nhận bảng kiểm và thẻ dấu hiệu DEMO')
 f,t=d['flags'],d['tags']
 if type(f)!=dict or set(f)!=set(FLAGS) or any(type(x)!=str or x not in ('yes','no','unknown') for x in f.values()):raise ValueError('Điền đủ dấu hiệu')
 if type(t)!=list or len(t)>len(TAGS) or any(type(x)!=str or x not in TAGS for x in t) or len(set(t))!=len(t):raise ValueError('Thẻ dấu hiệu không hợp lệ')
 urgent=[k for k,v in f.items() if v=='yes'];missing=[k for k,v in f.items() if v=='unknown']
 # No retrieval on urgent: warning takes precedence over distracting library results.
 ids=[] if urgent else sorted(k for k,v in MAP.items() if set(v)&set(t))
 cards=[dict(r) for r in c.execute('SELECT * FROM ref_cards WHERE id IN ('+','.join('?' for _ in ids)+') ORDER BY title',ids)] if ids else []
 return {**meta(),'level':'urgent_review' if urgent else 'incomplete' if missing else 'human_review_required','urgent':urgent,'missing':missing,'cards':cards,'diagnosis':None,'stored':False,'clinical_clearance':False}
