from app.models import Player, Map, DiscordUser, GuildMembership, Guild, Round, Match, PlayerMatchStats
from app.database import SessionLocal
from .queries import Queries
from pandas import DataFrame

class PostgresLoader():
    def __init__(self):
        self.db = SessionLocal()
        self.query = Queries(self.db)

    def load_players(self, players: DataFrame) -> list[Player]:
        loaded_players = []
        for _, row in players.iterrows():
            existing_player = self.query.get_player(row["steamid"])

            if not existing_player:
                player = Player(
                    steam_id=row["steamid"],
                    player_name=row["name"]
                )
                self.db.add(player)
                self.db.flush()
                loaded_players.append(player)

        self.db.commit()

        return loaded_players

    def load_player(self, player: Player) -> Player:
        existing_player = self.query.get_player(player.steam_id)

        if existing_player:
            return existing_player

        
        self.db.add(player)
        self.db.commit()
        self.db.refresh(player)

        return player


    def load_user(self, user: DiscordUser, player: Player) -> DiscordUser:
        existing_user = self.query.get_user(user.discord_user_id)
        existing_link = self.query.get_steam_discord_link(player.id)

        if existing_user:
            raise Exception("Discord user already linked to a Steam account")

        if existing_link:
            raise Exception("Steam account already linked to another Discord user")
        

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def load_guild_member(self, guild_membership: GuildMembership) -> GuildMembership:
        existing_member = self.query.get_guild_member(
            guild_membership.guild_id, 
            guild_membership.discord_user_id
        )
        
        if existing_member:
            return existing_member

        self.db.add(guild_membership)
        self.db.commit()
        self.db.refresh(guild_membership)

        return guild_membership

    def load_map(self, map_name: str) -> Map:
        existing_map = self.query.get_map(map_name)

        if existing_map:
            return existing_map

        cs_map = Map(
            name=map_name
        )
        self.db.add(cs_map)
        self.db.commit()
        self.db.refresh(cs_map)

        return cs_map

    def load_guild(self, guild: Guild) -> Guild:
        existing_guild = self.query.get_guild(guild.guild_id)

        if existing_guild:
            return existing_guild

        self.db.add(guild)
        self.db.commit()
        self.db.refresh(guild)

        return guild

    def load_match(self, cs_match: Match) -> Match:
        existing_match = self.query.get_match(cs_match.file_hash)

        if existing_match:
            return existing_match

        self.db.add(cs_match)
        self.db.commit()
        self.db.refresh(cs_match)

        return cs_match

    def load_rounds(self, match_id: int, rounds: list[dict]):
        existing_round_nums = {
            r_num for (r_num,) in (
                self.db.query(Round.round_number)
                .filter(Round.match_id == match_id)
                .all()
            )
        }
        
        new_rounds = [
            Round(
                match_id=match_id,
                round_number=r["round_number"],
                winning_side=r["winning_side"],
                start_tick=r["start_tick"],
                end_tick=r["end_tick"]
            )
            for r in rounds
            if r["round_number"] not in existing_round_nums
        ]

        if new_rounds:
            self.db.add_all(new_rounds)
            self.db.commit()
            
            return new_rounds

    def load_player_match_stats(self, player_stats: PlayerMatchStats) -> PlayerMatchStats:
        existing_match_stats = self.query.get_player_match_stats(
            player_stats.player_id, 
            player_stats.match_id
        )
        
        if existing_match_stats:
            return existing_match_stats

        self.db.add(player_stats)
        self.db.commit()
        self.db.refresh(player_stats)

        return player_stats

    def load_kill_events(self, kill_events: list[KillEvent]) -> list[KillEvent]:
        events = []
        for event in kill_events:
            existing_event = self.query.get_kill_event(event.victim_id, event.tick)

            if existing_event:
                events.append(existing_event)
                continue
            
            self.db.add(event)
            self.db.commit()
            self.db.refresh(event)

            events.append(event)

        return events

    def load_nade_events(self, nade_events: list[GrenadeEvent]) -> list[GrenadeEvent]:
        events = []
        for event in nade_events:
            existing_event = self.query.get_nade_event(event.player_id, event.tick)

            if existing_event:
                events.append(existing_event)
                continue

            self.db.add(event)
            self.db.commit()
            self.db.refresh(event)

            events.append(event)

        return events

    def load_snapshots(self, snapshots: list[PlayerPositionSnapshot]) -> list[PlayerPositionSnapshot]:
        loaded_snapshots = []
        for snapshot in snapshots:
            if snapshot.kill_event_id:
                event = self.query.get_kill_event_by_id(snapshot.kill_event_id)
            elif snapshot.grenade_event_id:
                event = self.query.get_nade_event_by_id(snapshot.grenade_event_id)
            existing_snapshot = self.query.get_snapshot(event)

            if existing_snapshot:
                loaded_snapshots.append(existing_snapshot)
                continue

            self.db.add(snapshot)
            self.db.commit()
            self.db.refresh(snapshot)

            loaded_snapshots.append(snapshot)

        return loaded_snapshots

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
