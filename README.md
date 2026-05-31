
# Vectorizer

A gRPC inference server that embeds text and images into fixed-dimensional vectors using OpenCLIP models.

## Overview

```
┌──────────┐     gRPC     ┌──────────────────┐
│  client   │ ──────────▶ │  vectorizerd      │
│  (Python) │ ◀────────── │  (gRPC server)   │
└──────────┘             └──────────────────┘
```

The server loads a CLIP model (e.g. ViT-B-16, ViT-bigG-14) and exposes two RPCs — one for text, one for image — each returning normalized 512–1280‑dimensional embedding vectors.

![Architecture](assets/Vectorizer.png)

---

## Quick Start

### 1. Install

```bash
uv/_ pip install -e src/
```

### 2. Run the server

```bash
vectorizer run -p 50051 -w 4 -m 'ViT-B-16$laion400m_e31'
```

Or with a config file:

```bash
vectorizer run -c assets/config.yaml
```

### 3. Infer from Python

```python
from vectorizer.client import VectorizerClient

with VectorizerClient("[::]:50051") as client:
    # Text
    vecs = client.bulk_vectorize_text(["a cat", "a dog"])
    print(vecs.shape)  # (2, 512)

    # Image
    with open("photo.jpg", "rb") as f:
        vecs = client.bulk_vectorize_image([f.read()])
    print(vecs.shape)  # (1, 512)
```

---

## Proto API

```protobuf
package vectorizer;

service Vectorizer {
  rpc BulkVectorizeText  (TextList)  returns (VectorList);
  rpc BulkVectorizeImage (ImageList) returns (VectorList);
}
```

| RPC | Input | Output | Description |
|---|---|---|---|
| `BulkVectorizeText` | `TextList { repeated string texts }` | `VectorList` | Embed a batch of strings |
| `BulkVectorizeImage` | `ImageList { repeated Image images }` | `VectorList` | Embed a batch of raw image bytes |

Both return `VectorList { repeated Vector vectors }` where each `Vector` is `repeated float vector`.

![Sequence diagram](src/images/sequence.png)

---

## Server

### CLI

```
vectorizer run [options]

  -c, --config         Path to YAML config file
  -p, --port           Port to listen on     (default: 50051)
  -w, --num-workers    ThreadPool workers    (default: 4)
  -m, --model          CLIP model name       (default: ViT-B-16$laion400m_e31)
```

### Configuration

All fields are optional; CLI flags override file values.

```yaml
# assets/config.yaml
grpc:
  listen_port: 50051
  num_workers: 4
vectorizer:
  model: "ViT-B-16$laion400m_e31"
```

### Docker

```bash
docker compose up
```

The default `docker-compose.yml` runs `ViT-bigG-14` on port `5563`.

---

## Client

The Python client wraps the generated gRPC stub and returns numpy arrays.

```python
from vectorizer.client import VectorizerClient

# Context manager (auto-connect / close)
with VectorizerClient("localhost:50051") as client:
    vectors = client.bulk_vectorize_text(["hello"])

# Or manual lifecycle
client = VectorizerClient("localhost:50051")
client.connect()
try:
    vectors = client.bulk_vectorize_image([image_bytes])
finally:
    client.close()
```

### Standalone inference script

```bash
python src/vectorizer/client/infer.py
```

Reads `sample.jpg` from the client directory, calls the API, and prints the embedding vector to stdout.

---

## Project Structure

```
src/
├── vectorizer/
│   ├── __init__.py
│   ├── cmd.py                  # CLI entrypoint
│   ├── server.py               # Server bootstrap (Config object)
│   ├── server_old.py              # Server bootstrap (raw arguments)
│   ├── api/v1/
│   │   ├── vectorizer.proto    # Proto definition
│   │   ├── vectorizer_pb2.py   # Generated protobuf code
│   │   └── vectorizer_pb2_grpc.py  # Generated gRPC code
│   ├── client/
│   │   ├── __init__.py
│   │   ├── client.py           # Client implementation
│   │   ├── infer.py            # Inference example
│   │   ├── sample.jpg          # Sample image for testing
│   │   └── vector.npy          # Saved embedding output
│   ├── config/
│   │   ├── config.py           # Config dataclasses
│   │   ├── reader.py           # YAML config reader
│   │   └── settings.py         # Wiring (servicer → adder)
│   ├── servicer/v1/
│   │   └── vectorizer.py       # gRPC servicer implementation
│   ├── util/
│   │   └── logging.py          # JSON file logger
│   └── vectorizer/
│       ├── vectorizer.py       # Abstract base class
│       └── open_clip.py        # OpenCLIP implementation
├── Dockerfile
└── requirements.txt
```

---

## Regenerating Proto Stubs

```bash
python -m grpc_tools.protoc \
  -I src \
  --python_out=src \
  --grpc_python_out=src \
  src/vectorizer/api/v1/vectorizer.proto
```

The `-I src` flag is important — it produces correct package-qualified imports in the generated `_grpc.py` file.

---

## Model Zoo

The `$` delimiter separates model name from pretrained weights:

| Model string | Output dim |
|---|---|
| `ViT-B-16$laion400m_e31` | 512 |
| `ViT-B-32$laion400m_e32` | 512 |
| `ViT-L-14$laion400m_e32` | 768 |
| `ViT-bigG-14$laion2b_s39b_b160k` | 1280 |

See [open-clip-torch model listing](https://github.com/mlfoundations/open_clip) for the full catalogue.
