// 2027 겨울 대치에스 고2 구·독·해 (금) + 구·독·해 Hyper (일) 설명회 PPT
// 실행: node build.js  (pptxgenjs가 설치된 폴더의 node_modules를 NODE_PATH로 지정)
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "../..");
const LOGO_B = path.join(ROOT, "promo/assets/leejae-logo-bubble-black.png");
const LOGO_W = path.join(ROOT, "promo/assets/leejae-logo-bubble-white.png");
const DCS = path.join(ROOT, "DCS.jpeg");
const OUT = path.join(__dirname, "구독해-설명회-2027겨울.pptx");
const LOGO_RATIO = 999 / 1105;      // 말풍선 로고 가로/세로
const DCS_RATIO = 3.47;             // 대치에스 로고 가로/세로(대략)

const THEME = {
  name: "Gudokhae 2027",
  headFontFace: "Malgun Gothic",
  bodyFontFace: "Malgun Gothic",
  colors: {
    dk1: "1C1B19", lt1: "FFFFFF", dk2: "16181D", lt2: "F3EFE6",
    accent1: "D23A2A", accent2: "F2A93B", accent3: "6F6A60", accent4: "CFC8B8",
    accent5: "2B2E35", accent6: "E9E3D6", hlink: "D23A2A", folHlink: "6F6A60",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";               // 10 x 5.625
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "2027 겨울 고2 구·독·해 설명회";
pres.author = "이재영";
const C = pres.SchemeColor;
const INK = C.text1, PAPER = C.background2, NIGHT = C.text2, RED = C.accent1, AMBER = C.accent2,
      MUTED = C.accent3, RULE = C.accent4, SOFT = C.accent6, WHITE = C.background1;

// ---------- 레이아웃 ----------
const footer = (dark) => [
  { image: { path: dark ? LOGO_W : LOGO_B, x: 0.5, y: 5.08, h: 0.34, w: 0.34 * LOGO_RATIO } },
  { text: { text: "대치에스학원 × 이재,영어 · 2027 겨울방학 고2 구·독·해",
            options: { x: 0.92, y: 5.1, w: 6, h: 0.3, fontSize: 9, color: dark ? RULE : MUTED, margin: 0, valign: "middle" } } },
];
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: PAPER },
  objects: [
    ...footer(false),
    { placeholder: { options: { name: "kicker", type: "body", x: 0.5, y: 0.32, w: 9, h: 0.3, fontSize: 11, bold: true, color: RED, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.6, w: 9, h: 0.62, fontSize: 26, bold: true, color: INK, margin: 0, valign: "top", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 9.0, y: 5.1, w: 0.5, h: 0.3, fontSize: 9, color: MUTED, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: NIGHT },
  objects: [...footer(true)],
  slideNumber: { x: 9.0, y: 5.1, w: 0.5, h: 0.3, fontSize: 9, color: RULE, align: "right" },
});

const T = (slide, text, o) => slide.addText(text, Object.assign({ isTextBox: true, margin: 0 }, o));
const content = (section, kicker, title) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  return s;
};
const circleNum = (s, n, x, y, color, name) => {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: PAPER }, line: { color, width: 1.75 }, objectName: name + " 원" });
  T(s, String(n), { x, y, w: 0.42, h: 0.42, fontSize: 14, bold: true, color, align: "center", valign: "middle", objectName: name + " 번호" });
};

