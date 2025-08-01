import faiss
import json
import numpy as np
from typing import List, Dict, Any
from embedding import EmbeddingModel


class SearchEngine:
    """
    Сервис семантического поиска по FAISS-индексу и метаданным чанков.
    """
    def __init__(
        self,
        index_path: str = 'data/index/faiss_index.bin',
        metadata_path: str = 'data/index/metadata.json',
        model_name: str = 'sberbank-ai/sbert_large_nlu_ru'
    ):
        # Загружаем FAISS-индекс
        self.index = faiss.read_index(index_path)
        # Подгружаем метаданные (список словарей с полями id, source, section, text)
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.metadata: List[Dict[str, Any]] = json.load(f)
        # Инициализируем эмбеддинговую модель
        self.embedder = EmbeddingModel(model_name)

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Выполняет поиск по запросу: вычисляет эмбеддинг, ищет топ-k наиболее близких чанков.

        Args:
            query: Текст запроса пользователя.
            top_k: Количество результатов.

        Returns:
            Список словарей с информацией о найденных чанках и их метриках.
        """
        # 1. Эмбеддим запрос
        q_emb = self.embedder.encode([query])  # shape (1, dim)

        # 2. Запрос к FAISS
        distances, indices = self.index.search(q_emb, top_k)

        results: List[Dict[str, Any]] = []
        for dist, idx in zip(distances[0], indices[0]):
            # Берем метаданные чанка по индексу
            meta = self.metadata[idx]
            results.append({
                'id': meta['id'],
                'source': meta['source'],
                'section': meta['section'],
                'text': meta['text'],
                'score': float(dist)
            })
        return results


if __name__ == '__main__':
    # Пример использования:
    engine = SearchEngine(
        index_path='data/index/faiss_index.bin',
        metadata_path='data/index/metadata.json'
    )
    q = 'Какие элективные курсы есть по машинному обучению?'
    top = engine.search(q, top_k=3)
    for r in top:
        print(f"[{r['score']:.4f}] {r['source']} / {r['section']}\n{r['text'][:200]}...\n")
