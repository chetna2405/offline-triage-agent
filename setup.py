# setup.py (for pip installation)
from setuptools import setup, find_packages

setup(
    name="offline-triage-agent",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "streamlit>=1.28.0",
        "onnxruntime>=1.16.0",
        "transformers>=4.35.0",
        "torch>=2.0.0",
        "whisper-timestamped>=1.14.0",
        "langchain>=0.1.0",
        "sentence-transformers>=2.2.2",
        "pydub>=0.25.1",
        "sounddevice>=0.4.6",
    ],
    entry_points={
        'console_scripts': [
            'triage-agent=app:main',
        ],
    },
    python_requires='>=3.8',
)