// ---------- 1. 표지 ----------
pres.addSection({ title: "표지" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "표지" });
  s.addImage({ path: LOGO_W, x: 0.5, y: 0.4, h: 0.62, w: 0.62 * LOGO_RATIO, objectName: "이재영어 로고" });
  T(s, "×", { x: 1.2, y: 0.48, w: 0.3, h: 0.45, fontSize: 16, color: RULE, align: "center", valign: "middle" });
  s.addImage({ path: DCS, x: 1.55, y: 0.53, h: 0.36, w: 0.36 * DCS_RATIO, objectName: "대치에스 로고" });
  T(s, "2027 겨울방학 정규 · 고2 · 이재영 T.", { x: 5, y: 0.5, w: 4.5, h: 0.4, fontSize: 12, bold: true, color: RULE, align: "right", valign: "middle" });

  T(s, "고2 겨울, 문장부터 다시 읽는다", { x: 0.5, y: 1.35, w: 6, h: 0.4, fontSize: 16, bold: true, color: AMBER });
  T(s, [
    { text: "구", options: { color: PAPER } }, { text: ".", options: { color: RED } },
    { text: "독", options: { color: PAPER } }, { text: ".", options: { color: AMBER } },
    { text: "해", options: { color: PAPER } },
  ], { x: 0.45, y: 1.75, w: 6.5, h: 1.65, fontSize: 110, bold: true, valign: "middle", objectName: "제목" });
  T(s, "구문과 독해의 해법 — 금요일반 · 일요일 Hyper반 설명회", { x: 0.5, y: 3.45, w: 8, h: 0.45, fontSize: 18, bold: true, color: PAPER });

  // 두 반 꼬리표
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 4.15, w: 2.75, h: 0.55, rectRadius: 0.08, fill: { color: RED }, line: { color: RED }, objectName: "금요일반 꼬리표" });
  T(s, "금 · 구·독·해", { x: 0.5, y: 4.15, w: 2.75, h: 0.55, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 3.45, y: 4.15, w: 2.75, h: 0.55, rectRadius: 0.08, fill: { color: AMBER }, line: { color: AMBER }, objectName: "일요일반 꼬리표" });
  T(s, "일 · 구·독·해 Hyper", { x: 3.45, y: 4.15, w: 2.75, h: 0.55, fontSize: 15, bold: true, color: NIGHT, align: "center", valign: "middle" });

  // 도장
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.35, y: 1.6, w: 2.0, h: 1.3, rectRadius: 0.1, fill: { color: NIGHT }, line: { color: RED, width: 2.5 }, rotate: -7, objectName: "도장" });
  T(s, [{ text: "WINTER", options: { fontSize: 11, breakLine: true } }, { text: "이제는", options: { breakLine: true } }, { text: "수능이다!" }],
    { x: 7.35, y: 1.6, w: 2.0, h: 1.3, fontSize: 20, bold: true, color: RED, align: "center", valign: "middle", rotate: -7 });
  s.addNotes("오늘은 대치에스학원 겨울방학 고2 정규 수업, 금요일 구·독·해와 일요일 구·독·해 Hyper 두 반을 함께 소개합니다. 두 반은 같은 구문 커리큘럼으로 진행하고, 독해 지문과 시간대가 다릅니다.");
}

// ---------- 2. 수업 개념 ----------
pres.addSection({ title: "수업 소개" });
{
  const s = content("수업 소개", "WHY 구·독·해", "문장을 정확히 읽어야 지문이 풀린다");
  const cols = [
    { h: "구문", sub: "문장 구조 분석", body: "주어 · 목적어 · 보어\n수식어 · 관계사 · 비교\n가정법 · 특수구문", fill: RED, tc: WHITE },
    { h: "독해", sub: "수능 유형별 독해", body: "대의파악 · 함축의미\n빈칸 · 순서 · 삽입\n요약문 · 어휘어법", fill: INK, tc: PAPER },
    { h: "해법", sub: "논리적 글읽기", body: "구문으로 읽고\n유형으로 풀고\n매주 Mini TEST로 확인", fill: WHITE, tc: INK },
  ];
  cols.forEach((c, i) => {
    const x = 0.5 + i * 3.1;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.55, w: 2.8, h: 3.1, fill: { color: c.fill }, line: { color: c.fill === WHITE ? RULE : c.fill, width: 1 }, objectName: c.h + " 칸" });
    T(s, c.h, { x: x + 0.3, y: 1.8, w: 2.2, h: 0.85, fontSize: 44, bold: true, color: c.fill === WHITE ? RED : c.tc });
    T(s, c.sub, { x: x + 0.3, y: 2.7, w: 2.2, h: 0.35, fontSize: 15, bold: true, color: c.tc });
    T(s, c.body, { x: x + 0.3, y: 3.2, w: 2.35, h: 1.2, fontSize: 13, color: c.tc, valign: "top", lineSpacingMultiple: 1.25 });
    if (i < 2) T(s, "→", { x: x + 2.8, y: 2.8, w: 0.3, h: 0.5, fontSize: 20, bold: true, color: MUTED, align: "center", valign: "middle" });
  });
  s.addNotes("강좌 이름 구·독·해는 구문과 독해의 해법입니다. 매 시간 문장 구조를 먼저 잡고, 그 구문을 수능 유형별 독해에 적용한 뒤, 논리적 글읽기로 문제를 푸는 순서로 갑니다.");
}

