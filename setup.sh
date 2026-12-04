#!/usr/bin/env bash
# ===== Claude 초급 교재 뼈대 생성 =====
# 사용법: 프로젝트 폴더(claude-beginner-book)에 이 파일을 넣고  bash setup.sh

set -e

rm -f intro.qmd summary.qmd references.qmd references.bib

titles=(
"AI와 Claude 이해하기"
"가입, 요금제, 화면 둘러보기"
"첫 대화와 대화 관리"
"모델 선택과 사용량 한도"
"웹, 데스크톱, 모바일 앱"
"좋은 질문의 구조: 역할, 맥락, 작업, 형식"
"예시를 주는 질문"
"단계별 요청과 이어서 묻기"
"결과 검증과 틀린 답 대처"
"실습: 업무 메일과 보고서 초안"
"파일 업로드 기초"
"문서 요약과 비교"
"이미지와 표 읽기"
"엑셀, CSV 데이터 다루기 기초"
"실습: 회의록과 보고서 정리"
"웹 검색과 출처 확인"
"리서치 질문 설계"
"비교표와 정리표 만들기"
"사실 확인 습관"
"실습: 조사 브리핑 만들기"
"아티팩트 이해하기"
"문서 만들기 (Docs)"
"발표자료 만들기 (Slides)"
"표와 간단한 대시보드"
"실습: 제안서 패키지 만들기"
"지침(Instructions)과 응답 스타일"
"메모리 관리"
"프로젝트 만들기"
"프로젝트 지식과 지침 설계"
"실습: 내 업무 프로젝트 세팅"
"커넥터로 앱 연결하기"
"스킬 사용하기"
"작업 맡기기와 예약 작업"
"보안, 개인정보, 회사 규정"
"실습: 반복 업무 자동화 시나리오"
"현장 실무 1: 사무와 행정"
"현장 실무 2: 마케팅과 콘텐츠"
"현장 실무 3: 교육과 강의 준비"
"현장 실무 4: 나만의 활용 설계"
"최종 발표와 다음 단계"
)

mkdir -p lessons images
for i in $(seq 1 40); do
  n=$(printf "%02d" "$i")
  t="${titles[$((i-1))]}"
  mkdir -p "images/$n"
  cat > "lessons/$n.qmd" <<EOF
# ${n}차시. ${t}

::: {.callout-note}
## 학습 목표
-
:::

## 핵심 개념

## 따라하기

::: {.callout-tip}
## 화면 위치 (2026년 12월 기준)
메뉴 이름이나 위치는 업데이트로 바뀔 수 있습니다.
:::

1.

## 실습

## 질문과 답변

::: {.callout-tip collapse="true"}
## Q.
A.
:::

## 정리
EOF
done

cat > index.qmd <<'EOF'
# 시작하며 {.unnumbered}

이 교재는 Claude를 처음 사용하는 분을 위한 40시간 초급 과정 교재입니다.

::: {.callout-important}
## 기준일
이 교재의 화면과 메뉴 설명은 **2026년 12월** 기준입니다. Claude는 자주 업데이트되므로 실제 화면이 다를 수 있습니다.
:::

## 교재 사용법
- 각 차시는 학습 목표, 핵심 개념, 따라하기, 실습, 질문과 답변, 정리 순서로 되어 있습니다.
- **따라하기**는 강사와 함께 화면을 보며 진행합니다.
- **질문과 답변**은 제목을 누르면 펼쳐집니다.
EOF

cat > styles.css <<'EOF'
@import url("https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css");
body { font-family: "Pretendard", sans-serif; line-height: 1.75; word-break: keep-all; }
EOF

cat > _quarto.yml <<'EOF'
project:
  type: book

lang: ko

book:
  title: "Claude 현장 실무 활용 - 초급"
  subtitle: "40시간 과정 교재"
  author: "Jung"
  date: "2026-12"
  search: true
  chapters:
    - index.qmd
    - part: "1부. 시작하기"
      chapters: [lessons/01.qmd, lessons/02.qmd, lessons/03.qmd, lessons/04.qmd, lessons/05.qmd]
    - part: "2부. 프롬프트 기초"
      chapters: [lessons/06.qmd, lessons/07.qmd, lessons/08.qmd, lessons/09.qmd, lessons/10.qmd]
    - part: "3부. 파일과 자료"
      chapters: [lessons/11.qmd, lessons/12.qmd, lessons/13.qmd, lessons/14.qmd, lessons/15.qmd]
    - part: "4부. 웹 검색과 리서치"
      chapters: [lessons/16.qmd, lessons/17.qmd, lessons/18.qmd, lessons/19.qmd, lessons/20.qmd]
    - part: "5부. 결과물 만들기"
      chapters: [lessons/21.qmd, lessons/22.qmd, lessons/23.qmd, lessons/24.qmd, lessons/25.qmd]
    - part: "6부. 나에게 맞추기"
      chapters: [lessons/26.qmd, lessons/27.qmd, lessons/28.qmd, lessons/29.qmd, lessons/30.qmd]
    - part: "7부. 확장 기능 맛보기"
      chapters: [lessons/31.qmd, lessons/32.qmd, lessons/33.qmd, lessons/34.qmd, lessons/35.qmd]
    - part: "8부. 현장 실무 종합"
      chapters: [lessons/36.qmd, lessons/37.qmd, lessons/38.qmd, lessons/39.qmd, lessons/40.qmd]

format:
  html:
    theme: cosmo
    css: styles.css
    lightbox: true
    toc: true
    number-sections: false
EOF

echo "완료: lessons/ 40개, images/ 40개 폴더 생성"