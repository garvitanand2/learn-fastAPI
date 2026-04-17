import hashlib
import math


class EmbeddingService:
    def embed(self, text: str, dimensions: int = 24) -> list[float]:
        digest = hashlib.sha256(text.encode()).digest()
        return [digest[index] / 255 for index in range(dimensions)]

    def cosine_similarity(self, left: list[float], right: list[float]) -> float:
        numerator = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(a * a for a in left))
        right_norm = math.sqrt(sum(b * b for b in right))
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return numerator / (left_norm * right_norm)

