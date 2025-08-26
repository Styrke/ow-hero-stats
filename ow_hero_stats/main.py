import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from ow_hero_stats.blizzard_web_client import BlizzardWebClient, get_configurations


async def main():
    now = datetime.now(timezone.utc)
    file_name = f"{now.isoformat()[0:19].replace(':', '')}.jsonl"
    with open(Path.cwd() / "data" / file_name, "w", encoding="utf-8") as f:

        print(f"Writing to {file_name}")
        configurations = get_configurations()
        async with BlizzardWebClient() as client:
            for configuration in configurations:
                async for hero_rate in client.get_hero_stats(configuration):
                    f.write(json.dumps(hero_rate.__dict__) + "\n")


if __name__ == "__main__":
    asyncio.run(main())
