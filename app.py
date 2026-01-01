from flask import Flask, request, jsonify, render_template
from flask_cors import CORS, cross_origin
from crawler import NamuWikiCrawler
import os
import json
import glob

app = Flask(__name__)

# CORS 설정
CORS(app, 
     origins=["*"],
     methods=["GET", "POST", "OPTIONS"],
     allow_headers=["Content-Type", "Authorization"],
     expose_headers=["Content-Type"],
     supports_credentials=False,
     max_age=3600)

crawler = NamuWikiCrawler()

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/results')
def results():
    """결과 페이지"""
    return render_template('results.html')

@app.route('/autocomplete', methods=['GET'])
@cross_origin()
def autocomplete():
    """학교 이름 자동완성 API"""
    query = request.args.get('q', '').strip().lower()
    
    if not query or len(query) < 1:
        return jsonify([]), 200
    
    # cache 폴더에서 학교 목록 가져오기
    cache_files = glob.glob('cache/*.json')
    schools = []
    
    for file_path in cache_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                school_name = data.get('school_name', '')
                if school_name and query in school_name.lower():
                    schools.append(school_name)
        except:
            continue
    
    # 중복 제거 및 정렬
    schools = sorted(list(set(schools)))
    
    # 최대 10개까지만 반환
    return jsonify(schools[:10]), 200

@app.route('/search', methods=['POST', 'OPTIONS'])
@cross_origin()
def search():
    """학교 검색 API"""
    if request.method == 'OPTIONS':
        return '', 204
    
    data = request.get_json()
    school_name = data.get('school_name', '').strip()
    
    if not school_name:
        return jsonify({'error': '학교 이름을 입력해주세요.'}), 400
    
    # 특수문자 차단
    invalid_chars = ['%', '&', '*', '!', '@', '#', '^', '=', '?', '<', '>', '"', "'"]
    if any(char in school_name for char in invalid_chars):
        return jsonify({'error': '올바른 학교 이름을 입력해주세요.'}), 400
    
    # 학교 키워드만 단독으로 입력한 경우 거르기
    only_keywords = ['초', '중', '고', '초등학교', '중학교', '고등학교']
    if school_name in only_keywords:
        return jsonify({'error': '학교 이름을 정확히 입력해주세요. (예: 서울예고, 광주중)'}), 400
    
    # 대학교 유효성 검사
    if school_name.endswith('대학교') or school_name.endswith('대'):
        return jsonify({'error': '고등학생인 저희는 대학교가 출신 학교일 수 없습니다.'}), 400
    
    # 초/중/고등학교만 허용 - 맨 뒤에 있어야 함 (괄호 허용)
    valid_endings = ['초등학교', '초', '중학교', '중', '고등학교', '고']
    
    # 검사할 이름 (괄호로 끝나면 괄호 제거 후 검사)
    check_name = school_name
    if school_name.endswith(')'):
        # 괄호 앞까지만 검사 (예: "마산초등학교(경기)" -> "마산초등학교")
        check_name = school_name[:school_name.rfind('(')].strip()
    
    if not any(check_name.endswith(ending) for ending in valid_endings):
        return jsonify({'error': '학교 이름은 초, 중, 고, 초등학교, 중학교, 고등학교로 끝나야 합니다.'}), 400
    
    # 한림예고 특별 케이스
    hanlim_keywords = ['한림예고', '한림연예예고', '한림연예예술고등학교', '한림예술고등학교']
    if any(keyword in school_name for keyword in hanlim_keywords):
        return jsonify({
            'school_name': '한림연예예술고등학교',
            'celebrities': [],
            'count': 0,
            'is_hanlim': True,
            'message': '한림연예예술고등학교는 우리나라에서 가장 많은 유명인을 배출한 학교입니다.',
            'namu_link': 'https://namu.wiki/w/한림연예예술고등학교/출신%20인물'
        }), 200
    
    try:
        print(f"[검색 요청] 학교명: {school_name}")
        result = crawler.crawl_school_celebrities(school_name)
        
        if 'error' in result:
            print(f"[오류] {result.get('error')}")
            return jsonify(result), 200  # 404 대신 200으로 반환하되 error 필드 포함
        
        print(f"[검색 성공] 연예인 {result.get('count', 0)}명 발견")
        return jsonify(result), 200
    except Exception as e:
        import traceback
        print(f"[예외 발생] {str(e)}")
        traceback.print_exc()
        return jsonify({'error': f'검색 중 오류가 발생했습니다: {str(e)}'}), 500

if __name__ == '__main__':
    # cache 디렉토리 확인
    if not os.path.exists('cache'):
        os.makedirs('cache')
    
    # 포트 설정 (환경 변수 또는 기본값 5002)
    port = int(os.environ.get('PORT', 5002))
    debug = os.environ.get('FLASK_ENV') != 'production'
    
    print(f"\n🚀 Nuna 서버 시작!")
    print(f"📍 주소: http://localhost:{port}")
    print(f"🔍 브라우저에서 접속하세요!\n")
    
    app.run(debug=debug, host='0.0.0.0', port=port)


