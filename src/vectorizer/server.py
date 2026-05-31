from concurrent import futures
from threading import Event
import grpc
import signal
from vectorizer.config.config import Config
from vectorizer.config import settings
from vectorizer.vectorizer.open_clip import OpenClipVectorizer
from vectorizer.util import getLogger

logger = getLogger(__name__)



class GracefulKiller:

    def __init__(self):
        self.__event = Event()
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, self.__exit_gracefully)

    def __exit_gracefully(self, signum, frame):
        self.__event.set()

    def wait(self):
        self.__event.wait()

def serve(config: Config):
    logger.info('starting server', extra={'type':'info'})

    killer = GracefulKiller()

    logger.info(f'loading the model: {config.vectorizer.model}', extra={'type':'info'})
    OpenClipVectorizer.load(config.vectorizer.model)
    logger.info('model loaded', extra={'type':'info'})

    vectorizer = OpenClipVectorizer(config.vectorizer.model)

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=config.grpc.num_workers))
    settings.SERVICER_ADDER(settings.SERVICE(vectorizer), server)

    listen_addr = f'[::]:{config.grpc.listen_port}'
    server.add_insecure_port(listen_addr)
    server.start()

    logger.info(f'started server on {listen_addr}', extra={'type':'info'})

    killer.wait()
    logger.info('stopping server', extra={'type':'info'})
    server.stop(0)
