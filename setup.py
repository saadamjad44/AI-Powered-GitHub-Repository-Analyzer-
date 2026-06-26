from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="repordar",
    version="1.0.0",
    author="RepoRadar",
    author_email="support@repordar.dev",
    description="AI-powered GitHub repository analyzer",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://repordar.dev",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "typer>=0.12.0",
        "rich>=13.7.0",
        "PyGithub>=2.3.0",
        "python-dotenv>=1.0.0",
        "openai>=1.30.0",
        "reportlab>=4.2.0",
        "requests>=2.31.0",
    ],
    entry_points={
        "console_scripts": [
            "repordar=repordar.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    keywords="github, analyzer, code-quality, security, cli",
)
