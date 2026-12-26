import unittest

from check_hygiene import PATTERNS


class SampleDomainTest(unittest.TestCase):
    def test_reserved_suffix(self):
        for addr in ("a@fieldnote.example", "a@team.harborline.example."):
            self.assertFalse(any(rx.search(addr) for rx, _ in PATTERNS))

    def test_reserved_label_inside_domain(self):
        for domain in ("foo.example.io", "foo.example-site.io"):
            self.assertTrue(any(rx.search("a@" + domain) for rx, _ in PATTERNS))


if __name__ == "__main__":
    unittest.main()
