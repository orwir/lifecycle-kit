import pytest
from lifecycle.config import ConfigError, Lens, load, parse


def test_defaults_when_the_file_is_empty(tmp_path):
    (tmp_path / ".lifecycle.toml").write_text("", encoding="utf-8")
    config = load(tmp_path)
    assert config.integration == "main"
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


def test_an_integration_branch_left_unquoted_is_refused(tmp_path):
    """As a number it equals no branch's name, so a checkpoint went onto the branch and tidy
    deleted it."""
    (tmp_path / ".lifecycle.toml").write_text("[branches]\nintegration = 2.0\n", encoding="utf-8")
    with pytest.raises(ConfigError, match=r"\[branches\] integration must be text in quotes"):
        load(tmp_path)


def test_a_typo_fails_loudly(tmp_path):
    with pytest.raises(ConfigError, match="protcted"):
        parse({"branches": {"protcted": "main"}}, tmp_path)


def test_lens_tables_are_read_with_their_paths_and_reads(tmp_path):
    config = parse(
        {
            "review": {
                "lenses": {
                    "person-facing": {"paths": ["web/", "i18n/"], "read": ["design.md"]},
                    "model-facing": {"paths": ["prompts/"]},
                }
            }
        },
        tmp_path,
    )
    assert config.lenses == {
        "person-facing": Lens(paths=("web/", "i18n/"), read=("design.md",)),
        "model-facing": Lens(paths=("prompts/",)),
    }
    assert config.as_dict()["review"]["lenses"]["model-facing"] == {
        "paths": ["prompts/"],
        "read": [],
    }


@pytest.mark.parametrize(
    "lenses, match",
    [
        ({"ux": {"paths": ["web/"]}}, "unknown lens 'ux'"),
        ({"model-facing": {"paths": ["p/"], "launch": "always"}}, "'launch'"),
        ({"model-facing": {"paths": "p/"}}, "paths must be a list of strings"),
        ({"model-facing": {"paths": ["p/", " "]}}, "empty path"),
        ({"model-facing": ["p/"]}, "must be a table"),
        (["p/"], r"\[review.lenses\] must be a table"),
    ],
    ids=[
        "unknown-lens",
        "unknown-key",
        "paths-not-a-list",
        "empty-path",
        "not-a-table",
        "lenses-not-a-table",
    ],
)
def test_a_lens_table_the_method_does_not_know_fails_loudly(tmp_path, lenses, match):
    with pytest.raises(ConfigError, match=match):
        parse({"review": {"lenses": lenses}}, tmp_path)


def test_a_board_needs_owner_and_number(tmp_path):
    with pytest.raises(ConfigError, match="owner and number"):
        parse({"board": {"owner": "orwir"}}, tmp_path)


def test_commands_must_be_strings(tmp_path):
    with pytest.raises(ConfigError, match="list of strings"):
        parse({"gate": {"commands": "pytest"}}, tmp_path)
