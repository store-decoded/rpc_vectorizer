import logging
from pythonjsonlogger import jsonlogger

logging.basicConfig(format='%(asctime)-15s %(message)s')



level = logging.INFO


def getLogger(name):
    formatter = jsonlogger.JsonFormatter()
    json_handler = logging.FileHandler(filename='Logs.json')
    json_handler.setFormatter(formatter)
    result = logging.getLogger(name)
    result.setLevel(level)
    result.addHandler(json_handler)
    return result
