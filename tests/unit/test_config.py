"""
Unit tests for configuration module (Story 0.1 - Review Follow-up)

Tests configuration path resolution, environment variable handling, and error conditions.
"""

import os
import platform
from pathlib import Path
from unittest.mock import patch

import pytest

from cddai import config


class TestGetCddaExecutablePath:
    """Tests for get_cdda_executable_path function."""

    def test_returns_project_local_path_when_exists(self, tmp_path, monkeypatch):
        """Test that function returns project-local CDDA path when it exists."""
        # Create mock CDDA structure
        if platform.system() == "Darwin":
            cdda_dir = tmp_path / "cdda" / "Cataclysm.app" / "Contents" / "Resources"
            cdda_dir.mkdir(parents=True)
            cdda_exe = cdda_dir / "cataclysm"
            cdda_exe.touch()
            cdda_exe.chmod(0o755)
        else:  # Linux
            cdda_dir = tmp_path / "cdda"
            cdda_dir.mkdir(parents=True)
            cdda_exe = cdda_dir / "cataclysm-tiles"
            cdda_exe.touch()
            cdda_exe.chmod(0o755)

        # Mock PROJECT_ROOT to point to tmp_path
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function
        result = config.get_cdda_executable_path()

        # Assert returns valid path
        assert result.exists()
        assert result.is_file()

    def test_raises_filenotfounderror_when_cdda_missing(self, tmp_path, monkeypatch):
        """Test that function raises FileNotFoundError when CDDA directory doesn't exist."""
        # Mock PROJECT_ROOT to point to tmp_path with no CDDA
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function and expect FileNotFoundError
        with pytest.raises(FileNotFoundError) as exc_info:
            config.get_cdda_executable_path()

        # Assert error message is helpful
        assert "CDDA executable not found" in str(exc_info.value)
        assert "setup_cdda.py" in str(exc_info.value)

    def test_uses_env_var_when_set_and_valid(self, tmp_path, monkeypatch):
        """Test that CDDA_PATH environment variable takes precedence when valid."""
        # Create custom CDDA location
        custom_cdda = tmp_path / "custom" / "cataclysm"
        custom_cdda.parent.mkdir(parents=True)
        custom_cdda.touch()

        # Set environment variable
        monkeypatch.setenv("CDDA_PATH", str(custom_cdda))

        # Call function
        result = config.get_cdda_executable_path()

        # Assert returns custom path
        assert result == custom_cdda

    def test_raises_filenotfounderror_when_env_var_invalid(self, monkeypatch):
        """Test that function raises FileNotFoundError when CDDA_PATH points to non-existent path."""
        # Set environment variable to invalid path
        invalid_path = "/nonexistent/path/to/cdda"
        monkeypatch.setenv("CDDA_PATH", invalid_path)

        # Call function and expect FileNotFoundError
        with pytest.raises(FileNotFoundError) as exc_info:
            config.get_cdda_executable_path()

        # Assert error message mentions env var
        assert "CDDA_PATH" in str(exc_info.value)
        assert invalid_path in str(exc_info.value)

    @patch("platform.system")
    def test_raises_notimplementederror_on_unsupported_platform(self, mock_system, tmp_path, monkeypatch):
        """Test that function raises NotImplementedError on unsupported platforms."""
        # Mock unsupported platform
        mock_system.return_value = "Windows"
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function and expect NotImplementedError
        with pytest.raises(NotImplementedError) as exc_info:
            config.get_cdda_executable_path()

        # Assert error message mentions platform
        assert "Unsupported platform" in str(exc_info.value)
        assert "Windows" in str(exc_info.value)


class TestGetCddaDataDir:
    """Tests for get_cdda_data_dir function."""

    def test_returns_project_local_data_dir_when_exists(self, tmp_path, monkeypatch):
        """Test that function returns project-local CDDA data directory when it exists."""
        # Create mock CDDA data structure
        if platform.system() == "Darwin":
            data_dir = tmp_path / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "data"
        else:  # Linux
            data_dir = tmp_path / "cdda" / "data"

        data_dir.mkdir(parents=True)
        (data_dir / "json").mkdir()

        # Mock PROJECT_ROOT
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function
        result = config.get_cdda_data_dir()

        # Assert returns valid data directory
        assert result.exists()
        assert result.is_dir()
        assert result == data_dir

    def test_raises_filenotfounderror_when_data_dir_missing(self, tmp_path, monkeypatch):
        """Test that function raises FileNotFoundError when data directory doesn't exist."""
        # Mock PROJECT_ROOT to point to tmp_path with no data dir
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function and expect FileNotFoundError
        with pytest.raises(FileNotFoundError) as exc_info:
            config.get_cdda_data_dir()

        # Assert error message is helpful
        assert "data directory not found" in str(exc_info.value)
        assert "setup_cdda.py" in str(exc_info.value)

    def test_uses_env_var_for_app_bundle(self, tmp_path, monkeypatch):
        """Test that CDDA_PATH env var is used to derive data directory for app bundles."""
        # Create custom CDDA app bundle structure
        app_bundle = tmp_path / "Custom.app"
        data_dir = app_bundle / "Contents" / "Resources" / "data"
        data_dir.mkdir(parents=True)

        # Set environment variable
        monkeypatch.setenv("CDDA_PATH", str(app_bundle))

        # Call function
        result = config.get_cdda_data_dir()

        # Assert returns data directory from custom location
        assert result == data_dir

    def test_raises_filenotfounderror_when_env_var_data_missing(self, tmp_path, monkeypatch):
        """Test that function raises FileNotFoundError when CDDA_PATH is set but data dir doesn't exist."""
        # Create custom CDDA location without data directory
        custom_cdda = tmp_path / "custom" / "cataclysm"
        custom_cdda.parent.mkdir(parents=True)
        custom_cdda.touch()

        # Set environment variable
        monkeypatch.setenv("CDDA_PATH", str(custom_cdda))

        # Call function and expect FileNotFoundError
        with pytest.raises(FileNotFoundError) as exc_info:
            config.get_cdda_data_dir()

        # Assert error message mentions data directory
        assert "data directory not found" in str(exc_info.value)

    @patch("platform.system")
    def test_raises_notimplementederror_on_unsupported_platform(self, mock_system, tmp_path, monkeypatch):
        """Test that function raises NotImplementedError on unsupported platforms."""
        # Mock unsupported platform
        mock_system.return_value = "Windows"
        monkeypatch.setattr(config, "PROJECT_ROOT", tmp_path)

        # Call function and expect NotImplementedError
        with pytest.raises(NotImplementedError) as exc_info:
            config.get_cdda_data_dir()

        # Assert error message mentions platform
        assert "Unsupported platform" in str(exc_info.value)


class TestConfigConstants:
    """Tests for config module constants."""

    def test_default_cdda_path_exists(self):
        """Test that DEFAULT_CDDA_PATH constant is defined."""
        assert hasattr(config, "DEFAULT_CDDA_PATH")
        assert isinstance(config.DEFAULT_CDDA_PATH, Path)

    def test_project_root_exists(self):
        """Test that PROJECT_ROOT constant is defined."""
        assert hasattr(config, "PROJECT_ROOT")
        assert isinstance(config.PROJECT_ROOT, Path)

    def test_public_api_exports(self):
        """Test that public API is properly exported."""
        assert "get_cdda_executable_path" in config.__all__
        assert "get_cdda_data_dir" in config.__all__
        assert "DEFAULT_CDDA_PATH" in config.__all__
        assert "PROJECT_ROOT" in config.__all__
