"""`lifecycle lenses` names the reviewers a work round launches: base always, and a lens only
where the diff from the base touches one of its `review.lenses` paths, read as git pathspecs.
A lens the diff leaves alone, or one with no paths, never launches; a path git refuses fails
the run rather than reading as untouched."""

import subprocess
from pathlib import Path

import pytest
from lifecycle import cli
from lifecycle.config import load
from lifecycle.lenses import Called, LensesError, lenses

SETTINGS = """[branches]
integration = "main"

[review.lenses.person-facing]
paths = ["docs/", "README.md"]

[review.lenses.model-facing]
paths = ["prompts/"]
"""


def git(cwd, *args):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def write(root, path, text="x"):
    target = Path(root) / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A repository on ``main`` with a file under each lens's paths and one under none, and
    a task branch cut from it; the base is ``main``'s commit."""
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(key, "t")
    for key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(key, "t@t")
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    write(root, ".lifecycle.toml", SETTINGS)
    write(root, ".gitignore", "build/\n")
    for path in ("README.md", "docs/guide.md", "prompts/system.md", "tools/run.py"):
        write(root, path)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c1")
    git(root, "switch", "-q", "-c", "task")
    monkeypatch.chdir(root)
    return root


def called(root):
    return lenses(load(root), git(root, "rev-parse", "main"))


def test_a_diff_touching_no_lens_path_calls_the_base_reviewer_alone(repo):
    write(repo, "tools/run.py", "changed")
    write(repo, "tools/new.py")
    git(repo, "commit", "-qam", "tools only")
    write(repo, "build/out.md")  # ignored: never part of the diff
    assert called(repo) == [Called("base")]


@pytest.mark.parametrize(
    "touch",
    [
        pytest.param(
            lambda r: (write(r, "docs/guide.md", "y"), git(r, "commit", "-qam", "c")),
            id="committed",
        ),
        pytest.param(lambda r: write(r, "docs/guide.md", "y"), id="uncommitted"),
        pytest.param(lambda r: git(r, "rm", "-q", "docs/guide.md"), id="deleted"),
        pytest.param(lambda r: git(r, "mv", "docs/guide.md", "tools/guide.md"), id="renamed-out"),
        pytest.param(lambda r: write(r, "docs/new.md"), id="untracked"),
    ],
)
def test_a_diff_touching_a_lens_path_calls_that_lens_by_the_path(repo, touch):
    touch(repo)
    (lens,) = called(repo)[1:]
    assert lens.lens == "person-facing"
    assert lens.paths and all(path.startswith("docs/") for path in lens.paths)


def test_the_lenses_are_read_from_the_tree_as_it_is_when_asked(repo):
    """A fix made after a first read, such as one for a red gate, calls its lens too."""
    write(repo, "tools/run.py", "changed")
    assert [c.lens for c in called(repo)] == ["base"]
    write(repo, "prompts/system.md", "the gate's fix")
    assert called(repo) == [Called("base"), Called("model-facing", ("prompts/system.md",))]


def test_each_lens_touched_launches_once_with_every_path_that_called_it(repo):
    write(repo, "README.md", "y")
    write(repo, "docs/guide.md", "y")
    write(repo, "prompts/system.md", "y")
    assert called(repo) == [
        Called("base"),
        Called("model-facing", ("prompts/system.md",)),
        Called("person-facing", ("README.md", "docs/guide.md")),
    ]


@pytest.mark.parametrize(
    "settings",
    [
        '[branches]\nintegration = "main"\n',
        '[branches]\nintegration = "main"\n\n[review.lenses.person-facing]\nread = ["x"]\n',
    ],
    ids=["no-lens-table", "a-lens-with-no-paths"],
)
def test_a_lens_with_no_paths_never_launches(repo, settings):
    write(repo, ".lifecycle.toml", settings)
    write(repo, "docs/guide.md", "y")
    write(repo, "README.md", "y")
    assert called(repo) == [Called("base")]


def test_a_path_git_refuses_fails_naming_the_lens_and_the_path(repo, capsys):
    write(repo, ".lifecycle.toml", SETTINGS.replace('"prompts/"', '":(nosuchmagic)prompts/"'))
    write(repo, "prompts/system.md", "y")
    with pytest.raises(LensesError, match=r"\[review.lenses.model-facing\] paths.*nosuchmagic"):
        called(repo)
    assert cli.main(["lenses"]) == 1
    assert "no work round launches its reviewers" in capsys.readouterr().err


def test_lifecycle_lenses_prints_a_lens_a_line_from_lifecycle_bases_base(repo, capsys):
    write(repo, "prompts/system.md", "y")
    assert cli.main(["lenses"]) == 0
    assert capsys.readouterr().out == "base\nmodel-facing: prompts/system.md\n"
    git(repo, "commit", "-qam", "c2")
    assert cli.main(["lenses", git(repo, "rev-parse", "HEAD")]) == 0
    assert capsys.readouterr().out == "base\n"


def test_with_no_base_it_fails_as_lifecycle_base_does(repo, capsys):
    write(repo, ".lifecycle.toml", SETTINGS.replace('"main"', '"trunk"'))
    assert cli.main(["lenses"]) == 1
    assert capsys.readouterr().err.startswith(
        "lifecycle: neither trunk nor origin/trunk is a branch in this clone"
    )
    assert cli.main(["lenses", "nope"]) == 1
    assert "'nope' is not a commit" in capsys.readouterr().err
