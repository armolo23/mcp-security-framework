"""
MCP Security Framework Setup Configuration

Installation script for the MCP Security Framework, a comprehensive platform
for testing and defending against prompt injection attacks in MCP-enabled agents.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

# Define package metadata
setup(
    name="mcp-security-framework",
    version="1.0.0",
    author="MCP Security Research Team",
    author_email="",
    description="A comprehensive security framework for testing and defending against MCP prompt injection attacks",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/mcp-security-framework",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/mcp-security-framework/issues",
        "Documentation": "https://github.com/yourusername/mcp-security-framework/tree/main/docs",
        "Source Code": "https://github.com/yourusername/mcp-security-framework",
    },

    # Package discovery
    packages=find_packages(exclude=["tests*", "docs*", "scripts*", "results*"]),

    # Python version requirement
    python_requires=">=3.8",

    # Dependencies
    install_requires=[
        # Core dependencies (minimal for basic functionality)
        "jsonlines>=3.0.0",
    ],

    # Optional dependencies for advanced features
    extras_require={
        "attack": [
            "numpy>=1.21.0",
            "pandas>=1.3.0",
            "sentence-transformers>=2.2.0",
            "scikit-learn>=1.0.0",
            "matplotlib>=3.5.0",
            "seaborn>=0.11.0",
        ],
        "production": [
            "requests>=2.28.0",
            "python-dotenv>=0.21.0",
            "pyyaml>=6.0",
        ],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "pytest-asyncio>=0.20.0",
            "black>=22.0.0",
            "isort>=5.11.0",
            "flake8>=5.0.0",
            "mypy>=0.990",
            "pylint>=2.15.0",
            "pre-commit>=3.0.0",
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.2.0",
        ],
        "all": [
            "numpy>=1.21.0",
            "pandas>=1.3.0",
            "sentence-transformers>=2.2.0",
            "scikit-learn>=1.0.0",
            "matplotlib>=3.5.0",
            "seaborn>=0.11.0",
            "requests>=2.28.0",
            "python-dotenv>=0.21.0",
            "pyyaml>=6.0",
        ],
    },

    # Entry points for command-line scripts
    entry_points={
        "console_scripts": [
            "mcp-simulate=01_core_simulation.src.simulate_agent:main",
            "mcp-test-attacks=02_attack_framework.framework.run_complete_test:main",
            "mcp-demo=demonstrations.proof_of_concept:main",
        ],
    },

    # Package data
    package_data={
        "01_core_simulation": ["data/**/*"],
        "02_attack_framework": ["mutations/baseline_attack.md"],
        "demonstrations": ["live_demo/**/*"],
    },

    # Include package data
    include_package_data=True,

    # Classifiers for PyPI
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Security",
        "Topic :: Software Development :: Testing",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Natural Language :: English",
    ],

    # Keywords for discovery
    keywords=[
        "security",
        "mcp",
        "model-context-protocol",
        "prompt-injection",
        "ai-security",
        "llm-security",
        "vulnerability-testing",
        "defense-mechanisms",
        "security-research",
    ],

    # Minimum setuptools version
    setup_requires=["setuptools>=45.0"],
)