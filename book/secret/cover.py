# 실력편 표지 안쪽 두 면·뒤표지 이름표·속표지. bind.py adv가 불러 쓴다. 그림은 앞표지의 봉투(남색 덮개와 주머니)를 잇는다.
from qr import svg as qr
A = "../../../promo/assets"
CSS = """
.k{padding:0;background:#1f3f66;color:#172f4e;font-family:"Nanum Myeongjo",serif}
.k .pk{position:absolute;left:0;top:0;width:210mm;height:297mm}
.k .logo{position:absolute;right:19mm;bottom:19mm;width:18.5mm}
.k .d{position:absolute;left:18mm;width:174mm;background:#f3f5f2;border-top:.25mm solid #172f4e}
.k .d .t{position:absolute;bottom:100%;width:19.5mm;height:8mm;background:#f3f5f2;border:.25mm solid #172f4e;border-bottom:0;border-radius:1.6mm 1.6mm 0 0;margin-bottom:-.3mm;font:800 10.5pt/8mm "Nanum Myeongjo";text-align:center;color:#c8142f}
.k .d .h{position:absolute;left:7mm;right:7mm;top:3.3mm;display:flex;align-items:baseline;font:800 15.5pt/1.2 "Nanum Myeongjo"}
.k .d .h i{margin-left:auto;font:700 9.5pt/1 "Nanum Myeongjo";color:#4b5f78}
.k .sh{position:absolute;left:24mm;width:162mm;top:22mm;height:215mm;background:#f3f5f2;border:.25mm solid #172f4e}
.k .ab{color:#172f4e;position:absolute;left:38mm;width:134mm;top:36mm;height:154mm;display:flex;flex-direction:column;word-break:keep-all}
.k .ab h1{color:#172f4e;font:800 27pt/1.1 "Nanum Myeongjo"}.k .ab .r{font:700 11.5pt/1 "Nanum Myeongjo";color:#c8142f;margin:4mm 0 5.5mm}
.k .ab p{font:400 11.2pt/1.85 "Nanum Myeongjo";color:#1b2430;margin-bottom:3.2mm;text-wrap:pretty}
.k .q{display:flex;justify-content:space-between;margin-top:auto;border-top:.4mm solid #172f4e;padding-top:5mm;text-align:center}
.k .q div{width:38mm;font:800 10pt/1 "Nanum Myeongjo"}.k .q svg{display:block;width:25mm;height:25mm;margin:0 auto 2.5mm}.k .q i{display:block;font:400 7.6pt/1.3 "Nanum Myeongjo";margin-top:1.6mm;white-space:nowrap}
.k .in{margin-top:5mm;border-bottom:.4mm solid #172f4e}.k .in div{display:flex;border-top:.15mm solid #9fb0c4;height:7.6mm;align-items:center;font:400 9.6pt/1 "Nanum Myeongjo"}.k .in b{width:24mm;font-weight:800}
.lb{position:absolute;left:19mm;top:222mm;width:104mm;height:54mm;background:#f3f5f2;border-radius:1.2mm;padding:4mm 7mm;display:flex;flex-direction:column;color:#172f4e}
.lb div{flex:1;display:flex;align-items:flex-end;border-bottom:.2mm solid #8ea0b5;padding-bottom:1.8mm;font:800 10pt/1 "Nanum Myeongjo"}.lb div:last-child{border:0}
.lb div b{width:50%}
"""
LOGO = f'<img class="logo" src="{A}/leejae-logo-bubble-black.png">'
# 주머니 입구: 앞표지 덮개와 같은 자리(570 → 611)에서 가운데가 낮아진다
PK = '<svg class="pk" viewBox="0 0 595.5 842.25" preserveAspectRatio="none"><path d="M0 570L37.5 611.25H558L595.5 570V842.25H0Z" fill="#172f4e"/><path d="M0 570L37.5 611.25H558L595.5 570" fill="none" stroke="#0b1a2e" stroke-width="2.25"/></svg>'
def inside(C):
    s = ""
    for i, c in enumerate(C):
        u = c["us"]
        s += f'<div class="d" style="top:{31 + i * 22.2:.1f}mm;height:{199 - i * 22.2:.1f}mm"><div class="t" style="left:{i * 22:.1f}mm">{c["w"]}장</div><div class="h">{c["topic"]}<i>단원 {u[0]["no"]:02d}–{u[-1]["no"]:02d}</i></div></div>'
    return f'<section class="pg k">{s}{PK}{LOGO}</section>'
G = ["가르치는 일을 하면서 가장 중요하게 여기는 것은 진정성입니다.", "성적은 기술만으로 오르지 않습니다. 아이들이 왜 틀렸는지, 어디서 막히는지, 무엇을 두려워하는지 — 그것을 함께 들여다보는 과정이 먼저입니다. 저는 학생들과 같은 방향을 바라보며 동행하는 강사가 되고 싶습니다.", "수능 영어는 언어가 아니라 구조입니다. 문장이 왜 그렇게 읽히는지를 이해하는 순간, 1등급은 더 이상 막연한 목표가 아니게 됩니다. 그 순간을 함께 만들어가겠습니다."]  # 홈페이지 소개 글 그대로
Q = [("홈페이지", "https://www.real-englishjy.co.kr", "www.real-englishjy.co.kr"), ("유튜브", "https://www.youtube.com/@neverthelessJY", "@neverthelessJY"), ("카카오톡 상담", "https://open.kakao.com/o/gq8jGyvi", "오픈채팅")]
I = [("주소", "서울시 강남구 대치동 912-5 1층"), ("지하철", "분당선 한티역 · 2호선 선릉역 인근"), ("전화", "010.3475.0519")]
def about():
    return ('<section class="pg k"><div class="sh"></div><div class="ab"><h1>이재, 영어</h1><div class="r">대표 이재영</div>' + "".join(f"<p>{g}</p>" for g in G)
        + '<div class="q">' + "".join(f"<div>{qr(u)}{t}<i>{d}</i></div>" for t, u, d in Q) + '</div><div class="in">' + "".join(f"<div><b>{a}</b>{b}</div>" for a, b in I) + f"</div></div>{PK}{LOGO}</section>")
LABEL = '<div class="lb"><div>이름</div><div>학교</div><div><b>시작한 날</b>마친 날</div></div>'
