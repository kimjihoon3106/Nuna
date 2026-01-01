import requests
from bs4 import BeautifulSoup
import json
import time
import re
import copy

class NamuWikiCrawler:
    def __init__(self):
        self.base_url = 'https://namu.wiki'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_person_info_from_html(self, html, url):
        soup = BeautifulSoup(html, 'html.parser')
        
        # 프로필 사진
        image_url = None
        profile_div = soup.select_one('div.v0Vikle1zrXpsUrYu8RS')
        if profile_div:
            img = profile_div.select_one('img')
            if img and img.get('src'):
                image_url = img['src']
                if image_url.startswith('//'):
                    image_url = 'https:' + image_url
        
        # 직업 정보
        job = '인물'
        toc = soup.select_one('div.ehxYqZzyEpLFaVdJPOCu')
        if toc:
            categories = toc.select('a.Bo1W8hNn3bUbfKzTVlvJ')
            job_keywords = ['가수', '배우', '아나운서', '방송인', '코미디언', '모델', '작곡가', '프로듀서', '아이돌', '래퍼']
            for cat in categories:
                text = cat.get_text()
                for keyword in job_keywords:
                    if keyword in text:
                        job = keyword
                        break
                if job != '인물':
                    break
        
        return {'image_url': image_url, 'job': job}

# 크롤링 시작
crawler = NamuWikiCrawler()
url = 'https://namu.wiki/w/한림연예예술고등학교/출신%20인물'

print(f'[크롤링 시작] {url}')
response = requests.get(url, headers=crawler.headers, timeout=10)
response.raise_for_status()
html = response.text
soup = BeautifulSoup(html, 'html.parser')

# 콘텐츠 찾기
content = soup.select_one('div.MAVxEdQh')
if not content:
    print('[오류] 콘텐츠를 찾을 수 없습니다')
    exit(1)

# 모든 ul > li 찾기
all_uls = content.select('ul')
print(f'[목록 발견] {len(all_uls)}개 ul 태그')

# 한림예고는 "직업 이름" 형식 (예: "가수 이츠", "배우 신재하")
name_pattern = re.compile(r'^(?:가수|배우|댄서|래퍼|모델|치어리더|유튜버|인터넷\s*방송인|뮤지컬\s*배우|前\s*)?(.+?)\s*[-:\(]')
alumni_list = []

for ul in all_uls:
    direct_lis = ul.find_all('li', recursive=False)
    for li in direct_lis:
        li_copy = copy.copy(li)
        # 중첩된 ul 내용 제외
        for nested_ul in li_copy.find_all('ul'):
            nested_ul.decompose()
        text = li_copy.get_text(strip=True)
        
        # 이름 추출
        name = None
        
        # 패턴 1: "직업 이름 (과정)" 형식
        match = name_pattern.match(text)
        if match:
            name = match.group(1).strip()
        
        if name:
            # URL 찾기
            url_found = None
            links = li.select('a')
            for link in links:
                href = link.get('href', '')
                text_in_link = link.get_text(strip=True)
                # 이름이 링크 텍스트에 포함되어 있는 경우
                if href.startswith('/w/') and '분류:' not in href and '파일:' not in href and name in text_in_link:
                    url_found = href
                    break
            
            # 템플릿, 그룹명 등 제외
            skip_names = ['템플릿', '블락비', '피에스타', '빅스', '온앤오프', '비투비', '더보이즈', '세븐틴', 
                         '에이스', '터치드', '라붐', '라비던스', '위키미키', '트라이비', '펜타곤', '드림캐쳐',
                         '마카마카', '업텐션', '아이몬드', '다크비', '우주소녀', '모모랜드', 'SHINee', 'WINNER',
                         'f(x)', 'B.A.P', 'iKON', 'FAVORITE', 'ASTRO', 'Kep1er', 'AB6IX', 'GOT7', 'OnlyOneOf',
                         'E\'LAST', 'TWICE', 'BeMAX', 'AWIN', 'cignature', 'Red Velvet', 'SF9', '3YE', 'ARTMS',
                         'ATEEZ', 'BDC', 'Billlie', '골든차일드', '공원소녀', '뉴키드', '드림노트', '세러데이',
                         '원위', '퍼플키스', 'EVERGLOW', 'LE SSERAFIM', 'MAJORS', 'WAKER', 'BADVILLAIN', 'ARIAZ',
                         '프로듀스 48', '프로듀스 101 시즌2', '프로듀스 X 101', '언더나인틴', '믹스나인', '아이돌학교',
                         '소년판타지', '유니버스 티켓', 'PROJECT 7', '크나큰', '레이디스 코드']
            
            if name not in skip_names and len(name) >= 2:
                alumni_list.append({'name': name, 'url': url_found})

print(f'[인물 추출 완료] {len(alumni_list)}명')

# 100명 제한
alumni_list = alumni_list[:100]
print(f'[100명 제한 적용] {len(alumni_list)}명')

# 기본 정보 추가
celebrities = []
for person in alumni_list:
    celebrities.append({
        'name': person['name'],
        'job': '인물',
        'group': None,
        'image_url': None,
        'namu_url': f"https://namu.wiki{person['url']}" if person['url'] else None
    })

# 프로필 정보 수집
print(f'[프로필 정보 수집 시작]')
for i, person in enumerate(alumni_list):
    if not person['url']:
        print(f"[{i+1}/{len(alumni_list)}] {person['name']} - URL 없음")
        continue
    
    try:
        time.sleep(0.3)
        response = requests.get(
            f"https://namu.wiki{person['url']}",
            headers=crawler.headers,
            timeout=5
        )
        response.raise_for_status()
        person_html = response.text
        
        person_info = crawler.get_person_info_from_html(person_html, person['url'])
        if person_info:
            if person_info.get('image_url'):
                celebrities[i]['image_url'] = person_info['image_url']
            if person_info.get('job'):
                celebrities[i]['job'] = person_info['job']
            print(f"[{i+1}/{len(alumni_list)}] {person['name']} - {celebrities[i]['job']}")
        else:
            print(f"[{i+1}/{len(alumni_list)}] {person['name']} - 프로필 없음")
    except Exception as e:
        print(f"[{i+1}/{len(alumni_list)}] {person['name']} - 실패: {str(e)[:50]}")
        continue

# 캐시 저장
cache_data = {
    'school_name': '한림연예예술고등학교',
    'celebrities': celebrities,
    'cached_at': '2025-12-29'
}

with open('cache/한림연예예술고등학교.json', 'w', encoding='utf-8') as f:
    json.dump(cache_data, f, ensure_ascii=False, indent=2)

print(f'\n[완료] cache/한림연예예술고등학교.json 생성 완료 ({len(celebrities)}명)')
