from pathlib import Path

from setuptools import find_packages, setup


BASE_DIR = Path(__file__).parent
REQUIREMENTS = (BASE_DIR / "requirements.txt").read_text(encoding="utf-8").splitlines()

setup(
    name="text2sql-analytics",
    version="1.0.0",
    description="Production-ready Text2SQL analytics system with secure query execution",
    author="",
    packages=find_packages(exclude=("tests", "tests.*")),
    python_requires=">=3.10",
    install_requires=[line for line in REQUIREMENTS if line and not line.startswith("#")],
)
