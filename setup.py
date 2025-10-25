#!/usr/bin/env python
"""
Setup script for n8n Workflow Test Harness
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")
else:
    long_description = "n8n Workflow Test Harness - Automated testing framework for n8n workflows"

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
if requirements_file.exists():
    requirements = []
    with open(requirements_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Skip comments and empty lines
            if line and not line.startswith('#'):
                requirements.append(line)
else:
    requirements = [
        'pytest>=7.4.0',
        'requests>=2.31.0',
        'pydantic>=2.0.0',
        'python-dotenv>=1.0.0',
        'tenacity>=8.2.0',
    ]

setup(
    name="n8n-test-harness",
    version="1.0.0",
    description="Automated testing framework for n8n workflows",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/your-org/n8n-test-harness",
    license="MIT",
    
    # Package configuration
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    
    # Python version requirement
    python_requires=">=3.9",
    
    # Dependencies
    install_requires=requirements,
    
    # Optional dependencies
    extras_require={
        'dev': [
            'black>=23.7.0',
            'flake8>=6.1.0',
            'mypy>=1.5.0',
            'pylint>=2.17.0',
            'isort>=5.12.0',
            'pytest-watch>=4.2.0',
        ],
        'google': [
            'gspread>=5.10.0',
            'oauth2client>=4.1.3',
            'google-auth>=2.22.0',
        ],
        'reporting': [
            'allure-pytest>=2.13.0',
            'pytest-json-report>=1.5.0',
        ],
        'all': [
            'black>=23.7.0',
            'flake8>=6.1.0',
            'mypy>=1.5.0',
            'gspread>=5.10.0',
            'allure-pytest>=2.13.0',
        ]
    },
    
    # Entry points for command-line scripts
    entry_points={
        'console_scripts': [
            'n8n-test=src.cli:main',
        ],
    },
    
    # Package metadata
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Quality Assurance",
    ],
    
    # Keywords
    keywords="n8n workflow automation testing pytest api",
    
    # Include package data
    include_package_data=True,
    
    # Zip safe
    zip_safe=False,
)