// ---------- 3. 수업 목표 ----------
{
  const s = content("수업 소개", "GOAL", "구·독·해가 목표로 하는 세 가지");
  const goals = [
    ["정확한 해석,\n적확한 독해", "문장 하나를 정확히 해석하고,\n지문 전체를 맞게 읽는다"],
    ["고난도 문장까지\n문장분석", "길고 복잡한 수능 문장도\n구조로 쪼개 읽는 연습"],
    ["논리적 글읽기로\n문제풀이", "감이 아니라 글의 논리를 따라\n정답을 고른다"],
  ];
  goals.forEach(([h, b], i) => {
    const x = 0.5 + i * 3.1;
    T(s, "0" + (i + 1), { x, y: 1.5, w: 2.8, h: 1.0, fontSize: 60, bold: true, color: RED, fontFace: "Georgia" });
    s.addShape(pres.shapes.LINE, { x, y: 2.6, w: 2.8, h: 0, line: { color: INK, width: 1.5 }, objectName: "목표 구분선 " + (i + 1) });
    T(s, h, { x, y: 2.75, w: 2.8, h: 0.9, fontSize: 18, bold: true, color: INK, valign: "top" });
    T(s, b, { x, y: 3.75, w: 3.0, h: 0.9, fontSize: 13, fit: "none", wrap: false, color: MUTED, valign: "top" });
  });
  s.addNotes("수업 목표는 세 가지입니다. 정확한 해석과 적확한 독해, 고난도 문장까지 문장분석, 그리고 논리적 글읽기를 통한 문제풀이입니다.");
}

// ---------- 4. 두 반 비교 ----------
pres.addSection({ title: "반 안내" });
{
  const s = content("반 안내", "TWO CLASSES", "구문은 같고, 베이스가 다른 두 반");
  const rows = [
    ["수업", "금 PM 5:00 – 8:00", "일 PM 7:00 – 10:00"],
    ["클리닉", "일요일 PM 4:00", "금요일 PM 4:00"],
    ["기간", "12/18 – 2/26 · 10회", "12/20 – 2/28 · 10회"],
    ["휴강", "1월 1일", "2월 7일"],
    ["베이스", "고2 베이스 · 고2 기출", "고3 베이스 · 고3 기출"],
    ["Mini TEST", "24·23년 고2 학평", "26·25년 고2 학평"],
  ];
  // 머리
  const X0 = 0.5, W0 = 1.5, W1 = 3.75;
  s.addShape(pres.shapes.RECTANGLE, { x: X0 + W0, y: 1.45, w: W1, h: 0.75, fill: { color: RED }, line: { color: RED }, objectName: "금요일반 머리" });
  T(s, [{ text: "금요일 ", options: { fontSize: 13 } }, { text: "구·독·해", options: { fontSize: 20 } }], { x: X0 + W0 + 0.25, y: 1.45, w: W1 - 0.5, h: 0.5, bold: true, color: WHITE, valign: "middle" });
  T(s, "“Winter. 이제는 수능이다!”", { x: X0 + W0 + 0.25, y: 1.88, w: W1 - 0.5, h: 0.28, fontSize: 11, color: WHITE });
  s.addShape(pres.shapes.RECTANGLE, { x: X0 + W0 + W1, y: 1.45, w: W1, h: 0.75, fill: { color: NIGHT }, line: { color: NIGHT }, objectName: "일요일반 머리" });
  T(s, [{ text: "일요일 ", options: { fontSize: 13 } }, { text: "구·독·해 ", options: { fontSize: 20 } }, { text: "Hyper", options: { fontSize: 20, italic: true, color: AMBER, fontFace: "Georgia" } }], { x: X0 + W0 + W1 + 0.25, y: 1.45, w: W1 - 0.5, h: 0.5, bold: true, color: PAPER, valign: "middle" });
  T(s, "“당연히! 수능도!”", { x: X0 + W0 + W1 + 0.25, y: 1.88, w: W1 - 0.5, h: 0.28, fontSize: 11, color: AMBER });
  rows.forEach((r, i) => {
    const y = 2.28 + i * 0.44;
    const hi = r[0] === "베이스";
    if (hi) s.addShape(pres.shapes.RECTANGLE, { x: X0, y, w: W0 + 2 * W1, h: 0.44, fill: { color: SOFT }, line: { color: SOFT }, objectName: "독해 지문 강조" });
    T(s, r[0], { x: X0 + 0.1, y, w: W0 - 0.1, h: 0.44, fontSize: 12, bold: true, color: MUTED, valign: "middle" });
    T(s, r[1], { x: X0 + W0 + 0.25, y, w: W1 - 0.3, h: 0.44, fontSize: 14, bold: hi, color: hi ? RED : INK, valign: "middle" });
    T(s, r[2], { x: X0 + W0 + W1 + 0.25, y, w: W1 - 0.3, h: 0.44, fontSize: 14, bold: hi, color: INK, valign: "middle" });
    s.addShape(pres.shapes.LINE, { x: X0, y: y + 0.44, w: W0 + 2 * W1, h: 0, line: { color: RULE, width: 0.75, dashType: "dash" }, objectName: "행 구분선 " + (i + 1) });
  });
  s.addNotes("두 반은 구문 커리큘럼과 수업 구성이 같습니다. 가장 큰 차이는 베이스입니다. 금요일반은 고2 베이스, 일요일 Hyper반은 고3 베이스입니다. 클리닉은 서로 다른 요일에 있어 결석 보충에도 활용할 수 있습니다.");
}

