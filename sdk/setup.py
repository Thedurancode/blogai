from setuptools import setup, find_packages

setup(
    name="blogai-agent",
    version="0.1.0",
    description="BlogAI Agent SDK — Python library for AI agents to manage a blog",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.27.0",
    ],
    extras_require={
        "cli": ["click>=8.0"],
        "all": ["click>=8.0", "httpx>=0.27.0"],
    },
    python_requires=">=3.10",
    author="BlogAI",
    url="https://github.com/Thedurancode/blogai",
)
