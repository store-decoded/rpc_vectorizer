from pathlib import Path

import numpy as np

from vectorizer.client import VectorizerClient

target = "[::]:50051"
img_path = Path(__file__).with_name("sample.jpg")
img_bytes = img_path.read_bytes()

with VectorizerClient(target) as client:
    vec = client.bulk_vectorize_image([img_bytes])

print(np.array2string(vec, precision=8, suppress_small=True))
