import pkg_resources

from vectorizer import __version__
from vectorizer.api.v1 import vectorizer_pb2_grpc as pb2_grpc
from vectorizer.servicer.v1.vectorizer import VectorizerService

PROJECT_PROG = pkg_resources.get_distribution('vectorizer').project_name
PROJECT_VERSION = __version__
PROJECT_DESCRIPTION = 'Vectorizer gRPC service'

SERVICER_ADDER = pb2_grpc.add_VectorizerServicer_to_server
SERVICE = VectorizerService
