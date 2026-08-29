#!/usr/bin/env python3

import os
import pty
import select
import sys
import termios
import tty


STATE_NAMES = {
    0: "none",
    1: "ready",
    2: "move",
    3: "load",
    4: "unload",
    5: "initial",
    9: "error",
}


def main():
    master_fd, slave_fd = pty.openpty()
    slave_name = os.ttyname(slave_fd)
    tty.setraw(master_fd)

    print("Mock MSB serial ready on {}".format(slave_name))
    print("It replies with [state, 0] for every one-byte state command.")
    sys.stdout.flush()

    try:
        while True:
            readable, _, _ = select.select([master_fd], [], [], 0.5)
            if not readable:
                continue

            data = os.read(master_fd, 1)
            if not data:
                continue

            state = data[0]
            os.write(master_fd, bytes([state, 0]))
            print("received state {} ({}) -> replied [{}, 0]".format(state, STATE_NAMES.get(state, "unknown"), state))
            sys.stdout.flush()
    except KeyboardInterrupt:
        pass
    finally:
        os.close(master_fd)
        os.close(slave_fd)


if __name__ == "__main__":
    main()
