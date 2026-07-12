import json
from pathlib import Path

from project_auditor.core.infrastructure.detectors import (
    AngularDetector,
    AspNetDetector,
    CicdDetector,
    DockerDetector,
    ElectronDetector,
    FlutterDetector,
    GitDetector,
    NodeDetector,
    PythonDetector,
    QtDetector,
    ReactDetector,
    UnityDetector,
)


def write_package_json(root: Path, deps: dict[str, str]) -> None:
    (root / "package.json").write_text(json.dumps({"dependencies": deps}))


def test_git_detector_finds_git_dir(tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()
    assert GitDetector().detect(tmp_path) is not None


def test_git_detector_absent(tmp_path: Path) -> None:
    assert GitDetector().detect(tmp_path) is None


def test_docker_detector_finds_dockerfile(tmp_path: Path) -> None:
    (tmp_path / "Dockerfile").write_text("FROM python:3.13")
    assert DockerDetector().detect(tmp_path) is not None


def test_cicd_detector_finds_github_workflow(tmp_path: Path) -> None:
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text("name: CI")
    result = CicdDetector().detect(tmp_path)
    assert result is not None
    assert ".github/workflows/ci.yml" in result.evidence


def test_node_detector_finds_package_json(tmp_path: Path) -> None:
    write_package_json(tmp_path, {})
    assert NodeDetector().detect(tmp_path) is not None


def test_react_detector_requires_react_dependency(tmp_path: Path) -> None:
    write_package_json(tmp_path, {"react": "^18.0.0"})
    assert ReactDetector().detect(tmp_path) is not None


def test_react_detector_absent_without_dependency(tmp_path: Path) -> None:
    write_package_json(tmp_path, {"vue": "^3.0.0"})
    assert ReactDetector().detect(tmp_path) is None


def test_angular_detector_finds_angular_json(tmp_path: Path) -> None:
    (tmp_path / "angular.json").write_text("{}")
    assert AngularDetector().detect(tmp_path) is not None


def test_electron_detector_requires_electron_dependency(tmp_path: Path) -> None:
    write_package_json(tmp_path, {"electron": "^30.0.0"})
    assert ElectronDetector().detect(tmp_path) is not None


def test_python_detector_finds_pyproject(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'")
    assert PythonDetector().detect(tmp_path) is not None


def test_python_detector_falls_back_to_py_files(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("print('hi')")
    assert PythonDetector().detect(tmp_path) is not None


def test_unity_detector_requires_both_markers(tmp_path: Path) -> None:
    (tmp_path / "Assets").mkdir()
    assert UnityDetector().detect(tmp_path) is None
    (tmp_path / "ProjectSettings").mkdir()
    assert UnityDetector().detect(tmp_path) is not None


def test_qt_detector_finds_pro_file(tmp_path: Path) -> None:
    (tmp_path / "app.pro").write_text("TEMPLATE = app")
    assert QtDetector().detect(tmp_path) is not None


def test_aspnet_detector_finds_web_csproj(tmp_path: Path) -> None:
    (tmp_path / "App.csproj").write_text(
        '<Project Sdk="Microsoft.NET.Sdk.Web"></Project>'
    )
    assert AspNetDetector().detect(tmp_path) is not None


def test_aspnet_detector_ignores_non_web_csproj(tmp_path: Path) -> None:
    (tmp_path / "Lib.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk"></Project>')
    assert AspNetDetector().detect(tmp_path) is None


def test_flutter_detector_finds_pubspec(tmp_path: Path) -> None:
    (tmp_path / "pubspec.yaml").write_text("name: my_app\nflutter:\n  uses-material-design: true\n")
    assert FlutterDetector().detect(tmp_path) is not None
