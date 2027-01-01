from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import (
    Player, DiscordUser, GuildMembership, Map, Guild, Match, Round,
    PlayerMatchStats, KillEvent, GrenadeEvent, PlayerPositionSnapshot
)

class Queries():
    def __init__(self, db: SessionLocal):
        self.db = db

    def get_player(self, steam_id: str) -> Player | None:
        return (
            self.db.query(Player)
            .filter(Player.steam_id == steam_id)
            .first()
        )

    def delete_player(self, player: Player):
        self.db.delete(player)
        self.db.commit()

    def delete_all_players(self):
        self.db.query(Player).delete()
        self.db.commit()

    def get_player_by_id(self, player_id: int) -> Player | None:
        return (
            self.db.query(Player)
            .filter(Player.id == player_id)
            .first()
        )

    def get_user(self, discord_user_id: str) -> DiscordUser | None:
        return (
            self.db.query(DiscordUser)
            .filter(DiscordUser.discord_user_id == discord_user_id)
            .first()
        )

    def delete_user(self, user: DiscordUser):
        self.db.delete(user)
        self.db.commit()

    def delete_all_users(self):
        self.db.query(DiscordUser).delete()
        self.db.commit()


    def get_steam_discord_link(self, player_id: int) -> DiscordUser | None:
        return (
            self.db.query(DiscordUser)
            .filter(DiscordUser.player_id == player_id)
            .first()
        )

    def get_guild_member(self, guild_id: int, discord_user_id: str) -> GuildMembership | None:
        return (
            self.db.query(GuildMembership)
            .filter(
                GuildMembership.guild_id == guild_id,
                GuildMembership.discord_user_id == discord_user_id
            )
            .first()
        )

    def delete_guild_member(self, membership: GuildMembership):
        self.db.delete(membership)
        self.db.commit()

    def delete_all_members(self):
        self.db.query(GuildMembership).delete()
        self.db.commit()

    def get_map(self, map_name: str) -> Map | None:
        return (
            self.db.query(Map)
            .filter(Map.name == map_name)
            .first()
        )
    
    def delete_map(self, cs_map: Map):
        self.db.delete(cs_map)
        self.db.commit()

    def get_guild(self, guild_id: str) -> Guild | None:
        return (
            self.db.query(Guild)
            .filter(Guild.guild_id == guild_id)
            .first()
        )

    def delete_guild(self, guild: Guild):
        self.db.delete(guild)
        self.db.commit()

    def delete_all_guilds(self):
        self.db.query(Guild).delete()
        self.db.commit()

    def get_match(self, file_hash: str) -> Match | None:
        return (
            self.db.query(Match)
            .filter(Match.file_hash == file_hash)
            .first()
        )

    def delete_match(self, match: Match):
        self.db.delete(match)
        self.db.commit()

    def get_player_match_stats(self, player_id: int, match_id: int) -> PlayerMatchStats | None:
        return (
            self.db.query(PlayerMatchStats)
            .filter(
                PlayerMatchStats.player_id == player_id,
                PlayerMatchStats.match_id == match_id
            )
            .first()
        )

    def delete_player_stats(self, player_stats: PlayerMatchStats):
        self.db.delete(player_stats)
        self.db.commit()

    def get_round(self, match_id: int, round_number: int) -> Round | None:
        return (
            self.db.query(Round)
            .filter(
                Round.match_id == match_id,
                Round.round_number == round_number
            )
            .first()
        )

    def delete_rounds(self, rounds: list[Round]):
        for r in rounds:
            self.db.delete(r)
        self.db.commit()

    def get_kill_event(self, victim_id: int, tick: int) -> KillEvent | None:
        return (
            self.db.query(KillEvent)
            .filter(
                KillEvent.victim_id == victim_id,
                KillEvent.tick == tick
            )
            .first()
        )

    def get_kill_event_by_id(self, event_id: int) -> KillEvent | None:
        return (
            self.db.query(KillEvent)
            .filter(KillEvent.id == event_id)
            .first()
        )

    def delete_kill_event(self, event: KillEvent):
        self.db.delete(event)
        self.db.commit()

    def get_nade_event(self, player_id: int, tick: int) -> GrenadeEvent | None:
        return (
            self.db.query(GrenadeEvent)
            .filter(
                GrenadeEvent.player_id == player_id,
                GrenadeEvent.tick == tick
            )
            .first()
        )

    def get_nade_event_by_id(self, event_id: int) -> GrenadeEvent | None:
        return (
            self.db.query(GrenadeEvent)
            .filter(GrenadeEvent.id == event_id)
            .first()
        )

    def delete_nade_event(self, event: GrenadeEvent):
        self.db.delete(event)
        self.db.commit()

    def get_snapshot(self, event: KillEvent | GrenadeEvent) -> PlayerPositionSnapshot | None:
        query = (self.db.query(PlayerPositionSnapshot))

        if isinstance(event, KillEvent):
            player_id = event.killer_id or event.victim_id
            query = query.filter(
                PlayerPositionSnapshot.kill_event_id == event.id,
                PlayerPositionSnapshot.player_id == player_id
                )

        elif isinstance(event, GrenadeEvent):
            player_id = event.player_id
            query = query.filter(
                PlayerPositionSnapshot.grenade_event_id == event.id,
                PlayerPositionSnapshot.player_id == player_id
            )

        return query.first()

    def delete_snapshots(self, snapshots: list[PlayerPositionSnapshot]):
        for s in snapshots:
            self.db.delete(s)
        self.db.commit()


"""
how to use IFF in sql alchemy:

from sqlalchemy import func, select

query = select(
    func.iif(
        Event.kill_event_id.is_not(None),
        "Kill event",
        "Grenade event",
    ).label("event_type")
)

"""

        