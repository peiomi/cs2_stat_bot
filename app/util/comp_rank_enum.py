from enum import IntEnum

class CSRank(IntEnum):
    UNRANKED = 0
    SILVER_1 = 1
    SILVER_2 = 2
    SILVER_3 = 3
    SILVER_4 = 4
    SILVER_ELITE = 5
    SILVER_ELITE_MASTER = 6
    GOLD_NOVA_1 = 7
    GOLD_NOVA_2 = 8
    GOLD_NOVA_3 = 9
    GOLD_NOVA_MASTER = 10
    MASTER_GUARDIAN_1 = 11
    MASTER_GUARDIAN_2 = 12
    MASTER_GUARDIAN_ELITE = 13
    DISTINGUISHED_MASTER_GUARDIAN = 14
    LEGENDARY_EAGLE = 15
    LEGENDARY_EAGLE_MASTER = 16
    SUPREME = 17
    GLOBAL_ELITE = 18

    @property
    def display_name(self) -> str:
        names = {
            CSRank.UNRANKED: "Unranked",
            CSRank.SILVER_1: "Silver I",
            CSRank.SILVER_2: "Silver II",
            CSRank.SILVER_3: "Silver III",
            CSRank.SILVER_4: "Silver IV",
            CSRank.SILVER_ELITE: "Silver Elite",
            CSRank.SILVER_ELITE_MASTER: "Silver Elite Master",
            CSRank.GOLD_NOVA_1: "Gold Nova I",
            CSRank.GOLD_NOVA_2: "Gold Nova II",
            CSRank.GOLD_NOVA_3: "Gold Nova III",
            CSRank.GOLD_NOVA_MASTER: "Gold Nova Master",
            CSRank.MASTER_GUARDIAN_1: "Master Guardian I",
            CSRank.MASTER_GUARDIAN_2: "Master Guardian II",
            CSRank.MASTER_GUARDIAN_ELITE: "Master Guardian Elite",
            CSRank.DISTINGUISHED_MASTER_GUARDIAN: "Distinguished Master Guardian",
            CSRank.LEGENDARY_EAGLE: "Legendary Eagle",
            CSRank.LEGENDARY_EAGLE_MASTER: "Legendary Eagle Master",
            CSRank.SUPREME: "Supreme Master First Class",
            CSRank.GLOBAL_ELITE: "The Global Elite"
        }
        return names.get(self, "Unknown Rank")