// ---------- 5. 커리큘럼 ----------
pres.addSection({ title: "커리큘럼" });
{
  const s = content("커리큘럼", "CURRICULUM", "10회 커리큘럼 — 구문 먼저, 독해 뒤");
  const data = [
    ["01", "12/18", "12/20", "해석쓰기 방법", "Orientation"],
    ["02", "12/25", "12/27", "주어의 이해", "대의파악 1"],
    ["03", "1/08", "1/03", "목적어의 이해", "대의파악 2"],
    ["04", "1/15", "1/10", "보어의 이해", "함축의미추론"],
    ["05", "1/22", "1/17", "수식어의 이해", "빈칸추론 1"],
    ["06", "1/29", "1/24", "관계사의 이해", "빈칸추론 2"],
    ["07", "2/05", "1/31", "비교의 이해", "단락순서"],
    ["08", "2/12", "2/14", "가정법의 이해", "문장삽입"],
    ["09", "2/19", "2/21", "특수구문", "요약문완성"],
    ["10", "2/26", "2/28", "26학년도 수능", "어휘·어법"],
  ];
  const CW = 1.68, CH = 1.62, GAP = 0.15;
  data.forEach((r, i) => {
    const x = 0.5 + (i % 5) * (CW + GAP), y = 1.42 + Math.floor(i / 5) * (CH + 0.18);
    const last = i === 9;
    const bg = last ? INK : WHITE, fg = last ? PAPER : INK, sub = last ? RULE : MUTED, gc = last ? AMBER : RED;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: CW, h: CH, fill: { color: bg }, line: { color: last ? INK : RULE, width: 0.75 }, objectName: r[0] + "회 카드" });
    T(s, r[0], { x: x + 0.14, y: y + 0.1, w: 0.8, h: 0.45, fontSize: 24, bold: true, color: last ? AMBER : INK, fontFace: "Georgia", valign: "middle" });
    T(s, [{ text: "금 " + r[1], options: { breakLine: true } }, { text: "일 " + r[2] }],
      { x: x + 0.8, y: y + 0.1, w: CW - 0.94, h: 0.45, fontSize: 10, color: sub, align: "right", valign: "middle" });
    s.addShape(pres.shapes.LINE, { x: x + 0.14, y: y + 0.63, w: CW - 0.28, h: 0, line: { color: last ? sub : RULE, width: 0.75, dashType: "dash" }, objectName: r[0] + "회 구분선" });
    T(s, last ? "실전" : "구문", { x: x + 0.14, y: y + 0.7, w: 1, h: 0.2, fontSize: 10, bold: true, color: sub });
    T(s, r[3], { x: x + 0.14, y: y + 0.9, w: CW - 0.2, h: 0.28, fontSize: 13, bold: true, color: gc, valign: "middle" });
    T(s, "독해", { x: x + 0.14, y: y + 1.17, w: 1, h: 0.2, fontSize: 10, bold: true, color: sub });
    T(s, r[4], { x: x + 0.14, y: y + 1.37, w: CW - 0.2, h: 0.18, fontSize: 13, bold: true, color: fg, valign: "middle" });
  });
  s.addNotes("열 번의 수업은 구문 한 단원과 수능 독해 유형 하나를 짝지어 진행합니다. 카드마다 금요일반과 일요일반 날짜를 함께 적었습니다. 마지막 10회는 어휘·어법과 26학년도 수능으로 실전 점검을 합니다.");
}

