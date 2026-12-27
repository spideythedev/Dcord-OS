import unittest

from dcord_os.permissions import PermissionError, decode_permissions


class PermissionTests(unittest.TestCase):
    def test_decodes_multiple_flags(self):
        result = decode_permissions((1 << 1) | (1 << 2))
        self.assertEqual(result["permissions"], ["KICK_MEMBERS", "BAN_MEMBERS"])
        self.assertFalse(result["administrator"])

    def test_detects_administrator(self):
        result = decode_permissions(1 << 3)
        self.assertTrue(result["administrator"])
        self.assertTrue(result["effective_all_permissions"])

    def test_rejects_invalid_bitfield(self):
        with self.assertRaises(PermissionError):
            decode_permissions("1.5")


if __name__ == "__main__":
    unittest.main()
