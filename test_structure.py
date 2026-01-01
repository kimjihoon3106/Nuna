from bs4 import BeautifulSoup
import requests

url = "https://namu.wiki/w/%EA%B4%91%EC%A3%BC%EC%84%9C%EC%84%9D%EA%B3%A0"
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

# 출신 인물 섹션 찾기
headings = soup.find_all(['h2', 'h3', 'h4', 'h5'])
for h in headings:
    if '출신 인물' in h.get_text():
        print('=== 출신 인물 섹션 발견 ===')
        print(f'헤딩: {h.get_text()[:50]}')
        
        # 다음 리스트 찾기
        next_ul = h.find_next('ul')
        if next_ul:
            print(f'\n다음 ul 클래스: {next_ul.get("class")}')
            print(f'직접 자식 li 개수: {len(next_ul.find_all("li", recursive=False))}')
            print(f'재귀 li 개수: {len(next_ul.find_all("li"))}')
            
            # 처음 5개 li 구조 확인
            lis = next_ul.find_all('li', recursive=False)
            print(f'\n총 {len(lis)}개의 직접 자식 li 발견\n')
            for i, li in enumerate(lis[:5]):
                print(f'--- li[{i}] ---')
                print(f'텍스트: {li.get_text()[:80]}')
                # 직접 자식 ul 확인
                child_ul = li.find('ul', recursive=False)
                if child_ul:
                    child_lis = child_ul.find_all('li', recursive=False)
                    print(f'  -> 자식 ul 있음! 자식 li 개수: {len(child_lis)}')
                    for j, child_li in enumerate(child_lis[:3]):
                        print(f'     자식[{j}]: {child_li.get_text()[:60]}')
                print()
        break
