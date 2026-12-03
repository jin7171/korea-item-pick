import os
import json
import re
import datetime
import urllib.parse
from google import genai

TOPICS = [
    {
        "slug": "mini-humidifier-top3",
        "title": "자취방·사무실용 가성비 미니 가습기 추천 TOP 3 스펙 비교",
        "keyword": "가성비 미니 가습기",
        "coupang_url": "https://link.coupang.com/a/jbRfSr8Kmy"
    },
    {
        "slug": "desk-monitor-lightbar",
        "title": "눈 편한 데스크테리어 모니터 라이트바 가성비 추천 TOP 3 비교",
        "keyword": "모니터 라이트바",
        "coupang_url": "https://link.coupang.com/a/jbRjDDTHuC"
    },
    {
        "slug": "wireless-vertical-mouse",
        "title": "손목 통증 줄이는 가성비 무선 버티컬 마우스 TOP 3 비교",
        "keyword": "무선 버티컬 마우스",
        "coupang_url": "https://link.coupang.com/a/jbRlDavNVk"
    },
    {
        "slug": "mini-air-fryer-1person",
        "title": "1인 가구 자취생 필수템 미니 에어프라이어 TOP 3 스펙 비교",
        "keyword": "1인용 미니 에어프라이어",
        "coupang_url": "https://link.coupang.com/a/jbRnoebBsa"
    },
    {
        "slug": "gan-multi-charger-65w",
        "title": "노트북·폰 동시충전 65W GaN 멀티충전기 가성비 TOP 3 비교",
        "keyword": "65W GaN 멀티충전기",
        "coupang_url": "https://link.coupang.com/a/jbRpkY6H2y"
    },
    {
        "slug": "mechanical-keyboard-50k",
        "title": "사무실 저소음 5만원대 가성비 기계식 키보드 추천 TOP 3",
        "keyword": "저소음 가성비 기계식 키보드",
        "coupang_url": "https://link.coupang.com/a/jbRrjJ3gGq"
    },
    {
        "slug": "portable-hand-warmer",
        "title": "겨울 출퇴근 필수품 충전식 손난로 보조배터리 TOP 3 비교",
        "keyword": "충전식 손난로",
        "coupang_url": "https://link.coupang.com/a/jbSsmTqkoK"
    },
    {
        "slug": "desk-foot-warmer",
        "title": "사무실 책상 밑 발난로 파티션 히터 가성비 TOP 3 비교",
        "keyword": "사무실 발난로",
        "coupang_url": "https://link.coupang.com/a/jbSt2dS1QW"
    },
    {
        "slug": "laptop-stand-aluminum",
        "title": "거북목 예방 알루미늄 노트북 거치대 가성비 TOP 3 비교",
        "keyword": "알루미늄 노트북 거치대",
        "coupang_url": "https://link.coupang.com/a/jbSvrk2mSy"
    },
    {
        "slug": "wireless-handy-vacuum",
        "title": "책상·차량용 무선 미니 핸디 청소기 가성비 TOP 3 스펙 비교",
        "keyword": "무선 미니 핸디 청소기",
        "coupang_url": "https://link.coupang.com/a/jbSwXHOjWm"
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
    """기존 발행 글의 깨진 CSS 복구 및 쿠팡 파트너스 수익 링크 일괄 반영"""
    for topic in TOPICS:
        filepath = os.path.join(POSTS_DIR, f"{topic['slug']}.html")
        if not os.path.exists(filepath):
            continue

        with open(filepath, "r", encoding="utf-8") as f:
            html = f.read()

        # 1. 깨진 Tailwind CSS 주소 복구
        html = html.replace(
            "https://cdn.tailwindcss.com",
            "https://cdn.tailwindcss.com"
        )

        # 2. 쿠팡 파트너스 수익 링크로 교체
        if topic.get("coupang_url"):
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
    target_url = topic.get("coupang_url") or f"https://www.coupang.com/np/search?q={urllib.parse.quote(topic['keyword'])}"

    prompt = f"""
당신은 한국 최고의 가성비 IT/생활가전 전문 에디터입니다.
주제: "{topic['title']}"
핵심 검색 키워드: "{topic['keyword']}"

아래 조건을 엄격히 지켜 순수 HTML 본문 조각(<div>로 감싼 형태, <html>/<head>/<body> 태그 제외)만 작성하세요.
1. 도입부: 1인 가구·직장인이 이 제품을 살 때 가장 고민하는 포인트 2가지를 짚어주세요.
2. 핵심 스펙 비교표: Tailwind CSS 클래스를 사용한 깔끔한 반응형 <table>로 3가지 대표 제품군(예: 초가성비형, 밸런스형, 프리미엄 가성비형)의 가격대, 핵심 스펙, 추천 대상을 비교하세요.
3. 제품별 상세 분석: 각 3가지 타입별 장점, 단점, 이런 분께 추천 항목을 불릿 포인트로 명확히 작성하세요.
4. 구매 전 체크리스트: 실패하지 않는 선택 기준 3가지를 정리하세요.
5. 문체는 신뢰감 있고 간결한 한국어 존댓말을 사용하세요. 마크다운 코드블록(```html) 없이 순수 HTML만 출력하세요.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    content = response.text.strip()
    content = re.sub(r"^```html\s*", "", content)
    content = re.sub(r"\s*```$", "", content)

    today = datetime.datetime.now().strftime("%Y-%m-%d")
    full_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{topic['title']} | 코리아 아이템 픽</title>
  <meta name="description" content="{topic['title']} - 3만~10만원대 가성비 스펙 비교 및 구매 가이드">
  <script src="https://cdn.tailwindcss.com"></script>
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

    <article class="prose max-w-none space-y-6 leading-relaxed">
      {content}
    </article>

    <div class="mt-10 p-6 bg-blue-50 rounded-xl text-center border border-blue-100">
      <p class="font-bold text-lg text-gray-900 mb-2">🔥 실시간 최저가 및 로켓배송 확인하기</p>
      <p class="text-sm text-gray-600 mb-4">오늘 기준 가장 후기가 많고 할인율이 높은 제품을 바로 확인해 보세요.</p>
      <a href="{target_url}" target="_blank" rel="noopener noreferrer"
         class="inline-block bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-8 rounded-lg shadow transition">
        쿠팡에서 '{topic['keyword']}' 최저가 보기 →
      </a>
    </div>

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
</head>
<body class="bg-gray-50 text-gray-800">
  <header class="bg-white border-b">
    <div class="max-w-4xl mx-auto px-4 py-6">
      <h1 class="text-2xl font-extrabold text-blue-600">Korea Item Pick</h1>
      <p class="text-sm text-gray-500 mt-1">3만~10만원대 실패 없는 가성비 소형가전 & 데스크테리어 스펙 비교</p>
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
