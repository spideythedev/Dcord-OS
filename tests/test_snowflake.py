import unittest

from dcord_os.snowflake import SnowflakeError, decode_snowflake


class SnowflakeTests(unittest.TestCase):
    def test_decodes_discord_epoch(self):
        result = decode_snowflake(0)
        self.assertEqual(result["timestamp_ms"], 1420070400000)

    def test_rejects_non_decimal_ids(self):
        with self.assertRaises(SnowflakeError):
            decode_snowflake("not-an-id")

    def test_rejects_values_outside_unsigned_64_bit_range(self):
        with self.assertRaises(SnowflakeError):
            decode_snowflake(1 << 64)


if __name__ == "__main__":
    unittest.main()
