# MD5 vs SHA256: Benchmarks and Collisions

In the MD5 vs SHA256 choice, take SHA-256 for anything a person could gain from forging, because MD5 collisions are practical and RFC 6151 rules MD5 out wherever collision resistance is required. MD5 isn't reliably faster either, and with SHA instructions on, both processors measured here ran SHA-256 faster on 1 MiB inputs.

![MD5 vs SHA256: two different messages meet in one MD5 digest and split into two SHA-256 digests](assets/banner.webp)

This repository holds a Python benchmark for MD5, SHA-1, SHA-256 and SHA-512, a script that demonstrates a published MD5 collision, and the raw output of the benchmark runs. It uses only the standard library and was tested on Python 3.12 and 3.14.

```bash
python3 collision.py                  # two messages, one MD5
python3 bench.py                      # speed table for your machine
python3 -m unittest discover -s tests -v
```

Last updated 25 December 2026.

## MD5 vs SHA256 speed benchmark

`bench.py` hashes a random buffer of 64 bytes, 1 KiB or 1 MiB with `hashlib` for one second, five times over, and keeps the best run. Figures are MiB per second.

AMD EPYC 7302, Linux, Python 3.12.3, OpenSSL 3.0.13 ([full output](results/epyc-7302.txt)):

| Hash | 64 B | 1 KiB | 1 MiB |
|---|---:|---:|---:|
| MD5 | 82 | 440 | 578 |
| SHA-1 | 104 | 858 | 1,591 |
| SHA-256 | 106 | 816 | 1,505 |
| SHA-512 | 72 | 407 | 629 |

The same server with OpenSSL told to ignore the SHA instructions ([full output](results/epyc-7302-no-sha-ni.txt)):

| Hash | 64 B | 1 KiB | 1 MiB |
|---|---:|---:|---:|
| MD5 | 81 | 333 | 605 |
| SHA-1 | 85 | 539 | 791 |
| SHA-256 | 67 | 314 | 407 |
| SHA-512 | 67 | 398 | 634 |

On an Apple M4 (macOS, Python 3.14.4, OpenSSL 3.6.1), SHA-256 ran 3.5 times as fast as MD5 on 1 MiB inputs ([full output](results/apple-m4.txt)).

On the EPYC, SHA-256 handles large buffers 2.6 times as fast as MD5 with the SHA instructions and at about two thirds of MD5's speed without them. SHA-512 overtakes SHA-256 only in that second case.

The 64-byte column is slow for every algorithm, mostly because creating a hash object in Python is a large part of the work when the input is that small. If your program hashes short strings, the choice of algorithm moves the total far less than the table for large files suggests.

To repeat the run without SHA instructions on an x86 machine that has them:

```bash
OPENSSL_ia32cap=":~0x20000000" python3 bench.py
```

`--seconds` and `--runs` shorten or lengthen a measurement. Results move with processor load, the OpenSSL build and the Python version, so compare rows from one run rather than numbers from different machines.

## MD5, SHA-1, SHA-256 and SHA-512 output sizes

