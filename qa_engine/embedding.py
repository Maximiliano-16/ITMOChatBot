from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np


class EmbeddingModel:
    """
    Обёртка над моделью SentenceTransformer для получения эмбеддингов текста.
    """
    def __init__(self, model_name: str = 'sberbank-ai/sbert_large_nlu_ru'):
        # Загружаем предобученную модель для русского языка
        self.model = SentenceTransformer(model_name)

    def encode(
        self,
        texts: Union[List[str], str],
        batch_size: int = 32,
        convert_to_numpy: bool = True
    ) -> np.ndarray:
        """
        Преобразует текст или список текстов в эмбеддинги.

        Args:
            texts: Один текст или список текстов.
            batch_size: Размер батча для обработки.
            convert_to_numpy: Если True, возвращает np.ndarray, иначе List[List[float]].

        Returns:
            Эмбеддинги выбранного формата.
        """
        # SentenceTransformer позволяет передавать как одиночный текст, так и список
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=convert_to_numpy
        )
        return embeddings
