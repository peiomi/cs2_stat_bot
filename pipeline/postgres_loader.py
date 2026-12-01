from app.models import Player, Map, DiscordUser, GuildMember, Guild, Round, Match, PlayerMatchStats
from app.database import SessionLocal

class PostgresLoader():
    def __init__(self):
        self.db = SessionLocal()

    def load_players(self, players):
        for _, row in players.iterrows():
            existing_player = (
                self.db.query(Player)
                .filter(Player.steam_id == row["steamid"])
                .first()
            )

            if not existing_player:
                player = Player(
                    steam_id=row["steamid"],
                    name=row["name"]
                )
                self.db.add(player)
        self.db.commit()

    def load_player(self, player):
        existing_player = (
            self.db.query(Player)
            .filter(Player.steam_id == player.steam_id)
            .first()
        )

        if existing_player:
            return existing_player

        
        self.db.add(player)
        self.db.commit()
        self.db.refresh(player)

        return player


    def load_user(self, user, player):
        existing_user = (
            self.db.query(DiscordUser)
            .filter(DiscordUser.discord_user_id == user.discord_user_id)
            .first()
        )

        existing_link = (
            self.db.query(DiscordUser)
            .filter(DiscordUser.player_id == player.id)
            .first()
        )

        if existing_user:
            raise Exception("Discord user already linked to a Steam account")

        if existing_link:
            raise Exception("Steam account already linked to another Discord user")
        

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def load_guild_member(self, guild_member):
        existing_member = (
            self.db.query(GuildMember)
            .filter(
                GuildMember.guild_id == guild_member.guild_id,
                GuildMember.discord_user_id == guild_member.discord_user_id
            )
            .first()
        )

        if existing_member:
            return existing_member

        self.db.add(guild_member)
        self.db.commit()
        self.db.refresh(guild_member)

        return guild_member

    def load_map(self, map_name: str):
        existing_map = (
            self.db.query(Map)
            .filter(Map.name == map_name)
            .first()
        )

        if existing_map:
            return existing_map

        cs_map = Map(
            name=map_name
        )
        self.db.add(cs_map)
        self.db.commit()
        self.db.refresh(cs_map)

        return cs_map

    def load_guild(self, guild):
        existing_guild = (
            self.db.query(Guild)
            .filter(Guild.guild_id == guild.guild_id)
            .first()
        )

        if existing_guild:
            return existing_guild

        self.db.add(guild)
        self.db.commit()
        self.db.refresh(guild)

        return guild

    def load_match(self, cs_match):
        existing_match = (
            self.db.query(Match)
            .filter(Match.file_hash == cs_match.file_hash)
            .first()
        )

        if existing_match:
            return existing_match

        self.db.add(cs_match)
        self.db.commit()
        self.db.refresh(cs_match)

        return cs_match

    def load_rounds(self, match_id, rounds):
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
                winning_side=r["winning_side"]
            )
            for r in rounds
            if r["round_number"] not in existing_round_nums
        ]

        if new_rounds:
            self.db.add_all(new_rounds)
            self.db.commit()

    def load_player_match_stats(self, player_stats):
        existing_match_stats = (
            self.db.query(PlayerMatchStats)
            .filter(
                PlayerMatchStats.player_id == player_stats.player_id,
                PlayerMatchStats.match_id == player_stats.match_id
            )
            .first()
        )

        if existing_match_stats:
            return existing_match_stats

        self.db.add(player_stats)
        self.db.commit()
        self.db.refresh(player_stats)

        return player_stats
