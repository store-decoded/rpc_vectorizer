from abc import ABC, abstractmethod
from typing import List

import numpy as np
from PIL import Image

class Vectorizer(ABC):

    def __init__(self, model: str):
        self.model = model

    @abstractmethod
    def bulk_vectorize_text(self, texts: List[str]) -> np.ndarray:
        pass

    @abstractmethod
    def bulk_vectorize_img(self, images: List[Image.Image]) -> np.ndarray:
        pass

    @staticmethod
    @abstractmethod
    def load(model: str) -> None:
        pass
