import os
import unittest
from unittest.mock import patch

from tmas_bot import config


class ConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base_env = {
            "DISCORD_TOKEN": "token-value",
            "GUILD_ID": "123456789",
        }

    def test_load_config_valid(self) -> None:
        env = {
            "DISCORD_TOKEN": "  token-value  ",
            "GUILD_ID": " 987654321 ",
        }
        with (
            patch.object(config, "load_dotenv"),
            patch.dict(os.environ, env, clear=True),
        ):
            settings = config.load_config()

        self.assertEqual(settings.discord_token, "token-value")
        self.assertEqual(settings.guild_id, 987654321)

    def test_missing_required_variables_raise_runtime_error(self) -> None:
        for missing_key in ("DISCORD_TOKEN", "GUILD_ID"):
            env = {k: v for k, v in self.base_env.items() if k != missing_key}
            with (
                self.subTest(missing_key=missing_key),
                patch.object(config, "load_dotenv"),
                patch.dict(os.environ, env, clear=True),
                self.assertRaises(RuntimeError) as context,
            ):
                config.load_config()

            self.assertIn(missing_key, str(context.exception))

    def test_whitespace_discord_token_raises_runtime_error(self) -> None:
        env = {**self.base_env, "DISCORD_TOKEN": "   "}
        with (
            patch.object(config, "load_dotenv"),
            patch.dict(os.environ, env, clear=True),
            self.assertRaises(RuntimeError) as context,
        ):
            config.load_config()

        self.assertIn("DISCORD_TOKEN", str(context.exception))

    def test_invalid_guild_id_raises_runtime_error(self) -> None:
        for bad_guild_id in ("abc", "0", "-5"):
            env = {**self.base_env, "GUILD_ID": bad_guild_id}
            with (
                self.subTest(bad_guild_id=bad_guild_id),
                patch.object(config, "load_dotenv"),
                patch.dict(os.environ, env, clear=True),
                self.assertRaises(RuntimeError) as context,
            ):
                config.load_config()

            self.assertIn("GUILD_ID", str(context.exception))


if __name__ == "__main__":
    unittest.main()
