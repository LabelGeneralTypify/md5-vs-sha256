#!/usr/bin/env python3
"""Show a published MD5 collision: two different 128-byte messages, one MD5.

The pair comes from X. Wang, D. Feng, X. Lai and H. Yu, "Collisions for Hash
Functions MD4, MD5, HAVAL-128 and RIPEMD" (2004), https://eprint.iacr.org/2004/199
The bytes are fixed. This script only hashes them.
"""
import hashlib

BLOCK_A = bytes.fromhex(
    "d131dd02c5e6eec4693d9a0698aff95c2fcab58712467eab4004583eb8fb7f89"
    "55ad340609f4b30283e488832571415a085125e8f7cdc99fd91dbdf280373c5b"
    "d8823e3156348f5bae6dacd436c919c6dd53e2b487da03fd02396306d248cda0"
    "e99f33420f577ee8ce54b67080a80d1ec69821bcb6a8839396f9652b6ff72a70"
)
BLOCK_B = bytes.fromhex(
    "d131dd02c5e6eec4693d9a0698aff95c2fcab50712467eab4004583eb8fb7f89"
    "55ad340609f4b30283e4888325f1415a085125e8f7cdc99fd91dbd7280373c5b"
    "d8823e3156348f5bae6dacd436c919c6dd53e23487da03fd02396306d248cda0"
    "e99f33420f577ee8ce54b67080280d1ec69821bcb6a8839396f965ab6ff72a70"
)


def differences(a=BLOCK_A, b=BLOCK_B):
    """List (offset, byte in a, byte in b) for every position that differs."""
    return [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]


def main():
    print(f"Block A: {len(BLOCK_A)} bytes, block B: {len(BLOCK_B)} bytes")
    print(f"Identical: {BLOCK_A == BLOCK_B}\n")
    print("offset   A   B  bits flipped")
    for offset, x, y in differences():
        print(f"{offset:>6}  {x:02x}  {y:02x}  {bin(x ^ y).count('1')}")
    for name in ("md5", "sha1", "sha256", "sha512"):
        a = hashlib.new(name, BLOCK_A).hexdigest()
        b = hashlib.new(name, BLOCK_B).hexdigest()
        print(f"\n{name}: {'SAME' if a == b else 'different'}")
        print(f"  A {a}\n  B {b}")


if __name__ == "__main__":
    main()
