"""09차시 실습 파일 3개를 원고 내용으로 '사진·스캔처럼' 만듭니다.

사용법 (교재 폴더에서):  python tools/make_lesson09_files.py

- sample-table.jpg        : 읍면별 접수 집계표 사진 (바람면 생활 영어 칸이 흐림)
- sample-table-2.jpg      : 비품 점검표 사진 (합친 칸, 약 12도 기울어짐)
- sample-scan-notice.pdf  : 스캔 공문 (도장이 시행 번호 뒤 두 자리를 가림, 글자 선택 안 됨)

손글씨 메모(sample-memo.jpg)는 만들지 않습니다. 강사가 직접 써서 찍습니다.
컴퓨터로 만든 사진이라 진짜 사진보다 깨끗합니다. 개강 전 Claude에 올려 보고
함정(흐린 칸, 도장)이 약하면 진짜 종이 사진으로 바꿉니다.

필요한 것: Pillow, Chrome 또는 Edge
"""

import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
A09 = ROOT / "assets" / "09"
random.seed(9)

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

BASE_CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; background: #fff; }
body { font-family: 'Malgun Gothic', '맑은 고딕', sans-serif; color: #1a1a1a; }
table { border-collapse: collapse; }
th, td { border: 1.5px solid #333; }
"""


def browser():
    for b in BROWSERS:
        if Path(b).exists():
            return b
    sys.exit("Chrome 또는 Edge를 찾지 못했습니다.")


def shoot(html, width, height, scale=2):
    """HTML을 그림으로 찍어 PIL 이미지로 돌려줍니다."""
    with tempfile.TemporaryDirectory() as tmp:
        src, png = Path(tmp) / "p.html", Path(tmp) / "p.png"
        src.write_text(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>{html}</body></html>', encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--force-device-scale-factor={scale}", f"--window-size={width},{height}",
                        f"--screenshot={png}", src.as_uri()], check=True, capture_output=True, timeout=120)
        return Image.open(png).convert("RGB")


# ---------- 사진 효과 ----------

def paper_tone(img, tint=(250, 247, 238), noise=10):
    """흰 종이를 살짝 누런 종이로, 고르지 않은 조명과 잡티를 더합니다."""
    w, h = img.size
    paper = Image.new("RGB", (w, h), tint)
    img = ImageChops.multiply(img, paper)
    # 한쪽이 조금 어두운 조명
    shade = Image.linear_gradient("L").transpose(Image.ROTATE_90).resize((w, h))
    shade = shade.point(lambda v: 255 - v // 14)
    img = ImageChops.multiply(img, Image.merge("RGB", [shade] * 3))
    # 잡티
    grain = Image.effect_noise((w, h), noise).convert("RGB")
    img = ImageChops.blend(img, ImageChops.multiply(img, ImageChops.invert(ImageChops.invert(grain))), 0.08)
    return img


def place_on_desk(img, angle, desk=(118, 96, 76), margin=0.10):
    """종이를 책상 위에 비스듬히 놓고 그림자를 더한 사진처럼 만듭니다."""
    w, h = img.size
    pad = int(max(w, h) * margin)
    canvas_w, canvas_h = w + pad * 2, h + pad * 2
    desk_img = Image.new("RGB", (canvas_w * 2, canvas_h * 2), desk)
    desk_img = ImageChops.multiply(desk_img, Image.effect_noise(desk_img.size, 18).convert("RGB").point(lambda v: 200 + v // 5))

    rgba = img.convert("RGBA")
    shadow = Image.new("RGBA", rgba.size, (0, 0, 0, 110))
    rot = rgba.rotate(angle, expand=True, resample=Image.BICUBIC)
    rot_shadow = shadow.rotate(angle, expand=True, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))

    out = desk_img.resize((rot.width + pad * 2, rot.height + pad * 2))
    out.paste(rot_shadow, (pad + 10, pad + 14), rot_shadow)
    out.paste(rot, (pad, pad), rot)
    return out


def camera(img, blur=0.7, quality=84):
    img = img.filter(ImageFilter.GaussianBlur(blur))
    img = ImageEnhance.Contrast(img).enhance(0.93)
    img = ImageEnhance.Brightness(img).enhance(0.97)
    return img, quality


# ---------- 1. 읍면별 접수 집계표 ----------

TABLE1 = [
    ["읍면", "스마트폰 교실", "건강 체조", "생활 영어", "서예", "합계"],
    ["한빛읍", "18", "27", "13", "8", "66"],
    ["솔내면", "12", "21", "7", "11", "51"],
    ["들꽃면", "9", "17", "4", "6", "36"],
    ["바람면", "14", "23", "SMUDGE", "7", "52"],
    ["별빛면", "7", "18", "3", "5", "33"],
    ["노을면", "11", "16", "6", "9", "42"],
    ["합계", "71", "122", "41", "46", "280"],
]


def make_table1():
    # 원고의 가로·세로 합계 검산 (바람면 생활 영어 = 8)
    rows = [[int(x) if x.isdigit() else 8 for x in r[1:]] for r in TABLE1[1:-1]]
    assert all(sum(r[:4]) == r[4] for r in rows)
    assert [sum(c) for c in zip(*rows)] == [int(x) for x in TABLE1[-1][1:]]

    cells = []
    for i, r in enumerate(TABLE1):
        tds = []
        for j, v in enumerate(r):
            tag = "th" if i == 0 else "td"
            style = "font-weight:bold;" if i == len(TABLE1) - 1 else ""
            if v == "SMUDGE":
                # 연필로 쓴 8을 손가락으로 문지른 자국: 읽을 수 없을 만큼 흐리게
                v = ('<span style="position:relative;display:inline-block;width:40px;height:30px;">'
                     '<span style="position:absolute;left:8px;top:-6px;font:italic 30px Georgia;color:#777;filter:blur(5px);">8</span>'
                     '<span style="position:absolute;left:-6px;top:2px;width:56px;height:20px;border-radius:50%;'
                     'background:rgba(120,120,120,.45);filter:blur(7px);transform:rotate(-14deg);"></span></span>')
            align = "center" if i == 0 or j == 0 else "right"
            tds.append(f'<{tag} style="padding:9px 16px;text-align:{align};{style}">{v}</{tag}>')
        bg = ' style="background:#f0f0f0"' if i == 0 else ""
        cells.append(f"<tr{bg}>{''.join(tds)}</tr>")
    html = f"""
    <div style="width:780px;padding:46px 52px;font-size:17px;">
      <div style="font-size:23px;font-weight:bold;text-align:center;margin-bottom:10px;">2027년 1월 겨울 평생학습 프로그램 접수 집계표</div>
      <div style="text-align:center;margin-bottom:18px;">A군 평생학습센터 / 집계일: 2026. 12. 3.</div>
      <div style="text-align:right;margin-bottom:6px;">(단위: 명)</div>
      <table style="width:100%;font-size:17px;">{''.join(cells)}</table>
      <div style="margin-top:16px;font-size:15px;">※ 읍면 제출 집계표를 모은 것임. 문의: 평생학습센터 000-000-0000</div>
    </div>"""
    img = shoot(html, 780, 640)
    img = paper_tone(img)
    img = place_on_desk(img, angle=2.5, margin=0.06)
    img, q = camera(img)
    img.save(A09 / "sample-table.jpg", quality=q)
    print("만듦: sample-table.jpg")


# ---------- 2. 비품 점검표 (합친 칸) ----------

TABLE2 = [  # (구분, 합칠 줄 수 또는 0), 품목, 보유, 고장, 비고
    ("영상 장비", 3, "빔프로젝터", 1, 0, ""),
    ("", 0, "스크린", 1, 1, "줄 끊어짐"),
    ("", 0, "마이크", 3, 1, "무선 1대"),
    ("가구", 2, "책상", 15, 2, "다리 흔들림"),
    ("", 0, "의자", 30, 3, ""),
    ("기타", 2, "화이트보드", 2, 0, ""),
    ("", 0, "멀티탭", 8, 1, "교체 필요"),
]


def make_table2():
    assert sum(r[3] for r in TABLE2) == 60 and sum(r[4] for r in TABLE2) == 8
    pad = "padding:9px 14px;"
    rows = ['<tr style="background:#f0f0f0">' + "".join(
        f'<th style="{pad}">{h}</th>' for h in ["구분", "품목", "보유 (개)", "고장 (개)", "비고"]) + "</tr>"]
    for g, span, item, have, broken, note in TABLE2:
        first = f'<td rowspan="{span}" style="{pad}text-align:center;">{g}</td>' if span else ""
        rows.append(f'<tr>{first}<td style="{pad}">{item}</td><td style="{pad}text-align:right;">{have}</td>'
                    f'<td style="{pad}text-align:right;">{broken}</td><td style="{pad}">{note}</td></tr>')
    rows.append(f'<tr style="font-weight:bold;"><td style="{pad}text-align:center;">합계</td><td style="{pad}"></td>'
                f'<td style="{pad}text-align:right;">60</td><td style="{pad}text-align:right;">8</td><td style="{pad}"></td></tr>')
    html = f"""
    <div style="width:720px;padding:46px 50px;font-size:17px;">
      <div style="font-size:23px;font-weight:bold;text-align:center;margin-bottom:12px;">별빛면 복지회관 교육장 비품 점검표</div>
      <div style="margin-bottom:14px;">점검일: 2026. 11. 30. / 점검: 평생학습센터</div>
      <table style="width:100%;font-size:17px;">{''.join(rows)}</table>
    </div>"""
    img = shoot(html, 720, 620)
    img = paper_tone(img)
    img = place_on_desk(img, angle=-12, margin=0.05)
    img, q = camera(img, blur=0.8)
    img.save(A09 / "sample-table-2.jpg", quality=q)
    print("만듦: sample-table-2.jpg")


# ---------- 3. 스캔 공문 ----------

def make_scan_notice():
    stamp = """
      <div style="position:absolute;left:470px;top:-34px;width:118px;height:118px;border-radius:50%;
                  border:5px solid rgba(205,40,40,.88);color:rgba(205,40,40,.88);transform:rotate(-8deg);
                  display:flex;align-items:center;justify-content:center;font:bold 27px 'Malgun Gothic';
                  line-height:1.05;text-align:center;">A도<br>지사인</div>"""
    # 시행 번호 뒤 두 자리를 덮는 도장 인주 자국
    ink_blot = """
      <span style="position:absolute;left:-3px;top:2px;width:25px;height:24px;border-radius:48%;
                   background:rgb(198,38,38);box-shadow:0 0 2px 1px rgba(198,38,38,.7);"></span>"""
    html = f"""
    <div style="width:794px;height:1123px;padding:80px 86px;font-size:18px;line-height:1.9;position:relative;">
      <div style="text-align:center;font-size:34px;font-weight:bold;letter-spacing:14px;margin-bottom:34px;">A 도</div>
      <div>수신&nbsp;&nbsp;A군수(평생학습 담당 부서)</div>
      <div>(경유)</div>
      <div style="margin-bottom:10px;">제목&nbsp;&nbsp;2027년 평생학습 프로그램 수요 조사 협조 요청</div>
      <div style="border-top:2px solid #222;margin:6px 0 18px;"></div>
      <div>1. 관련: A도 평생교육과-0987(2026. 11. 20.)</div>
      <div>2. 우리 도에서는 2027년 평생학습 프로그램 지원 계획을 세우기 위하여 시·군별 수요 조사를 실시하오니,
           붙임 양식에 따라 작성하여 <b>2026. 12. 18.(금)까지</b> 제출하여 주시기 바랍니다.</div>
      <div style="padding-left:28px;">가. 조사 대상: 시·군 평생학습 프로그램 운영 기관</div>
      <div style="padding-left:28px;">나. 조사 내용: 희망 프로그램, 예상 수강 인원, 필요 예산</div>
      <div style="padding-left:28px;">다. 제출 방법: 전자 문서(공문)로 제출</div>
      <div style="padding-left:28px;">라. 유의 사항: 수강생 개인정보는 적지 말 것</div>
      <div>3. 문의: 평생교육과 000-000-0000</div>
      <div style="margin-top:22px;">붙임&nbsp;&nbsp;2027년 평생학습 프로그램 수요 조사 양식 1부.&nbsp;&nbsp;끝.</div>
      <div style="position:relative;margin-top:90px;text-align:center;font-size:30px;font-weight:bold;letter-spacing:18px;">
        A 도 지 사{stamp}
      </div>
      <div style="border-top:2px solid #222;margin:70px 0 12px;"></div>
      <div style="font-size:16px;">시행&nbsp;&nbsp;평생교육과-12<span style="position:relative;display:inline-block;">34{ink_blot}</span>&nbsp;(2026. 12. 1.)</div>
    </div>"""
    img = shoot(html, 794, 1123)
    # 스캐너 느낌: 약간 회색 종이, 살짝 기울어짐, 잡티, 조금 흐림
    img = paper_tone(img, tint=(246, 246, 242), noise=14)
    img = img.rotate(0.6, resample=Image.BICUBIC, fillcolor=(244, 244, 240))
    img = img.filter(ImageFilter.GaussianBlur(0.9))
    img = img.resize((1240, 1754), Image.LANCZOS)  # A4, 150dpi
    # 글자가 없는(그림만 있는) PDF로 저장: 마우스로 글자 선택이 안 됨
    img.save(A09 / "sample-scan-notice.pdf", "PDF", resolution=150)
    print("만듦: sample-scan-notice.pdf")


if __name__ == "__main__":
    make_table1()
    make_table2()
    make_scan_notice()
