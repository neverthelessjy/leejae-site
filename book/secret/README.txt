Secret 문법과 서술형 원고(weekNN/src.txt) 쓰는 법. 1주차만 옛 방식(build.py + data.py + verify.py)이다.

만들기: .\run.ps1 week02   → make.py(HTML) → render.ps1(PDF) → check.py(원본 대조·어구 검산·넘침). 제목 끝에 OK가 나와야 한다.
출력용: python print.py week02 [week03 ...]   → 완성본 secret.html에 print.css를 덧씌운 print.pdf. "완성본과 일치"가 나와야 한다.

@week 번호 | 주제 | 실력편(기본편은 비움)   @src 단원별 문항 출처(실력편)   @cover 표지 예문
@unit 제목 | 분류          @lead 한 줄 설명
@warm 지시문               먼저 풀어 보기(문항은 아래와 같음, 정답은 @warmans)
@key 열쇠 제목             @box 이름표 | 제목        (둘 다 아래 줄이 내용)
@blanks 답 ;; 답           @warmans 답 ;; 답
@test 배지 | 형식 | 적을 근거 | 지시문 | 조건
   형식: ox 밑줄 O/X, fo 틀린 곳 찾기(옳은 문장 섞임), fx 틀린 곳 찾기, jd O/X + 이유, wr 영작·전환·빈칸

내용 줄: 그냥 글 = 설명 / ". " 영어 예문 / "~ " 화살표 예문 / "| 칸 | 칸" 표(=로 시작하면 검정 칸)
문항 줄: "- " 문항, "! " 고난도 / "w " 어구 / "> " 답 쓰는 틀(___ 줄, | 줄바꿈) / "= " 정답 / ": " 근거 / "% " 해석
   문항 끝: {모의응용} 출처, " * 단어 뜻" 주석
표시: __밑줄__ **굵게** {1} 개념 빈칸. 화살표 예문 안에서는 [[주어|S]] ((수식어)) {1|V} {>1}(화살표가 나가는 빈칸)

3일 과제: python hw.py week01   → weekNN/hw.txt를 읽어 hw.pdf와 hwkey.pdf를 만든다. 제목 끝에 OK가 나와야 한다. 원고 문법은 src.txt와 같고 @unit 하나가 하루다.
   @test 형식: bl 개념 빈칸, be 짧은 빈칸(2단), pick [ ] 고르기, ox / fo / wr, para 밑줄 ⓐ~ⓔ 글(정답 여러 개는 ;; 로 나눔)

   실력편 과제: @week 끝에 "| 실력편"을 붙인다. @test 내신 기출 | ex 는 하루 3문항(6쪽 중 2쪽)이다. 문항 줄: "- " 발문(<u> 사용) / "n " 출처 / "p " 지문(<ⓐ|밑줄>) 또는 "w ⓐ | 문장"(여러 줄, __밑줄__) / "g " 각주( / 로 나눔) / "c " 선지(한 줄에 하나) / "k ⓐⓑⓒⓓⓔ" 판단 줄 / "> " 문장 쓰기 줄 / "= " 정답 / ": " 근거 / "% " 해석

클리닉 30문항: python clinic.py week01   → weekNN/clinic.txt를 읽어 clinic.pdf와 clinickey.pdf를 만든다. 제목 끝에 OK가 나와야 한다. 원고 문법은 hw.txt와 같고 @unit은 하나만 두며, "@area 단원 | 문항 번호들"로 1~30번을 단원에 나눈다(빠지거나 겹치면 멈춘다). @test 형식 jd(O/X + 이유)도 쓴다.

실력편 기출 주차: python exam.py week-adv01   → week-adv01/data.py(지문·문항·출처·정답·해석)를 읽어 exam.pdf를 만들고 검사한다. 제목 끝에 OK, "빠짐 0"이 나와야 한다. 추가 모양은 exam.css.

지문형 주차(실력편 6주차부터): @test 서술형 | rd. 모양은 read.css. @band 표지 띠 문구, @cue 구조 칸 이름(3개, | 로 나눔). @key가 없는 단원은 문항만 만든다.
   문항 줄: "- " 지시문 / "p " 지문 / "n " 출처 / "g " 각주( / 로 나눔) / "c " 조건(여러 줄) / "w " 보기(여러 줄) / "s " 요약문 | 문장(빈칸 ____(A)____) / "> " 답 틀 / "= " 정답 / ": " 근거 / "k " 구조 칸의 답 / "v " 어휘 / "% " 해석
   지문은 tpl.txt에 {{첫머리}}로 적고 python -X utf8 weekNN/fill.py로 원본 PDF에서 채운다.

통합본: python bind.py(기본편, bind/) · python bind.py adv(실력편, bind-adv/: book.pdf 책, answer.pdf 정답지, spread.pdf 표지 펼침) · python press.py 206 .11(실력편 인쇄용 표지, bind-adv/press.pdf) · python bleed.py(실력편 인쇄용 내지, bind-adv/inner.pdf)   → 드라이브의 주차 완성본과 대조해 "문제 0"이 나와야 한다.
