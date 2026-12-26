from pydantic import BaseModel, ConfigDict

class GuildMembershipBase(BaseModel):
    nickname: str | None = None
    member_role: str | None = None

class GuildMembershipCreate(GuildMembershipBase):
    discord_user_id: int

class GuildMembershipResponse(GuildMembershipBase):
    id: int
    guild_id: int
    discord_user_id: int

    model_config = ConfigDict(from_attributes=True)

class GuildMembershipUpdate(BaseModel):
    nickname: str | None = None
    member_role: str | None = None