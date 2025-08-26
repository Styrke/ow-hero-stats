import re
from dataclasses import dataclass
from typing import Literal, Generator, AsyncGenerator

import aiohttp

type InputMode = Literal["PC", "Console"]
type GameMode = Literal[0, 2]
type Region = Literal["Europe", "Asia", "Americas"]
type Tier = Literal["All", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"]

@dataclass
class Configuration:
    game_mode: GameMode
    input_mode: InputMode
    region: Region
    map: str
    tier: Tier

@dataclass
class HeroRate(Configuration):
    hero: str
    rate_type: Literal["winrate", "pickrate"]
    rate_value: float


class BlizzardWebClient:
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def get_hero_stats(self, configuration: Configuration) -> AsyncGenerator[HeroRate, None]:
        url = f"https://overwatch.blizzard.com/en-us/rates/?input={configuration.input_mode}&map={configuration.map}&region={configuration.region}&role=All&rq={configuration.game_mode}&tier={configuration.tier}"

        print(url)
        async with self.session.get(url) as response:
            page_text = await response.text()

        winrate_hits = re.findall(r'<span class="percent-value" id="([\w-]+)-winrate-value">(\d+\.\d)%</span>', page_text)
        pickrate_hits = re.findall(r'<span class="percent-value" id="([\w-]+)-pickrate-value">(\d+\.\d)%</span>', page_text)

        for hero, winrate in winrate_hits:
            # print(HeroRate(**configuration.__dict__, hero=hero, rate_type="winrate", rate_value=float(winrate)))
            yield HeroRate(**configuration.__dict__, hero=hero, rate_type="winrate", rate_value=float(winrate))

        for hero, pickrate in pickrate_hits:
            # print(HeroRate(**configuration.__dict__, hero=hero, rate_type="pickrate", rate_value=float(pickrate)))
            yield HeroRate(**configuration.__dict__, hero=hero, rate_type="pickrate", rate_value=float(pickrate))


def get_configurations():
    configurations: list[Configuration] = []

    game_modes: list[GameMode] = [0, 2]
    input_modes: list[InputMode] = ["PC", "Console"]
    regions: list[Region] = ["Europe", "Asia", "Americas"]

    clash_maps = ["hanaoka", "throne-of-anubis"]
    control_maps = ["antarctic-peninsula", "busan", "ilios", "lijiang-tower", "nepal", "oasis", "samoa"]
    escort_maps = ["circuit-royal", "dorado", "havana", "junkertown", "rialto", "route-66", "shambali-monastery", "watchpoint-gibraltar"]
    flashpoint_maps = ["aatlis", "new-junk-city", "suravasa"]
    hybrid_maps = ["blizzard-world", "eichenwalde", "hollywood", "kings-row", "midtown", "numbani", "paraiso"]
    push_maps = ["colosseo", "esperanca", "new-queen-street", "runasapi"]

    for game_mode in game_modes:
        if game_mode == 0:
            # Quick play includes clash maps and doesn't have ranks
            maps = ["all-maps"] + clash_maps + control_maps + escort_maps + flashpoint_maps + hybrid_maps + push_maps
            tiers: list[Tier] = ["All"]
        elif game_mode == 2:
            # Competitive does not include clash maps but has ranks
            maps = ["all-maps"] + control_maps + escort_maps + flashpoint_maps + hybrid_maps + push_maps
            tiers: list[Tier] = ["All", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"]

        for input_mode in input_modes:
            for region in regions:
                for map in maps:
                    for tier in tiers:
                        configurations.append(Configuration(game_mode, input_mode, region, map, tier))

    return configurations