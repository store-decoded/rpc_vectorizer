FROM pytorch/pytorch:1.13.0-cuda11.6-cudnn8-devel

ENV http_proxy http://185.240.151.154:8080
ENV https_proxy http://185.240.151.154:8080
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy source code
COPY . .
RUN mkdir -p /etc/img2vec
ARG VERSION=0.0.0
ENV VERSION=${VERSION}
RUN pip install -e .

RUN chmod +x ./runserver.sh

RUN unset http_proxy https_proxy

ENTRYPOINT ./runserver.sh
