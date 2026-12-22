"""Module 4.5 Slice 1 -- Independent Outside-Observer Sink (T13, Contract v0.2 Section 5).

Standalone process owned by Afterstring Data Observer (distinct OS PID).
Binds an AF_UNIX SOCK_DGRAM socket, appends canonical JSONL events plus periodic
liveness heartbeats and a durable RUN_END marker to an append-only sink path
(0o700 dir / 0o600 file permissions).

Strictly zero-authority:
  - Never replies to the Governor.
  - Never imports or writes to the Governor mini-WAL or frozen cand2.
"""

import argparse
import errno
import fcntl
import json
import os
import select
import signal
import socket
import time
from typing import Any, Dict, Optional

F_FULLFSYNC = getattr(fcntl, "F_FULLFSYNC", 51)
MAX_DGRAM_BYTES = 1024

REQUIRED_ENVELOPE_FIELDS = frozenset([
    "boot_id",
    "obs_seq",
    "dropped_total",
    "last_dropped_seq",
    "mono_ns",
    "req_id",
    "event_type",
])


def _fullfsync_fd(fd: int) -> None:
    try:
        fcntl.fcntl(fd, F_FULLFSYNC)
    except OSError as exc:
        if exc.errno in (errno.ENOTTY, errno.EINVAL, errno.ENOTSUP, errno.EOPNOTSUPP):
            os.fsync(fd)
        else:
            raise


def _write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    written = 0
    while written < len(data):
        n = os.write(fd, view[written:])
        if n <= 0:
            raise OSError("short write on T13 observer sink")
        written += n


def _canonical_line(obj: Dict[str, Any]) -> bytes:
    return (
        json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("ascii")


class T13ObserverSink:
    """Append-only standalone T13 observer sink."""

    def __init__(
        self,
        socket_path: str,
        sink_path: str,
        heartbeat_interval_ms: int = 1000,
    ) -> None:
        self.socket_path = os.path.abspath(socket_path)
        self.sink_path = os.path.abspath(sink_path)
        self.heartbeat_interval_ns = max(100, int(heartbeat_interval_ms)) * 1_000_000
        self.pid = os.getpid()
        self.sink_seq = 0
        self.received_count = 0
        self.heartbeat_count = 0
        self.min_obs_seq: Optional[int] = None
        self.max_obs_seq: Optional[int] = None
        self._stop_requested = False
        self._sock: Optional[socket.socket] = None
        self._fd: Optional[int] = None

    def _open_sink(self) -> None:
        sink_dir = os.path.dirname(self.sink_path)
        if sink_dir:
            os.makedirs(sink_dir, mode=0o700, exist_ok=True)
            os.chmod(sink_dir, 0o700)
        self._fd = os.open(self.sink_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        os.chmod(self.sink_path, 0o600)

    def _append_record(self, record: Dict[str, Any]) -> None:
        if self._fd is None:
            raise RuntimeError("sink file is not open")
        self.sink_seq += 1
        record["obs_sink_seq"] = self.sink_seq
        record["sink_pid"] = self.pid
        record["sink_mono_ns"] = time.monotonic_ns()
        record["sink_wall_utc_ns"] = time.time_ns()
        _write_all(self._fd, _canonical_line(record))
        _fullfsync_fd(self._fd)

    def _bind_socket(self) -> None:
        sock_dir = os.path.dirname(self.socket_path)
        if sock_dir:
            os.makedirs(sock_dir, mode=0o700, exist_ok=True)
        if os.path.exists(self.socket_path):
            os.unlink(self.socket_path)
        self._sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self._sock.bind(self.socket_path)
        self._sock.setblocking(False)

    def _handle_datagram(self, raw: bytes) -> None:
        if len(raw) > MAX_DGRAM_BYTES:
            self._append_record({
                "record_kind": "OVERSIZED_REJECTED",
                "byte_len": len(raw),
            })
            return
        try:
            env = json.loads(raw.decode("ascii"))
        except Exception:
            self._append_record({"record_kind": "MALFORMED_REJECTED", "byte_len": len(raw)})
            return
        if not isinstance(env, dict) or not REQUIRED_ENVELOPE_FIELDS.issubset(env.keys()):
            self._append_record({"record_kind": "SCHEMA_REJECTED", "byte_len": len(raw)})
            return

        obs_seq = env.get("obs_seq")
        if isinstance(obs_seq, int) and not isinstance(obs_seq, bool):
            if self.min_obs_seq is None or obs_seq < self.min_obs_seq:
                self.min_obs_seq = obs_seq
            if self.max_obs_seq is None or obs_seq > self.max_obs_seq:
                self.max_obs_seq = obs_seq
        self.received_count += 1
        self._append_record({
            "record_kind": "EVENT",
            "envelope": env,
        })

    def _write_heartbeat(self) -> None:
        self.heartbeat_count += 1
        self._append_record({
            "record_kind": "HEARTBEAT",
            "received_count": self.received_count,
            "heartbeat_count": self.heartbeat_count,
        })

    def _write_run_end(self, reason: str) -> None:
        self._append_record({
            "record_kind": "RUN_END",
            "reason": reason,
            "received_count": self.received_count,
            "heartbeat_count": self.heartbeat_count,
            "min_obs_seq": self.min_obs_seq,
            "max_obs_seq": self.max_obs_seq,
        })

    def request_stop(self, *_args: Any) -> None:
        self._stop_requested = True

    def serve_forever(self) -> int:
        self._open_sink()
        self._bind_socket()
        signal.signal(signal.SIGTERM, self.request_stop)
        signal.signal(signal.SIGINT, self.request_stop)

        next_hb_ns = time.monotonic_ns() + self.heartbeat_interval_ns
        try:
            self._write_heartbeat()
            while not self._stop_requested:
                now_ns = time.monotonic_ns()
                timeout_s = max(0.01, (next_hb_ns - now_ns) / 1_000_000_000.0)
                assert self._sock is not None
                readable, _, _ = select.select([self._sock], [], [], timeout_s)
                if readable:
                    while True:
                        try:
                            data = self._sock.recv(MAX_DGRAM_BYTES + 64)
                        except BlockingIOError:
                            break
                        if not data:
                            break
                        self._handle_datagram(data)
                if time.monotonic_ns() >= next_hb_ns:
                    self._write_heartbeat()
                    next_hb_ns = time.monotonic_ns() + self.heartbeat_interval_ns
            self._write_run_end("CLEAN_SHUTDOWN")
        finally:
            if self._sock is not None:
                try:
                    self._sock.close()
                except OSError:
                    pass
            if os.path.exists(self.socket_path):
                try:
                    os.unlink(self.socket_path)
                except OSError:
                    pass
            if self._fd is not None:
                try:
                    os.close(self._fd)
                except OSError:
                    pass
        return 0


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Afterstring Data Observer T13 standalone sink")
    parser.add_argument("--socket", required=True, help="AF_UNIX SOCK_DGRAM bind path")
    parser.add_argument("--sink", required=True, help="Append-only JSONL sink path")
    parser.add_argument("--heartbeat-ms", type=int, default=1000)
    args = parser.parse_args(argv)
    sink = T13ObserverSink(args.socket, args.sink, heartbeat_interval_ms=args.heartbeat_ms)
    return sink.serve_forever()


if __name__ == "__main__":
    raise SystemExit(main())
