from setuptools import setup, find_packages

setup(
    name="gesture-control",
    version="1.0.0",
    description="Real-time hand tracking and gesture recognition system for desktop control",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    license="MIT",
    python_requires=">=3.11",
    packages=find_packages(where=".", include=["gesture_control*"]),
    package_dir={"": "."},
    install_requires=[
        "mediapipe>=0.10.9",
        "opencv-python>=4.9.0.80",
        "numpy>=1.26.0",
        "pyautogui>=0.7.5",
        "pydantic>=2.5.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "ruff>=0.1.0",
        ],
    },
)