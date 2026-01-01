# Nuna Docker 배포 가이드

## Docker 이미지 빌드 및 실행

### 1. Docker 이미지 빌드
```bash
docker build -t nuna-server .
```

### 2. Docker 컨테이너 실행
```bash
docker run -d -p 5002:5002 --name nuna-server nuna-server
```

### 3. Docker Compose 사용 (권장)
```bash
# 빌드 및 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 중지
docker-compose down

# 재시작
docker-compose restart
```

## 주요 명령어

### 컨테이너 상태 확인
```bash
docker ps
```

### 로그 확인
```bash
docker logs nuna-server
docker logs -f nuna-server  # 실시간 로그
```

### 컨테이너 접속
```bash
docker exec -it nuna-server /bin/bash
```

### 이미지 정리
```bash
docker-compose down --rmi all  # 이미지까지 삭제
docker system prune -a  # 사용하지 않는 모든 리소스 정리
```

## 포트 및 볼륨

- **포트**: 5002 (Flask 서버)
- **볼륨**: `./cache:/app/cache` (캐시 데이터 영속화)

## 환경 변수

- `FLASK_ENV`: production
- `PYTHONUNBUFFERED`: 1 (로그 즉시 출력)

## 접속 주소

- 로컬: http://localhost:5002
- ngrok 사용 시: 별도 ngrok 설정 필요

## 주의사항

1. **캐시 데이터**: `cache/` 폴더는 볼륨으로 마운트되어 컨테이너 재시작 시에도 유지됩니다.
2. **포트 충돌**: 5002 포트가 이미 사용 중이면 `docker-compose.yml`에서 포트 번호를 변경하세요.
3. **메모리**: 크롤링 작업이 많을 경우 메모리 제한을 조정할 수 있습니다.

## 배포 예시

### AWS EC2
```bash
# 인스턴스에 Docker 설치 후
git clone <repository>
cd Nuna
docker-compose up -d
```

### Docker Hub에 푸시
```bash
docker tag nuna-server your-username/nuna-server:latest
docker push your-username/nuna-server:latest
```

### Pull 및 실행
```bash
docker pull your-username/nuna-server:latest
docker run -d -p 5002:5002 your-username/nuna-server:latest
```
