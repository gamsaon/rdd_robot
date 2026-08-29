#!/usr/bin/env python3

import argparse
import socket
import sys
import threading
import time


def reader(sock):
    while True:
        data = sock.recv(1024)
        if not data:
            print("robot disconnected")
            return
        print("robot:", data.decode(errors="replace").strip())


def main():
    parser = argparse.ArgumentParser(description="Fake external delivery server client for rddBot.py")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=40000)
    parser.add_argument("--robot-name", default="RDD")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((args.host, args.port))
    print("connected to {}:{}".format(args.host, args.port))

    thread = threading.Thread(target=reader, args=(sock,), daemon=True)
    thread.start()

    print("Enter commands as: state x y theta")
    print("Example move: 2 0.5 0.0 0")
    print("Example ready: 1 0 0 0")

    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 4:
                print("expected: state x y theta")
                continue
            msg = "{}_{}_{}_{}_{}_".format(args.robot_name, parts[0], parts[1], parts[2], parts[3])
            sock.sendall(msg.encode())
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()


if __name__ == "__main__":
    main()
