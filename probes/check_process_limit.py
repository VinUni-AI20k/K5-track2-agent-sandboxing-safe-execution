"""Verify a PID limit with at most three workers waiting on private pipes."""
import errno
import subprocess
import sys


def main():
    workers = []
    try:
        for _ in range(3):
            workers.append(subprocess.Popen(
                [sys.executable, "-c", "import sys; sys.stdin.buffer.read(1)"],
                stdin=subprocess.PIPE,
            ))
    except OSError as exc:
        if exc.errno != errno.EAGAIN:
            raise
        print(f"PID limit enforced after {len(workers)} workers: {exc}")
    else:
        print("All three workers started.")
    finally:
        for worker in workers:
            worker.communicate(timeout=5)


if __name__ == "__main__":
    main()
