import os

from setuptools import setup, find_packages

name = 'vectorizer'
version = os.getenv('VERSION', '0.0.1')
description = 'Text2Vec gRPC service'
url = 'https://github.com/store-decoded/rpc_vectorizer'
author = 'Decoded'
author_email = 'hahsempourian.a@gmail.com'


with open('requirements.txt') as f:
    requirements = f.read().splitlines()

setup(
    name=name,
    version=version,
    description=description,

    url=url,
    author=author,
    author_email=author_email,

    packages=find_packages(),
    install_requires=requirements,

    classifiers=[
        'Intended Audience :: Developers',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
    ],

    entry_points={
        'console_scripts': [f'{name}={name}.cmd:main'],
    },
)
