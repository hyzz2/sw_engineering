"""
B 에이전트 ML 추론 서비스 클라이언트 (placeholder).

B가 노출하는 REST 인터페이스를 httpx.AsyncClient로 호출한다.
- 감정 분류: POST /classify  → {"text": "...", "label": "슬픔", "confidence": 0.92}
- 임베딩 검색: POST /embed   → {"query": "...", "results": [...]}

모델 미가용 시 폴백 정책: 빈 결과 반환 (키워드 검색만 사용).
"""

from typing import Optional
import httpx

from api.config import settings


class MLServiceClient:
    """B 에이전트 ML 추론 서버 비동기 클라이언트."""

    def __init__(self) -> None:
        self._base_url = settings.ml_service_url
        self._timeout = settings.ml_timeout_seconds

    async def classify_emotion(self, text: str) -> Optional[dict]:
        """
        가사 또는 쿼리 텍스트의 감정을 분류한다.

        B의 KoBERT/KoELECTRA 기반 감정 분류 모델을 호출한다.

        Args:
            text: 분류할 텍스트 (가사 문장 또는 검색 쿼리)

        Returns:
            dict | None: {"label": "슬픔", "confidence": 0.92, "scores": {...}}
                         모델 미가용 시 None 반환 (폴백)
        """
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/classify",
                    json={"text": text},
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                return response.json()
        except (httpx.HTTPError, httpx.TimeoutException):
            # 폴백: 모델 미가용 시 None 반환
            return None

    async def embed_search(self, query: str, top_k: int = 10) -> list[dict]:
        """
        쿼리 텍스트를 임베딩하여 의미적으로 유사한 곡을 검색한다.

        B의 임베딩 인덱스(FAISS 등)를 호출한다.

        Args:
            query: 검색 쿼리 텍스트
            top_k: 반환할 최대 유사 곡 수

        Returns:
            list[dict]: [{"song_id": "...", "score": 0.95, "title": "..."}, ...]
                        모델 미가용 시 빈 리스트 반환 (폴백)
        """
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/embed",
                    json={"query": query, "top_k": top_k},
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                data = response.json()
                return data.get("results", [])
        except (httpx.HTTPError, httpx.TimeoutException):
            # 폴백: 빈 리스트 반환 (키워드 검색만 사용)
            return []


# 싱글턴 인스턴스 — 라우터에서 직접 임포트해서 사용
ml_client = MLServiceClient()
