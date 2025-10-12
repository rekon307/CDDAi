from pathlib import Path


def test_execution_package_scaffold() -> None:
    """Ensure the execution package exists for future implementations."""
    assert Path("src/cddai/execution").is_dir()
    assert Path("src/cddai/execution/__init__.py").is_file()


def test_requirements_pin_core_dependencies() -> None:
    """Verify required dependencies are pinned in requirements.txt."""
    requirements = Path("requirements.txt").read_text().splitlines()
    assert "pexpect==4.9.0" in requirements
    assert "pytest==7.4.3" in requirements


def test_gitignore_excludes_virtualenv() -> None:
    """Check that .gitignore prevents committing virtual environment artifacts."""
    gitignore = Path(".gitignore").read_text()
    assert ".venv/" in gitignore
