import os
import unittest
from unittest.mock import patch

from dcord_os.discord_api import DiscordAPIError, get_bot_profile


class BotProfileTests(unittest.TestCase):
    def test_requires_bot_token(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(DiscordAPIError, "DCORD_BOT_TOKEN"):
                get_bot_profile()

    @patch("dcord_os.discord_api.urllib.request.urlopen")
    def test_returns_bot_profile(self, urlopen):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b'{"id":"123","username":"test-bot","bot":true}'

        urlopen.return_value = Response()
        with patch.dict(os.environ, {"DCORD_BOT_TOKEN": "test-token"}):
            profile = get_bot_profile()

        self.assertEqual(profile["id"], "123")
        self.assertTrue(profile["bot"])
        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bot test-token")


if __name__ == "__main__":
    unittest.main()


    @patch("dcord_os.discord_api._request_json")
    def test_fetches_guild_audit_logs(self, request_json):
        from dcord_os.discord_api import get_guild_audit_logs

        request_json.return_value = {"audit_log_entries": [{"id": "1"}], "users": []}
        result = get_guild_audit_logs("123456789", 10)
        self.assertEqual(len(result["audit_log_entries"]), 1)
        request_json.assert_called_once_with("/guilds/123456789/audit-logs?limit=10")

    def test_rejects_invalid_guild_id(self):
        from dcord_os.discord_api import get_guild_audit_logs

        with self.assertRaisesRegex(DiscordAPIError, "Guild ID"):
            get_guild_audit_logs("not-a-guild", 10)

    def test_rejects_out_of_range_limit(self):
        from dcord_os.discord_api import get_guild_audit_logs

        with self.assertRaisesRegex(DiscordAPIError, "between 1 and 100"):
            get_guild_audit_logs("123456789", 101)