// ---------- 6. 고2 베이스 vs 고3 베이스 ----------
{
  const s = content("커리큘럼", "BASE", "금요일은 고2 베이스, 일요일은 고3 베이스");
  const panel = (x, o) => {
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.42, w: 4.4, h: 2.85, fill: { color: o.fill }, line: { color: o.fill }, objectName: o.name + " 판" });
    T(s, o.cls, { x: x + 0.35, y: 1.6, w: 3.7, h: 0.35, fontSize: 14, bold: true, color: o.sub });
    T(s, [{ text: o.big, options: { fontSize: 60, bold: true, color: o.bigc } }, { text: "  BASE", options: { fontSize: 20, bold: true, color: o.fg, fontFace: "Georgia" } }],
      { x: x + 0.3, y: 1.95, w: 3.9, h: 1.0, valign: "middle" });
    o.rows.forEach(([k, v], j) => {
      const y = 3.05 + j * 0.38;
      s.addShape(pres.shapes.LINE, { x: x + 0.35, y, w: 3.7, h: 0, line: { color: o.sub, width: 0.75, dashType: "dash" }, objectName: o.name + " 줄 " + (j + 1) });
      T(s, k, { x: x + 0.35, y, w: 1.15, h: 0.38, fontSize: 11, bold: true, color: o.sub, valign: "middle" });
      T(s, v, { x: x + 1.5, y, w: 2.6, h: 0.38, fontSize: 14, bold: true, color: o.fg, valign: "middle" });
    });
  };
  panel(0.5, { name: "금요일반", fill: RED, cls: "금요일 구·독·해", big: "고2", bigc: WHITE, fg: WHITE, sub: SOFT,
    rows: [["독해 지문", "25·26년 고2 기출"], ["Mini TEST", "24·23년 고2 학평"], ["수업", "금 5–8시 · 클리닉 일 4시"]] });
  panel(5.1, { name: "일요일반", fill: NIGHT, cls: "일요일 구·독·해 Hyper", big: "고3", bigc: AMBER, fg: PAPER, sub: RULE,
    rows: [["독해 지문", "25·26년 고3 기출"], ["Mini TEST", "26·25년 고2 학평"], ["수업", "일 7–10시 · 클리닉 금 4시"]] });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 4.42, w: 9, h: 0.45, fill: { color: SOFT }, line: { color: SOFT }, objectName: "공통 안내" });
  T(s, [{ text: "두 반 공통   ", options: { bold: true, color: RED } }, { text: "구문 커리큘럼 10회 · 해커스 보카 심화 · 10회차 26학년도 수능", options: { color: INK } }],
    { x: 0.75, y: 4.42, w: 8.6, h: 0.45, fontSize: 13, valign: "middle" });
  s.addNotes("두 반의 가장 큰 차이는 베이스입니다. 금요일반은 고2 베이스로 25·26년 고2 기출 지문을 읽고, 일요일 Hyper반은 고3 베이스로 25·26년 고3 기출 지문을 읽습니다. 구문 커리큘럼, 단어 교재, 마지막 회차 수능 점검은 두 반이 같습니다.");
}

// ---------- 7. 관리 프로그램 ----------
pres.addSection({ title: "관리" });
{
  const s = content("관리", "CARE", "매주 돌아가는 관리 프로그램");
  const items = [
    ["매주 Mini TEST", "학평 기출로 실전 감각을 유지하고, 결과로 성취도를 분석합니다"],
    ["매주 해석쓰기 과제", "수업에서 배운 구문으로 직접 해석을 써 보며 정확도를 높입니다"],
    ["매 시간 단어시험", "해커스 보카 심화 진도에 맞춰 매 수업 단어를 확인합니다"],
    ["24시간 질의응답", "반별 단톡방과 개별 톡방으로 언제든 질문할 수 있습니다"],
  ];
  items.forEach(([h, b], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.5 + col * 4.6, y = 1.5 + row * 1.45;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 4.4, h: 1.25, fill: { color: WHITE }, line: { color: RULE, width: 0.75 }, objectName: h + " 카드" });
    circleNum(s, i + 1, x + 0.25, y + 0.25, RED, h);
    T(s, h, { x: x + 0.85, y: y + 0.22, w: 3.4, h: 0.45, fontSize: 17, bold: true, color: INK, valign: "middle" });
    T(s, b, { x: x + 0.85, y: y + 0.65, w: 3.35, h: 0.5, fontSize: 12, color: MUTED, valign: "top" });
  });
  T(s, "+ 클리닉 : 금요일반은 일요일 PM 4:00, 일요일반은 금요일 PM 4:00", { x: 0.5, y: 4.45, w: 9, h: 0.4, fontSize: 13, bold: true, color: RED, valign: "middle" });
  s.addNotes("관리는 네 가지입니다. 매주 Mini TEST로 성취도를 분석하고, 매주 해석쓰기 과제와 매 시간 단어시험을 봅니다. 반별 단톡방과 개별 톡방으로 24시간 질문을 받습니다. 여기에 반마다 클리닉 시간이 따로 있습니다.");
}

