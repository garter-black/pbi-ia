#!/usr/bin/env python3
"""pbi-ia - capture-integrity build (stdlib only).

CLASS: CAPTURE-ONLY. No authored source exists on disk for this page, so the deployed
bytes were captured and committed as the baseline
(decision record: D:/HecateGithub/PBIWebsites/decisions/pbi-ia.md).
The committed index.html IS that capture.

This recipe copies index.html byte-for-byte into dist/index.html and refuses to emit anything
that does not match the digest pinned in SOURCE-DIGESTS.json.

What it proves: the committed artifact is intact and is exactly the byte sequence that was
adjudicated as the source of truth for this project.
What it does NOT prove: regeneration from authored source. A repo whose only recipe is this
one must be scored CAPTURE-ONLY, never REBUILDABLE.

Offline and deterministic: unlike verify.py it makes no network call, so a transient origin
outage can never read as source drift.

The captured file is PURE LF (0 CR bytes); .gitattributes (* -text) is load-bearing here -
without it a plain clone inflates the file by its exact LF count.

Usage:
  python build.py            build into dist/ and verify against the pinned digest
  python build.py --verify   same check, intended for a clean checkout / CI
Exit 0 = PASS, 1 = FAIL.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ARTIFACT = "index.html"
DIST_NAME = "index.html"
MANIFEST = "SOURCE-DIGESTS.json"


def load_manifest():
    with open(os.path.join(ROOT, MANIFEST), encoding="utf-8") as f:
        return json.load(f)


def main():
    manifest = load_manifest()
    expected_bytes = manifest["bytes"]
    expected_sha = manifest["sha256"]
    dist = os.path.join(ROOT, "dist")
    os.makedirs(dist, exist_ok=True)
    src = os.path.join(ROOT, *ARTIFACT.split("/"))
    dst = os.path.join(dist, DIST_NAME)
    # Binary only: text-mode writes rewrite LF to CRLF on Windows (known trap).
    with open(src, "rb") as f:
        payload = f.read()
    with open(dst, "wb") as f:
        f.write(payload)
    # Read the emitted file back; never grade the buffer we just wrote.
    with open(dst, "rb") as f:
        emitted = f.read()
    got_sha = hashlib.sha256(emitted).hexdigest()
    ok = len(emitted) == expected_bytes and got_sha == expected_sha
    print("source     %s" % ARTIFACT)
    print("dist       dist/%s" % DIST_NAME)
    print("bytes      %d (pinned %d)" % (len(emitted), expected_bytes))
    print("sha256     %s" % got_sha)
    print("pinned     %s" % expected_sha)
    print("class      CAPTURE-ONLY (captured production bytes, not authored source)")
    print("VERDICT    %s" % ("PASS" if ok else "FAIL"))
    if not ok:
        print("FAIL: committed %s does not match the pinned production digest." % ARTIFACT)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
