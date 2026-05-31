from typing import List

import open_clip
import numpy as np
import torch
from PIL import Image
from vectorizer.vectorizer.vectorizer import Vectorizer
from vectorizer.util import getLogger

logger = getLogger('clip')


class OpenClipVectorizer(Vectorizer):

    @staticmethod
    def __load_model(model: str):
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model_name, pretrained = model.split('$')
        model, _, preprocess = open_clip.create_model_and_transforms(model_name,
                                                                     pretrained=pretrained,
                                                                     device=device)
        tokenizer = open_clip.get_tokenizer(model_name)
        return model, preprocess, tokenizer

    @classmethod
    def load(cls, model: str) -> None:
        cls.__load_model(model)

    def __init__(self, model: str):
        super().__init__(model)
        self.__device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f'Using device: {self.__device}', extra={'type':'info'})
        self.__model, self.__preprocess, self.__tokenizer = self.__load_model(model)



    @torch.amp.autocast('cuda')
    @torch.no_grad()
    @torch.inference_mode()
    def bulk_vectorize_text(self, texts: List[str]) -> np.ndarray:
        tokens = self.__tokenizer(texts).to(self.__device)
        vectors = self.__model.encode_text(tokens, normalize=True)
        return vectors.cpu().numpy()
    
    @torch.amp.autocast('cuda')
    @torch.no_grad()
    @torch.inference_mode()
    def bulk_vectorize_img(self, images: List[Image.Image]) -> np.ndarray:
        images = torch.stack([self.__preprocess(image) for image in images]).to(self.__device)
        vectors = self.__model.encode_image(images, normalize=True)
        return vectors.cpu().numpy()
