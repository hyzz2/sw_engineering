# Moodia FastAPI 백엔드 Dockerfile
# Python 3.11 slim 기반, uvicorn으로 실행

FROM python:3.11-slim

# 작업 디렉토리 설정
WORKDIR /app

# 의존성 먼저 복사 (레이어 캐시 활용)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 소스 코드 복사
COPY api/ ./api/
COPY auth/ ./auth/
COPY integration/ ./integration/

# 환경변수 기본값 (실제 값은 .env 또는 컨테이너 환경변수로 주입)
ENV PYTHONUNBUFFERED=1
ENV APP_ENV=production

# 포트 노출
EXPOSE 8000

# uvicorn으로 FastAPI 앱 실행
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
