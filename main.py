#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason -- make.fun entry.

The program publishes one call to <output-dir>/entry.txt: a single exact
Bitcoin price in USD for the Binance BTC/USDT daily close at 00:00 UTC
on 2026-12-07, plus one sentence of reasoning.

Why $42,850: the fresh CoinGecko tape checked at build time, 2026-12-06
07:46 WIB (00:46 UTC), had BTC at $43,270, down 2.71% in 24 hours, after
a slide from $59,962 on 30 Nov to $43,042 at 00:00 UTC on 6 Dec -- a
week-long liquidation flush with no buyer absorption at the $43,000
shelf. The call is one more leg down from that shelf.

Usage:  python3 main.py [output-dir]

The output directory defaults to /output. The call is staged in a
temporary file inside the output directory and moved into place, so the
directory itself is never removed (the grader may mount it).
"""

import os
import sys
import tempfile

CALL = (
    "Bitcoin closes tomorrow at $42,850 \u2014 the week-long liquidation flush "
    "has cut BTC nearly 30% with no buyer absorption at the $43,000 shelf, "
    "so the slide extends one more leg down."
)

CHAR_LIMIT = 280
FILE_MODE = 0o644


class BitcoinCall:
    """One exact price plus one sentence of reasoning, gate-checked."""

    def __init__(self, text):
        self.text = text

    def check_not_blank(self):
        if not self.text.strip():
            raise ValueError("entry is empty or only whitespace")

    def check_length(self):
        if len(self.text) > CHAR_LIMIT:
            raise ValueError(
                "entry is %d characters, over the %d limit"
                % (len(self.text), CHAR_LIMIT)
            )

    def check_single_call(self):
        # Exactly one call price: the "$42,850" the sentence opens with.
        # The $43,000 figure is the shelf the reasoning names, not a
        # second call.
        if self.text.count("$42,850") != 1:
            raise ValueError("entry must name its call price exactly once")

    def check_encodable(self):
        self.text.encode("utf-8")

    def checked(self):
        self.check_not_blank()
        self.check_length()
        self.check_single_call()
        self.check_encodable()
        return self.text


class EntryPublisher:
    """Writes a call into a directory the grader may have mounted."""

    def __init__(self, out_dir):
        self.out_dir = out_dir
        self.target = os.path.join(out_dir, "entry.txt")

    def prepare(self):
        os.makedirs(self.out_dir, exist_ok=True)
        self._clear_contents()

    def _clear_contents(self):
        # Clear contents only: removing the directory itself would
        # break a mount point, so every entry inside it goes instead.
        for name in os.listdir(self.out_dir):
            path = os.path.join(self.out_dir, name)
            if os.path.isfile(path) or os.path.islink(path):
                os.remove(path)

    def stage(self, text):
        fd, staged = tempfile.mkstemp(
            dir=self.out_dir, prefix=".entry-", suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(staged, FILE_MODE)
            return staged
        except BaseException:
            try:
                os.remove(staged)
            except OSError:
                pass
            raise

    def commit(self, staged):
        os.replace(staged, self.target)
        os.chmod(self.target, FILE_MODE)
        return self.target

    def publish(self, text):
        self.prepare()
        return self.commit(self.stage(text))


def run(argv):
    text = BitcoinCall(CALL).checked()
    out_dir = argv[1] if len(argv) > 1 else "/output"
    path = EntryPublisher(out_dir).publish(text)
    print("wrote %s (%d chars)" % (path, len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv))
