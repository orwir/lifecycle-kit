import pytest
from lifecycle.config import ConfigError, load, parse


def test_defaults_when_the_file_is_empty(tmp_path):
    (tmp_path / ".lifecycle.toml").write_text("", encoding="utf-8")
    config = load(tmp_path)
    assert config.integration == "main" and config.dropped == ()
    assert config.board_owner is None and config.gate == () and config.release_workflow is None


def test_the_release_workflow_is_named_by_its_file(tmp_path):
    config = parse({"release": {"workflow": "release.yml"}}, tmp_path)
    assert config.release_workflow == "release.yml"
    assert config.as_dict()["release"] == {"workflow": "release.yml"}
    with pytest.raises(ConfigError, match="'file'"):
        parse({"release": {"file": "release.yml"}}, tmp_path)


def test_found_from_a_subdirectory(tmp_path):
    (tmp_path / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "next"\n', encoding="utf-8"
    )
    (tmp_path / "a" / "b").mkdir(parents=True)
    config = load(tmp_path / "a" / "b")
    assert config.root == tmp_path.resolve() and config.integration == "next"


def test_a_typo_fails_loudly(tmp_path):
    with pytest.raises(ConfigError, match="protcted"):
        parse({"branches": {"protcted": "main"}}, tmp_path)


def test_a_key_the_kit_dropped_is_read_past_and_listed(tmp_path):
    """A repository not yet moved onto 1.0 still runs, and doctor names what to delete."""
    (tmp_path / ".lifecycle.toml").write_text(
        '[branches]\nintegration = "main"\nprotected = "master"\n\n'
        '[gate]\ncommands = ["pytest"]\ntargeted = "pytest {tests}"\n\n'
        '[suite]\ntests = ["tests"]\n\n[context]\nfiles = ["AGENTS.md"]\n\n'
        '[review]\nallow = ["ruff check"]\n\n[review.lenses.person-facing]\npaths = ["web/"]\n\n'
        '[templates]\n"ideas_home_template.md" = "AGENTS.md"\n\n[guides]\npath = "docs/guides"\n',
        encoding="utf-8",
    )
    config = load(tmp_path)
    assert config.gate == ("pytest",)
    assert config.dropped == (
        "[context]",
        "[guides]",
        "[review]",
        "[suite]",
        "[templates]",
        "[branches] protected",
        "[gate] targeted",
    )
    assert set(config.as_dict()) == {"root", "branches", "board", "gate", "release"}


def test_a_key_no_release_had_fails_beside_a_dropped_one(tmp_path):
    with pytest.raises(ConfigError, match="'lenses'"):
        parse({"suite": {"tests": ["t"]}, "lenses": {}}, tmp_path)


def test_a_board_needs_owner_and_number(tmp_path):
    with pytest.raises(ConfigError, match="owner and number"):
        parse({"board": {"owner": "orwir"}}, tmp_path)


def test_commands_must_be_strings(tmp_path):
    with pytest.raises(ConfigError, match="list of strings"):
        parse({"gate": {"commands": "pytest"}}, tmp_path)


def test_no_file_is_no_config(tmp_path):
    assert load(tmp_path) is None
