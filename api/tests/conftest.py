from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from api.main import create_app


@pytest.fixture()
def app_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    font_path = Path(__file__).resolve().parents[1] / "SimHei.ttf"
    paths = {
        "data_dir": tmp_path / "uploaded_data",
        "static_dir": tmp_path / "static",
        "downloads_dir": tmp_path / "downloads",
        "font_path": font_path,
    }
    monkeypatch.setenv("APP_DATA_DIR", str(paths["data_dir"]))
    monkeypatch.setenv("APP_STATIC_DIR", str(paths["static_dir"]))
    monkeypatch.setenv("APP_DOWNLOAD_DIR", str(paths["downloads_dir"]))
    monkeypatch.setenv("APP_FONT_PATH", str(paths["font_path"]))
    monkeypatch.setenv("APP_CORS_ORIGINS", "*")
    return paths


@pytest.fixture()
def client(app_paths: dict[str, Path]) -> TestClient:
    app = create_app()
    return TestClient(app)
