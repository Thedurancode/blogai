from setuptools import setup

setup(
    name="blogai-cli",
    version="0.1.0",
    description="BlogAI CLI — manage your AI-powered blog from the command line",
    py_modules=["blogai_cli"],
    install_requires=[
        "click>=8.0",
        "blogai-agent>=0.1.0",
    ],
    entry_points={
        "console_scripts": [
            "blogai=blogai_cli:cli",
        ],
    },
    python_requires=">=3.10",
    author="BlogAI",
    url="https://github.com/Thedurancode/blogai",
)
