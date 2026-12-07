import os
import json
import re
import datetime
import urllib.parse
from google import genai

TOPICS = [
    {
        "slug": "all-in-one-robot-vacuum",
        "title": "올인원 물걸레 로봇청소기 추천 TOP 3 스펙·성능 비교",
        "keyword": "올인원 로봇청소기",
        "coupang_url": "https://link.coupang.com/a/jctkVRc8US"
    },
    {
        "slug": "food-waste-disposer-top3",
        "title": "냄새 없는 건조분쇄형 음식물처리기 추천 TOP 3 비교",
        "keyword": "건조분쇄형 음식물처리기",
        "coupang_url": "https://link.coupang.com/a/jctmUL5E60"
    },
    {
        "slug": "mini-clothes-dryer-1person",
        "title": "1인 가구 자취방 미니 의류건조기 추천 TOP 3 비교",
        "keyword": "미니 의류건조기",
        "coupang_url": "https://link.coupang.com/a/jctowAv6OW"
    },
    {
        "slug": "no-install-dishwasher-top3",
        "title": "무설치 3인용·6인용 식기세척기 추천 TOP 3 스펙 비교",
        "keyword": "무설치 식기세척기",
        "coupang_url": "https://link.coupang.com/a/jctpXTryjk"
    },
    {
        "slug": "premium-heated-humidifier",
        "title": "세척 편한 프리미엄 가열식 가습기 추천 TOP 3 비교",
        "keyword": "가열식 가습기",
        "coupang_url": "https://link.coupang.com/a/jctrm7ZwMC"
    },
    {
        "slug": "carbon-heating-mat-top3",
        "title": "전자파 없는 카본매트·온수매트 추천 TOP 3 비교",
        "keyword": "카본매트",
        "coupang_url": "https://link.coupang.com/a/jctsQwwKmy"
    },
    {
        "slug": "cordless-vacuum-cleaner-top3",
        "title": "가성비 무선 청소기 흡입력·무게 비교 추천 TOP 3",
        "keyword": "무선 청소기",
        "coupang_url": "https://link.coupang.com/a/jctulKVfem"
    },
    {
        "slug": "air-purifier-20pyeong-top3",
        "title": "원룸·20평대 가성비 공기청정기 추천 TOP 3 스펙 비교",
        "keyword": "공기청정기",
        "coupang_url": "https://link.coupang.com/a/jctvT5cLKu"
    },
    {
        "slug": "automatic-coffee-machine-top3",
        "title": "홈카페 전자동 커피머신 입문·가성비 추천 TOP 3 비교",
        "keyword": "전자동 커피머신",
        "coupang_url": "https://link.coupang.com/a/jfR62zfcY0"
    },
    {
        "slug": "budget-laptop-student-office",
        "title": "대학생·직장인 가성비 노트북 추천 TOP 3 스펙 비교",
        "keyword": "가성비 노트북",
        "coupang_url": "https://link.coupang.com/a/jctxozSMBU"
    },
    {
        "slug": "gaming-monitor-27-32-top3",
        "title": "27인치·32인치 가성비 게이밍 모니터 추천 TOP 3 비교",
        "keyword": "게이밍 모니터",
        "coupang_url": "https://link.coupang.com/a/jctzIzAbOm"
    },
    {
        "slug": "tablet-pc-study-video-top3",
        "title": "필기·영상용 가성비 태블릿 PC 추천 TOP 3 스펙 비교",
        "keyword": "태블릿 PC",
        "coupang_url": "https://link.coupang.com/a/jctBIe3fbM"
    },
    {
        "slug": "anc-bluetooth-headphone-top3",
        "title": "노이즈캔슬링 블루투스 헤드폰 추천 TOP 3 음질 비교",
        "keyword": "노이즈캔슬링 헤드폰",
        "coupang_url": "https://link.coupang.com/a/jctDYwQC5Y"
    },
    {
        "slug": "mini-beam-projector-4k-top3",
        "title": "자취방 홈시네마 미니 빔프로젝터 추천 TOP 3 비교",
        "keyword": "미니 빔프로젝터",
        "coupang_url": "https://link.coupang.com/a/jctFts4Zmm"
    },
    {
        "slug": "electric-motion-desk-top3",
        "title": "전동 높이조절 모션데스크 가성비 추천 TOP 3 비교",
        "keyword": "전동 모션데스크",
        "coupang_url": "https://link.coupang.com/a/jctGT6byrk"
    },
    {
        "slug": "bathroom-fan-heater-top3",
        "title": "겨울 욕실·화장실 방수 온풍기 추천 TOP 3 스펙 비교",
        "keyword": "욕실 온풍기",
        "coupang_url": "https://link.coupang.com/a/jixrQHaZBA"
    },
    {
        "slug": "clothes-care-styler-top3",
        "title": "겨울 코트·패딩 관리 의류관리기 추천 TOP 3 성능 비교",
        "keyword": "의류관리기",
        "coupang_url": "https://link.coupang.com/a/jixu2QBMhU"
    },
    {
        "slug": "compact-massage-chair-top3",
        "title": "좁은 거실·효도 선물 소형 안마의자 추천 TOP 3 비교",
        "keyword": "소형 안마의자",
        "coupang_url": "https://link.coupang.com/a/jixwmBFipg"
    },
    {
        "slug": "dry-foot-bath-top3",
        "title": "물 없이 편한 원적외선 건식 족욕기 추천 TOP 3 비교",
        "keyword": "건식 족욕기",
        "coupang_url": "https://link.coupang.com/a/jixySELZE4"
    },
    {
        "slug": "stainless-air-fryer-top3",
        "title": "코팅 벗겨짐 없는 올스텐 에어프라이어 추천 TOP 3 비교",
        "keyword": "올스텐 에어프라이어",
        "coupang_url": "https://link.coupang.com/a/jixAEjlrjw"
    },
    {
        "slug": "bldc-hair-dryer-top3",
        "title": "빠른 건조 가성비 BLDC 헤어드라이기 추천 TOP 3 비교",
        "keyword": "BLDC 헤어드라이기",
        "coupang_url": "https://link.coupang.com/a/jixCpO5Bnx"
    },
    {
        "slug": "temp-control-kettle-top3",
        "title": "분유·드립커피용 온도조절 전기포트 추천 TOP 3 비교",
        "keyword": "온도조절 전기포트",
        "coupang_url": "https://link.coupang.com/a/jixDZ2iBHw"
    },
    {
        "slug": "interior-bluetooth-speaker-top3",
        "title": "음질·감성 다 잡은 인테리어 블루투스 스피커 추천 TOP 3",
        "keyword": "인테리어 블루투스 스피커",
        "coupang_url": "https://link.coupang.com/a/jixGGLEkG4"
    },
    {
        "slug": "quiet-mechanical-keyboard-top3",
        "title": "사무실·재택근무용 저소음 기계식 키보드 추천 TOP 3 비교",
        "keyword": "저소음 기계식 키보드",
        "coupang_url": "https://link.coupang.com/a/jixIELTnxs"
    },
    {
        "slug": "laptop-pd-powerbank-top3",
        "title": "노트북 고속충전 대용량 PD 보조배터리 추천 TOP 3 비교",
        "keyword": "노트북 고속 보조배터리",
        "coupang_url": "https://link.coupang.com/a/jixKKFe8zY"
    },
]

