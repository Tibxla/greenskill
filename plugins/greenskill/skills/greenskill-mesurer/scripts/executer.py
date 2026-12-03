"""Superviseur lancé avec python -I -S, pour limiter le RSS hérité lors du fork."""

import os
import sys


def main():
    stats_path, command, *args = sys.argv[1:]
    pid = os.fork()
    if pid == 0:
        try:
            os.execv(command, [command, *args])
        except OSError as error:
            os.write(2, f"{error}\n".encode())
            os._exit(127)
    _, status, usage = os.wait4(pid, 0)
    code = os.waitstatus_to_exitcode(status)
    if code:
        return code if code > 0 else 128 - code
    with open(stats_path, "w", encoding="ascii") as out:
        print((usage.ru_utime + usage.ru_stime) * 1000, usage.ru_maxrss, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
