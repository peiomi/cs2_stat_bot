from app.database import SessionLocal
from app.models import (
    Player, DiscordUser, GuildMember, Map, Guild, Match, PlayerMatchStats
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

    def get_steam_discord_link(self, player_id: int) -> DiscordUser | None:
        return (
            self.db.query(DiscordUser)
            .filter(DiscordUser.player_id == player_id)
            .first()
        )

    def get_guild_member(self, guild_id: int, discord_user_id: str) -> GuildMember | None:
        return (
            self.db.query(GuildMember)
            .filter(
                GuildMember.guild_id == guild_id,
                GuildMember.discord_user_id == discord_user_id
            )
            .first()
        )

    def delete_guild_member(self, member: GuildMember):
        self.db.delete(member)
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

    def get_kill_event(self, victim_id: int, tick: int) -> KillEvent | None:
        return (
            self.db.query(KillEvent)
            .filter(
                KillEvent.victim_id == victim_id,
                KillEvent.tick == tick
            )
            .first()
        )

    def get_nade_event(self, player_id: int, tick: int) -> GrenadeEvent | None:
        return (
            self.db.query(GrenadeEvent)
            .filter(
                GrenadeEvent.player_id == player_id,
                GrenadeEvent.tick == tick
            )
            .first()
        )

    def get_snapshot(self, event: KillEvent | GrenadeEvent) -> PlayerPositionSnapshot | None:
       query = (
        self.db.query(PlayerPositionSnapshot)
        .filter(PlayerPositionSnapshot.player_id == event.player_id)
       )

        if isinstance(event, KillEvent):
            query = query.filter(PlayerPositionSnapshot.kill_event_id == event.id)
        elif isinstance(event, GrenadeEvent):
            query = query.filter(PlayerPositionSnapshot.grenade_event_id == event.id)

        return query.first()


        