| Hash | Output | Hex characters | Collision resistance | Defined in |
|---|---:|---:|---|---|
| MD5 | 128 bits | 32 | broken | [RFC 1321](https://www.rfc-editor.org/info/rfc1321/) |
| SHA-1 | 160 bits | 40 | below 80 bits | [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final) |
| SHA-256 | 256 bits | 64 | 128 bits | FIPS 180-4 |
| SHA-512 | 512 bits | 128 | 256 bits | FIPS 180-4 |

The SHA figures are the security strengths listed on the [NIST hash functions page](https://csrc.nist.gov/projects/hash-functions). MD5 is covered by RFC 6151, below.

## MD5 collision demo

`collision.py` carries two fixed 128-byte messages published in 2004 by Xiaoyun Wang, Dengguo Feng, Xuejia Lai and Hongbo Yu in [Collisions for Hash Functions MD4, MD5, HAVAL-128 and RIPEMD](https://eprint.iacr.org/2004/199). The script only hashes them. It does not search for new collisions.

They differ in six places, one bit each:

```text
offset   A   B  bits flipped
    19  87  07  1
    45  71  f1  1
    59  f2  72  1
    83  b4  34  1
   109  a8  28  1
   123  2b  ab  1
```

The changes in the first 64-byte block sit at the same positions in the second, 64 bytes further on. MD5 processes the message one such block at a time, and the difference introduced by the first block is cancelled by the second.

```text
md5: SAME
  A 79054025255fb1a26e4bc422aef54eb4
  B 79054025255fb1a26e4bc422aef54eb4

sha256: different
  A 8d12236e5c4ed9f4e790db4d868fd5c399df267e18ff65c1107c328228cffc98
  B b9fef2a8fc93b05e7701e97196fda6c4fbeea25ff8e64fdfee7015eca8fa617d
```

SHA-1 and SHA-512 also tell the two apart. That says nothing about SHA-1's safety, since this pair was built against MD5 alone.

For the same pair without installing anything, the page [MD5 vs SHA256 with a browser collision checker](https://labelgeneraltypify.github.io/provably-fair-guide/md5-vs-sha256/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify) lets you edit either block and hash again.

## SHA-1 status

NIST [announced on 15 December 2022](https://www.nist.gov/news-events/news/2022/12/nist-retires-sha-1-cryptographic-algorithm) that SHA-1 should be phased out by 31 December 2030 in favour of SHA-2 and SHA-3. Its [hash function policy](https://csrc.nist.gov/projects/hash-functions/nist-policy-on-hash-functions) already tells US federal agencies to stop using SHA-1 for new digital signatures, time stamps and anything else that needs collision resistance. Verifying old signatures, HMAC, key derivation and random number generation remain allowed, although NIST recommends moving off SHA-1 for every use as soon as possible.

MD5's position is set out in [RFC 6151](https://www.rfc-editor.org/info/rfc6151/):

- It is no longer acceptable where collision resistance is required, such as digital signatures.
- A checksum used only to catch accidental errors is still an acceptable use.
- Stopping HMAC-MD5 is not urgent, but new protocol designs should not use it.
- The best preimage attack it cites needs about 2^123.4 operations, so a collision attack does not mean an MD5 hash can be reversed.

## What to use: MD5, SHA-1, SHA-256 or SHA-512

| Task | Use |
|---|---|
| File downloads, signatures, deduplication of untrusted data | SHA-256 |
| Large files on a 64-bit processor without SHA instructions | SHA-512 |
| Message authentication | HMAC-SHA256 |
| Catching accidental corruption only | MD5 still works, SHA-256 is also fine |
| Reading data that an old system signed or keyed with SHA-1 | SHA-1 for verification, then migrate |
| Storing passwords | none of these on their own, use a password hashing scheme such as Argon2, scrypt or PBKDF2 |

For the download case, the guide to [checking a SHA-256 checksum on Windows, macOS and Linux](https://labelgeneraltypify.github.io/provably-fair-guide/sha256-checksum/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify) gives the commands.

## FAQ

### Is MD5 faster than SHA256?

It depends on the processor. On the EPYC above, MD5 reached 578 MiB/s against 1,505 for SHA-256 on 1 MiB inputs. With the SHA instructions switched off, MD5 led with 605 against 407.

### Can two files have the same MD5 hash?

Yes, and it can be done on purpose. `collision.py` shows two different 128-byte messages with the MD5 hash `79054025255fb1a26e4bc422aef54eb4`.

### Is an MD5 checksum still useful?

For spotting a damaged transfer, yes. It gives no protection against someone who can prepare or swap the file.

### Is SHA-1 safe to use?

Not where collisions matter. NIST wants it gone entirely by the end of 2030, and new work should start on SHA-2 or SHA-3.

### Is SHA-512 better than SHA-256?

It has a longer output and a higher rated strength, 256 bits of collision resistance against 128. Both are beyond practical attack, so choose by compatibility and by speed on your own hardware.

## License

MIT, see [LICENSE](LICENSE).
