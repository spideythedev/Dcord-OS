import os
import unittest
from unittest.mock import patch

from dcord_os.discord_api import DiscordAPIError, get_bot_profile, get_guild_audit_logs, get_guild_structure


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


class AuditLogAPITests(unittest.TestCase):
    @patch("dcord_os.discord_api._request_json")
    def test_fetches_guild_audit_logs(self, request_json):
        request_json.return_value = {"audit_log_entries": [{"id": "1"}], "users": []}
        result = get_guild_audit_logs("123456789", 10)
        self.assertEqual(len(result["audit_log_entries"]), 1)
        request_json.assert_called_once_with("/guilds/123456789/audit-logs?limit=10")

    def test_rejects_invalid_guild_id(self):
        with self.assertRaisesRegex(DiscordAPIError, "Guild ID"):
            get_guild_audit_logs("not-a-guild", 10)

    def test_rejects_out_of_range_limit(self):
        with self.assertRaisesRegex(DiscordAPIError, "between 1 and 100"):
            get_guild_audit_logs("123456789", 101)


class GuildStructureAPITests(unittest.TestCase):
    @patch("dcord_os.discord_api._request_json")
    def test_fetches_guild_metadata_channels_and_roles(self, request_json):
        request_json.side_effect = [
            {"id": "123", "name": "Example"},
            [{"id": "10", "type": 0}],
            [{"id": "20", "name": "@everyone"}],
        ]
        result = get_guild_structure("123")
        self.assertEqual(result["guild"]["name"], "Example")
        self.assertEqual(len(result["channels"]), 1)
        self.assertEqual(len(result["roles"]), 1)
        self.assertEqual(
            [call.args[0] for call in request_json.call_args_list],
            ["/guilds/123?with_counts=true", "/guilds/123/channels", "/guilds/123/roles"],
        )

    def test_rejects_invalid_guild_id(self):
        with self.assertRaisesRegex(DiscordAPIError, "Guild ID"):
            get_guild_structure("invalid")


if __name__ == "__main__":
    unittest.main()