META_FILE = "docs/posts_meta.json"
POSTS_DIR = "docs/posts"

def load_meta():
    if os.path.exists(META_FILE):
        with open(META_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_meta(meta):
    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

def fix_existing_posts():
    """기존 발행 글의 깨진 마크다운 링크 복구 및 쿠팡 파트너스 수익 링크 일괄 반영"""
    for topic in TOPICS:
        filepath = os.path.join(POSTS_DIR, f"{topic['slug']}.html")
        if not os.path.exists(filepath):
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            html = f.read()

        # 깨진 마크다운 형태 링크([url](url)) 일괄 복구
        html = re.sub(r'\[(https?://[^\]]+)\]\([^)]+\)', r'\1', html)

        if topic.get("coupang_url") and topic["coupang_url"].startswith("http"):
            html = re.sub(
                r'href="https://www\.coupang\.com/np/search\?q=[^"]+"',
                f'href="{topic["coupang_url"]}"',
                html
            )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
    print("기존 글 디자인 복구 및 수익 링크 적용 완료!")

def generate_post(topic):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    raw_url = topic.get("coupang_url", "")
    target_url = raw_url if raw_url.startswith("http") else f"https://www.coupang.com/np/search?q={urllib.parse.quote(topic['keyword'])}"

    prompt = f"""
당신은 한국 최고의 가성비 IT/생활가전 전문 에디터입니다.
주제: "{topic['title']}"
핵심 검색 키워드: "{topic['keyword']}"

아래 조건을 엄격히 지켜 순수 HTML 본문 조각(<div>로 감싼 형태, <html>/<head>/<body> 태그 제외)만 작성하세요.
1. 도입부: 1인 가구·직장인이 이 제품을 살 때 가장 고민하는 포인트 2가지를 짧고 공감 가게 짚어주세요.
2. 실제 인기 모델 TOP 3 비교표: '초가성비형, 밸런스형' 같은 추상적인 표현만 쓰지 말고, 반드시 **한국 쿠팡·온라인에서 실제로 가장 많이 팔리는 대표 브랜드와 구체적인 모델명 3가지**(가성비 입문 / 인기 밸런스 / 프리미엄)를 선정하세요. Tailwind CSS 클래스를 사용한 깔끔한 반응형 <table>로 모델명, 예상 가격대, 핵심 스펙, 추천 대상을 한눈에 비교하세요.
3. 모델별 핵심 분석: 선정한 실제 3개 모델 각각의 장점, 단점(솔직한 아쉬운 점 1가지 포함), 이런 분께 추천 항목을 불릿 포인트로 명확히 작성하세요.
4. 구매 전 체크리스트 & 최종 선택 가이드: 실패하지 않는 선택 기준 3가지를 정리하고, 마지막에 "예산이 중요하다면 A 모델, 성능과 편의성 모두 잡으려면 B 모델"처럼 독자가 바로 결정하고 최저가 버튼을 누를 수 있게 3줄 요약으로 마무리하세요.
5. 문체는 신뢰감 있고 간결한 한국어 존댓말을 사용하세요. 마크다운 코드블록(```html) 없이 순수 HTML만 출력하세요.
6. 현재 시점은 {datetime.datetime.now().year}년입니다. 본문 소제목이나 표에 과거 연도(2024년, 2025년 등)를 절대 쓰지 말고, 연도를 표기할 때는 반드시 {datetime.datetime.now().year}년 최신 기준으로 작성하세요.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    content = response.text.strip()
    content = re.sub(r"^```html\s*", "", content)
    content = re.sub(r"\s*```$", "", content)

    today = datetime.datetime.now().strftime("%Y-%m-%d")
    recent_posts = load_meta()[-3:]
    related_cards = ""
    for item in reversed(recent_posts):
        related_cards += f"""
        <a href="{item['slug']}.html" class="block p-4 bg-gray-50 hover:bg-blue-50 rounded-lg border border-gray-200 transition">
          <span class="text-xs font-semibold text-blue-600">인기 비교</span>
          <p class="text-sm font-bold text-gray-800 mt-1">{item['title']}</p>
        </a>"""

    related_section = f"""
    <section class="mt-10 pt-8 border-t border-gray-200">
      <h2 class="text-lg font-bold text-gray-900 mb-4">함께 많이 보는 가성비 비교 글</h2>
      <div class="grid gap-3 sm:grid-cols-3">
        {related_cards}
      </div>
    </section>""" if related_cards else ""
    full_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{topic['title']} | 코리아 아이템 픽</title>
  <meta name="description" content="{topic['title']} - 실패 없는 가성비 생활가전·IT 기기 핵심 스펙 비교">
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-MRE3SS7G5F"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-MRE3SS7G5F');
</script>
</head>
<body class="bg-gray-50 text-gray-800 font-sans">
  <header class="bg-white border-b sticky top-0 z-10">
    <div class="max-w-3xl mx-auto px-4 py-4 flex justify-between items-center">
      <a href="../index.html" class="text-xl font-bold text-blue-600">Korea Item Pick</a>
      <a href="../index.html" class="text-sm text-gray-500 hover:text-gray-800">전체 목록</a>
    </div>
  </header>

  <main class="max-w-3xl mx-auto px-4 py-8 bg-white my-6 rounded-xl shadow-sm">
    <div class="mb-6 border-b pb-4">
      <span class="text-xs font-semibold bg-blue-100 text-blue-700 px-2.5 py-1 rounded-full">가성비 스펙 비교</span>
      <h1 class="text-2xl md:text-3xl font-bold mt-3 leading-snug">{topic['title']}</h1>
      <p class="text-sm text-gray-400 mt-2">업데이트: {today}</p>
    </div>

    <div class="mb-8 p-5 bg-slate-50 rounded-xl border border-slate-200">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <p class="font-bold text-gray-900">인기 '{topic['keyword']}' 실시간 최저가·후기 확인</p>
          <p class="text-xs text-gray-500 mt-1">현재 할인 중인 로켓배송 베스트 모델을 바로 확인해 보세요.</p>
        </div>
        <a href="{target_url}" target="_blank" rel="noopener noreferrer"
           onclick="gtag('event', 'coupang_click', {{'keyword': '{topic['keyword']}', 'position': 'top'}})"
           class="shrink-0 text-center bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold py-3 px-6 rounded-lg shadow-sm transition">
          최저가 바로 보기
        </a>
      </div>
    
      <p class="text-[11px] text-gray-400 mt-3 pt-2 border-t border-slate-200">
        * 이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다.
      </p>
    </div>

    <article class="prose max-w-none space-y-6 leading-relaxed">
      {content}
    </article>

    <div class="mt-10 p-6 bg-blue-50 rounded-xl text-center border border-blue-200">
      <p class="font-bold text-lg text-gray-900 mb-2">오늘 기준 '{topic['keyword']}' 실시간 최저가 및 로켓배송 확인</p>
      <p class="text-sm text-gray-600 mb-5">구매 전 실사용자 후기와 카드 할인 혜택을 한 번에 확인해 보세요.</p>
      <a href="{target_url}" target="_blank" rel="noopener noreferrer"
         onclick="gtag('event', 'coupang_click', {{'keyword': '{topic['keyword']}', 'position': 'bottom'}})"
         class="inline-block bg-blue-600 hover:bg-blue-700 text-white font-bold py-3.5 px-8 rounded-lg shadow transition">
        쿠팡에서 '{topic['keyword']}' 최저가 보기
      </a>
    </div>
    {related_section}
    <p class="text-xs text-gray-400 text-center mt-8">
      이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다.
    </p>
  </main>
</body>
</html>"""

    os.makedirs(POSTS_DIR, exist_ok=True)
    filepath = os.path.join(POSTS_DIR, f"{topic['slug']}.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(full_html)

    return {
        "slug": topic["slug"],
        "title": topic["title"],
        "keyword": topic["keyword"],
        "date": today
    }

def rebuild_index(meta):
    cards = ""
    for item in reversed(meta):
        cards += f"""
        <a href="posts/{item['slug']}.html" class="block bg-white p-6 rounded-xl shadow-sm hover:shadow-md transition border border-gray-100">
          <span class="text-xs font-semibold text-blue-600 bg-blue-50 px-2 py-1 rounded">스펙 비교</span>
          <h2 class="text-lg font-bold text-gray-900 mt-2">{item['title']}</h2>
          <p class="text-xs text-gray-400 mt-3">{item['date']}</p>
        </a>"""

    index_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Korea Item Pick | 1인 가구·직장인 가성비 꿀템 스펙 비교</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-MRE3SS7G5F"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-MRE3SS7G5F');
</script>
</head>
<body class="bg-gray-50 text-gray-800">
  <header class="bg-white border-b">
    <div class="max-w-4xl mx-auto px-4 py-6">
      <h1 class="text-2xl font-extrabold text-blue-600">Korea Item Pick</h1>
      <p class="text-sm text-gray-500 mt-1">실패 없는 가성비 생활가전·IT 기기 핵심 스펙 비교</p>
    </div>
  </header>
  <main class="max-w-4xl mx-auto px-4 py-8">
    <div class="grid gap-4 md:grid-cols-2">
      {cards}
    </div>
  </main>
</body>
</html>"""
    with open("docs/index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

def generate_seo_files(meta):
    base_url = "https://jin7171.github.io/korea-item-pick"
    today = datetime.datetime.now().strftime("%Y-%m-%d")

    urls = [f"  <url>\n    <loc>{base_url}/</loc>\n    <lastmod>{today}</lastmod>\n  </url>"]
    for item in meta:
        urls.append(f"  <url>\n    <loc>{base_url}/posts/{item['slug']}.html</loc>\n    <lastmod>{item['date']}</lastmod>\n  </url>")

    sitemap_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>"
    with open("docs/sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap_xml)

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n"
    with open("docs/robots.txt", "w", encoding="utf-8") as f:
        f.write(robots_txt)
    print("sitemap.xml 및 robots.txt 생성 완료!")

def main():
    fix_existing_posts()
    meta = load_meta()
    done_slugs = {item["slug"] for item in meta}
    next_topic = next((t for t in TOPICS if t["slug"] not in done_slugs), None)

    if next_topic:
        print(f"생성 중: {next_topic['title']}")
        new_entry = generate_post(next_topic)
        meta.append(new_entry)
        save_meta(meta)
        rebuild_index(meta)
    else:
        print("모든 주제가 이미 발행되었습니다.")

    generate_seo_files(meta)
    print("작업 완료!")

if __name__ == "__main__":
    main()
