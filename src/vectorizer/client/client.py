from __future__ import annotations

from typing import List, Optional

import grpc
import numpy as np
from numpy.typing import NDArray

from vectorizer.api.v1.vectorizer_pb2 import Image, ImageList, TextList, Vector, VectorList
from vectorizer.api.v1.vectorizer_pb2_grpc import VectorizerStub


class VectorizerClient:

    def __init__(self, target: str, insecure: bool = True) -> None:
        self._target = target
        self._insecure = insecure
        self._channel: Optional[grpc.Channel] = None
        self._stub: Optional[VectorizerStub] = None

    def __enter__(self) -> VectorizerClient:
        self.connect()
        return self

    def __exit__(self, *args) -> None:
        self.close()

    def connect(self) -> None:
        if self._insecure:
            self._channel = grpc.insecure_channel(self._target)
        else:
            self._channel = grpc.secure_channel(self._target, grpc.local_channel_credentials())
        self._stub = VectorizerStub(self._channel)

    def close(self) -> None:
        if self._channel is not None:
            self._channel.close()
            self._channel = None
            self._stub = None

    def bulk_vectorize_text(self, texts: List[str]) -> NDArray[np.float32]:
        if self._stub is None:
            raise RuntimeError("client not connected, call connect() or use context manager")
        res: VectorList = self._stub.BulkVectorizeText(TextList(texts=texts)) # pyright: ignore[reportInvalidTypeForm]
        return np.array([list(v.vector) for v in res.vectors], dtype=np.float32)

    def bulk_vectorize_image(self, images: List[bytes]) -> NDArray[np.float32]:
        if self._stub is None:
            raise RuntimeError("client not connected, call connect() or use context manager")
        res: VectorList = self._stub.BulkVectorizeImage( # pyright: ignore[reportInvalidTypeForm]
            ImageList(images=[Image(image=b) for b in images])
        )
        return np.array([list(v.vector) for v in res.vectors], dtype=np.float32)
