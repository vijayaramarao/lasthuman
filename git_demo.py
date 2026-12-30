"""Create synthetic history only, never export the current repository."""
from pathlib import Path
import subprocess
import tempfile


def build(folder):
    folder.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as temp:
        def git(*args):
            return subprocess.check_output(["git", "-c", "user.name=LH Demo",
                "-c", "user.email=demo@example.invalid", "-c", "commit.gpgsign=false",
                "-c", "core.hooksPath=/dev/null", *args], cwd=temp).strip()
        git("init", "-q", "-b", "main")
        for name, text in [("demo", "Hello offline"), ("update", "Update received")]:
            Path(temp, "README.md").write_text(text+"\n")
            git("add", "README.md")
            git("commit", "-qm", text)
            git("bundle", "create", str(folder.resolve()/(name+".bundle")),
                "main" if name=="demo" else "main~1..main")
        return git("rev-parse", "HEAD")


if __name__ == "__main__":
    import sys
    print(build(Path(sys.argv[1])).decode())
