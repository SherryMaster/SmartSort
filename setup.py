"""
Setup configuration for SmartSort package.
Enables installation via: pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="smartsort",
    version="1.0.0",
    author="Developer",
    description="Automated file organization utility for desktop",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "customtkinter>=5.2.0",
        "watchdog>=3.0.0",
        "Pillow>=10.1.0",
        "pyaml>=23.12.0",
        "python-lucide>=0.2.24",
        "CairoSVG>=2.7.0",
    ],
    entry_points={
        "console_scripts": [
            "smartsort=src.main:run_app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: System :: Systems Administration",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
)