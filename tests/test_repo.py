import contextlib
import hashlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bench  # noqa: E402
import collision  # noqa: E402

A, B = collision.BLOCK_A, collision.BLOCK_B


class CollisionTest(unittest.TestCase):
    def test_messages_differ(self):
        self.assertEqual((len(A), len(B)), (128, 128))
        self.assertNotEqual(A, B)

    def test_six_single_bit_differences(self):
        diffs = collision.differences()
        self.assertEqual([d[0] for d in diffs], [19, 45, 59, 83, 109, 123])
        self.assertTrue(all(bin(x ^ y).count("1") == 1 for _, x, y in diffs))

    def test_md5_collides(self):
        expected = "79054025255fb1a26e4bc422aef54eb4"
        self.assertEqual(hashlib.md5(A).hexdigest(), expected)
        self.assertEqual(hashlib.md5(B).hexdigest(), expected)

    def test_other_hashes_tell_them_apart(self):
        for name in ("sha1", "sha256", "sha512"):
            with self.subTest(name):
                self.assertNotEqual(hashlib.new(name, A).digest(), hashlib.new(name, B).digest())


class HashlibTest(unittest.TestCase):
    def test_output_sizes(self):
        sizes = {n: hashlib.new(n).digest_size * 8 for n in bench.ALGORITHMS}
        self.assertEqual(sizes, {"md5": 128, "sha1": 160, "sha256": 256, "sha512": 512})

    def test_known_answers_for_abc(self):
        # MD5: RFC 1321 test suite. SHA: NIST FIPS 180 example message "abc".
        prefixes = {
            "md5": "900150983cd24fb0d6963f7d28e17f72",
            "sha1": "a9993e364706816aba3e25717850c26c9cd0d89d",
            "sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            "sha512": "ddaf35a193617abacc417349ae204131",
        }
        for name, prefix in prefixes.items():
            with self.subTest(name):
                self.assertTrue(hashlib.new(name, b"abc").hexdigest().startswith(prefix))


class BenchTest(unittest.TestCase):
    def test_throughput_is_positive(self):
        for name in bench.ALGORITHMS:
            with self.subTest(name):
                self.assertGreater(bench.throughput(name, 1024, seconds=0.01, runs=1), 0)

    def test_table_has_a_row_per_hash(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bench.main(["--seconds", "0.005", "--runs", "1"])
        for name in bench.ALGORITHMS:
            self.assertIn(f"| {name} |", out.getvalue())


if __name__ == "__main__":
    unittest.main()
