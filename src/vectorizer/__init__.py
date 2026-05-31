from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version('vectorizer')
except PackageNotFoundError:
    __version__ = 'local'
