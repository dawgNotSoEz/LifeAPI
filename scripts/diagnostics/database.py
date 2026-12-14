import subprocess


def verify() -> None:
    result = subprocess.run(
        [
            "docker",
            "compose",
            "exec",
            "-T",
            "postgres",
            "sh",
            "-ec",
            'PGPASSWORD="$POSTGRES_PASSWORD" psql -h 127.0.0.1 -U lifeapi -d lifeapi -Atc "SELECT current_database(), current_user;"',
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode or result.stdout.strip() != "lifeapi|lifeapi":
        raise RuntimeError(
            "Database verification failed. Check docker compose ps and local credentials."
        )
    print("PostgreSQL authenticated successfully.")


if __name__ == "__main__":
    verify()
