"""
Сервис для работы с розыгрышами.
"""

import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from services.base import BaseService
from core.database import db


class GiveawayService(BaseService):
    """Управление розыгрышами"""
    
    def get_giveaways(self) -> Dict:
        """Получить все розыгрыши"""
        return db.get_giveaways().get("giveaways", {})
    
    def save_giveaways(self, data: Dict):
        """Сохранить розыгрыши"""
        db.save_giveaways({"giveaways": data})
    
    def create_giveaway(self, guild_id: str, channel_id: str,
                        prize: str, winners: int, hours: float) -> Dict:
        """Создать розыгрыш"""
        gid = f"gw_{int(datetime.now().timestamp())}"
        giveaway = {
            "id": gid,
            "guild_id": str(guild_id),
            "channel_id": str(channel_id),
            "prize": prize,
            "winners": max(1, int(winners)),
            "ends_at": (datetime.now() + timedelta(hours=hours)).isoformat(),
            "participants": [],
            "finished": False,
            "message_id": None
        }
        
        data = self.get_giveaways()
        data[gid] = giveaway
        self.save_giveaways(data)
        return giveaway
    
    def get_active_giveaway(self) -> Optional[Dict]:
        """Найти активный розыгрыш"""
        data = self.get_giveaways()
        for giveaway in data.values():
            if not giveaway.get("finished"):
                return giveaway
        return None
    
    def join_giveaway(self, giveaway: Dict, user_id: str) -> bool:
        """Участвовать в розыгрыше (toggle)"""
        uid = str(user_id)
        if giveaway.get("finished"):
            return False
        
        if uid in giveaway["participants"]:
            giveaway["participants"].remove(uid)
        else:
            giveaway["participants"].append(uid)
        
        data = self.get_giveaways()
        data[giveaway["id"]] = giveaway
        self.save_giveaways(data)
        return True
    
    def finish_giveaway(self, giveaway: Dict) -> Tuple[List[str], bool]:
        """Завершить розыгрыш и выбрать победителей"""
        if giveaway.get("finished"):
            return [], False
        
        giveaway["finished"] = True
        participants = giveaway.get("participants", [])
        
        # Выбираем победителей
        winners = random.sample(participants, min(len(participants), giveaway["winners"])) if participants else []
        
        data = self.get_giveaways()
        data[giveaway["id"]] = giveaway
        self.save_giveaways(data)
        
        return winners, True
