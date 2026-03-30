#!/usr/bin/env python3
"""Setup configuration for PixelWatchUtils."""

from setuptools import setup, find_packages
from pathlib import Path

project_dir = Path(__file__).parent
long_description = (project_dir / "README.md").read_text(encoding="utf-8")
requirements = (project_dir / "requirements.txt").read_text(encoding="utf-8").splitlines()

setup(
    name="pixelwatchutils",
    version="1.0.0",
    author="PixelWatchUtils Contributors",
    author_email="contributors@pixelwatchutils.io",
    description="Cross-chain cryptocurrency utility for monitoring token data and liquidity",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/pixelwatchutils/pixelwatchutils",
    project_urls={
        "Bug Tracker": "https://github.com/pixelwatchutils/pixelwatchutils/issues",
        "Documentation": "https://pixelwatchutils.readthedocs.io",
        "Source Code": "https://github.com/pixelwatchutils/pixelwatchutils",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Natural Language :: English",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Office/Business :: Financial :: Investment",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "pixelwatchutils=src.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)