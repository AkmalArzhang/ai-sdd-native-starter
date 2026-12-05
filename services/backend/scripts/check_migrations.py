"""Rehearse the Railway migration hook using the production API image and local MongoDB."""

import shlex
import subprocess
import tomllib
from pathlib import Path
from uuid import uuid4

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parents[1]
IMAGE = "ai-native-starter-api:local"


def docker(*args: str) -> str:
    return subprocess.check_output(["docker", *args], cwd=ROOT, text=True).strip()


def main() -> None:
    config = tomllib.loads((BACKEND / "railway.toml").read_text())
    commands = config["deploy"]["preDeployCommand"]
    if not isinstance(commands, list) or not commands:
        raise ValueError("Configure at least one Railway pre-deploy command.")

    mongo_id = docker("compose", "ps", "-q", "mongo")
    network = docker(
        "inspect", "--format", "{{range .NetworkSettings.Networks}}{{.NetworkID}}{{end}}", mongo_id
    )
    database = f"starter_migration_check_{uuid4().hex}"
    host_url = f"mongodb://127.0.0.1:27017/{database}"
    app_env = [
        "--env",
        "APP_ENV=production",
        "--env",
        "MONGODB_URI=mongodb://mongo:27017",
        "--env",
        f"MONGODB_DATABASE={database}",
        "--env",
        "CLERK_SECRET_KEY=migration-check-placeholder",
        "--env",
        "CLERK_ISSUER=https://clerk.example.test",
        "--env",
        'CORS_ORIGINS=["https://web.example.test"]',
        "--env",
        'CLERK_AUTHORIZED_PARTIES=["https://web.example.test"]',
    ]
    try:
        for attempt in range(1, 3):
            print(f"Running Railway migration hook ({attempt}/2)", flush=True)
            for command in commands:
                args = ["docker", "run", "--rm", "--network", network, *app_env]
                subprocess.run([*args, IMAGE, *shlex.split(command)], check=True, cwd=ROOT)
            result = docker(
                "compose",
                "exec",
                "-T",
                "mongo",
                "mongosh",
                "--quiet",
                host_url,
                "--eval",
                'const index = db.users.getIndexes().find((i) => i.name === "users_clerk_id"); '
                "if (index?.unique !== true || index?.key?.clerk_id !== 1) quit(1);",
            )
            if result:
                print(result)
    finally:
        docker(
            "compose",
            "exec",
            "-T",
            "mongo",
            "mongosh",
            "--quiet",
            host_url,
            "--eval",
            "db.dropDatabase()",
        )


if __name__ == "__main__":
    main()
