import grpc
import PIL
from PIL import Image as pi
import io

from vectorizer.api.v1.vectorizer_pb2 import Vector, VectorList, Text, TextList, Image, ImageList
from vectorizer.api.v1.vectorizer_pb2_grpc import VectorizerServicer
from vectorizer.vectorizer.vectorizer import Vectorizer


class VectorizerService(VectorizerServicer):

    def __init__(self, vectorizer: Vectorizer):
        self.__vectorizer = vectorizer

    def BulkVectorizeText(self, request: TextList, context: grpc.ServicerContext) -> VectorList: # type: ignore
        vs = self.__vectorizer.bulk_vectorize_text(request.texts)
        return VectorList(vectors=[Vector(vector=v) for v in vs])
    
    def BulkVectorizeImage(self, request: ImageList, context: grpc.ServicerContext) -> VectorList: # type: ignore
        try:
            vs = self.__vectorizer.bulk_vectorize_img([pi.open(io.BytesIO(i.image)) for i in request.images])
            return VectorList(vectors=[Vector(vector=v) for v in vs])
        except PIL.UnidentifiedImageError as e:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, f'invalid image type: {e}')
        except Exception as e:
            context.abort(grpc.StatusCode.UNKNOWN, f'unknown error: {e}')
    