// ---------- 8. 교재와 이후 ----------
{
  const s = content("관리", "BOOKS & NEXT", "교재, 그리고 종강 후");
  s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 1.5, w: 4.4, h: 3.2, fill: { color: INK }, line: { color: INK }, objectName: "교재 카드" });
  T(s, "교재", { x: 0.85, y: 1.75, w: 3.7, h: 0.4, fontSize: 13, bold: true, color: AMBER });
  T(s, [
    { text: "독해 자체교재", options: { fontSize: 22, bold: true, breakLine: true } },
    { text: "금 · 25·26년 고2 기출  /  일 · 25·26년 고3 기출", options: { fontSize: 12, color: RULE, breakLine: true } },
    { text: " ", options: { fontSize: 10, breakLine: true } },
    { text: "해커스 보카 심화", options: { fontSize: 22, bold: true, breakLine: true } },
    { text: "매 시간 단어 TEST", options: { fontSize: 12, color: RULE } },
  ], { x: 0.85, y: 2.2, w: 3.8, h: 2.3, color: PAPER, valign: "top" });

  T(s, "2월 말 종강", { x: 5.4, y: 1.7, w: 4.1, h: 0.45, fontSize: 16, bold: true, color: MUTED });
  T(s, "↓", { x: 5.4, y: 2.15, w: 0.6, h: 0.5, fontSize: 24, bold: true, color: RED });
  T(s, "3월 중간고사\n내신대비로 연결", { x: 5.4, y: 2.7, w: 4.1, h: 1.2, fontSize: 28, bold: true, color: INK, valign: "top" });
  T(s, "겨울 동안 다진 구문·독해를 바로 고2 1학기 내신으로 이어갑니다.", { x: 5.4, y: 3.95, w: 4.1, h: 0.7, fontSize: 13, color: MUTED, valign: "top" });
  s.addNotes("교재는 독해 자체교재와 해커스 보카 심화입니다. 자체교재 지문은 금요일반 고2 기출, 일요일반 고3 기출입니다. 종강 후에는 3월 중간고사 내신대비로 바로 이어집니다.");
}

// ---------- 9. 마무리 ----------
pres.addSection({ title: "문의" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "문의" });
  T(s, "상담 및 등록 문의", { x: 0.5, y: 0.6, w: 9, h: 0.7, fontSize: 32, bold: true, color: PAPER });
  T(s, "금요일반 12/18(금) 개강  ·  일요일 Hyper반 12/20(일) 개강", { x: 0.5, y: 1.35, w: 9, h: 0.4, fontSize: 15, bold: true, color: AMBER });
  const phone = (x, label, num, name) => {
    s.addShape(pres.shapes.RECTANGLE, { x, y: 2.15, w: 4.3, h: 1.75, fill: { color: C.accent5 }, line: { color: C.accent5 }, objectName: name });
    T(s, label, { x: x + 0.35, y: 2.4, w: 3.6, h: 0.4, fontSize: 14, bold: true, color: RULE });
    T(s, num, { x: x + 0.35, y: 2.85, w: 3.7, h: 0.75, fontSize: 32, bold: true, color: PAPER });
  };
  phone(0.5, "이재,영어", "010.3475.0519", "이재영어 연락처");
  phone(5.2, "대치에스학원", "02.2244.8878", "대치에스 연락처");
  T(s, "구문과 독해의 해법, 이번 겨울 구·독·해에서.", { x: 0.5, y: 4.25, w: 9, h: 0.45, fontSize: 15, color: RULE });
  s.addNotes("상담과 등록은 이재,영어 010.3475.0519 또는 대치에스학원 02.2244.8878로 문의해 주세요. 감사합니다.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})();
