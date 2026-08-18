"""
Сервис для работы с опросами и голосованиями.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from services.base import BaseService
from core.database import db
from utils.formatters import parse_time_spec


class PollService(BaseService):
    """Управление опросами и голосованиями"""
    
    # =====================================================================
    # ПРОСТЫЕ ОПРОСЫ
    # =====================================================================
    
    def get_simple_poll(self) -> Optional[Dict]:
        """Получить текущий простой опрос"""
        polls = db.get_polls()
        return polls.get("simple")
    
    def save_simple_poll(self, poll: Dict):
        """Сохранить простой опрос"""
        polls = db.get_polls()
        polls["simple"] = poll
        db.save_polls(polls)
    
    def create_simple_poll(self, guild_id: str, channel_id: str, creator_id: str,
                           title: str, options: List[str], hours: float = 24) -> Dict:
        """Создать простой опрос"""
        poll = {
            "id": f"sp_{int(datetime.now().timestamp())}",
            "guild_id": str(guild_id),
            "channel_id": str(channel_id),
            "creator_id": str(creator_id),
            "title": title,
            "ends_at": (datetime.now() + timedelta(hours=hours)).isoformat(),
            "options": [{"label": o.strip(), "voters": []} for o in options if o.strip()],
            "finished": False,
            "message_id": None
        }
        self.save_simple_poll(poll)
        return poll
    
    def vote_simple(self, poll: Dict, user_id: str, option_index: int) -> bool:
        """Проголосовать в простом опросе"""
        if poll.get("finished") or not poll.get("options"):
            return False
        
        if option_index < 0 or option_index >= len(poll["options"]):
            return False
        
        # Удаляем старый голос пользователя
        for opt in poll["options"]:
            if str(user_id) in opt["voters"]:
                opt["voters"].remove(str(user_id))
        
        # Добавляем новый
        poll["options"][option_index]["voters"].append(str(user_id))
        self.save_simple_poll(poll)
        return True
    
    def finish_simple_poll(self, poll: Dict) -> Dict:
        """Завершить опрос и получить результаты"""
        poll["finished"] = True
        self.save_simple_poll(poll)
        
        results = sorted(poll["options"], key=lambda o: -len(o["voters"]))
        total = sum(len(o["voters"]) for o in poll["options"])
        
        return {
            "title": poll["title"],
            "results": results,
            "total": total
        }
    
    # =====================================================================
    # ОПРОС-ГОЛОСОВАНИЕ
    # =====================================================================
    
    def get_pollvote(self) -> Optional[Dict]:
        """Получить текущее опрос-голосование"""
        polls = db.get_polls()
        return polls.get("pollvote")
    
    def save_pollvote(self, pv: Dict):
        """Сохранить опрос-голосование"""
        polls = db.get_polls()
        polls["pollvote"] = pv
        db.save_polls(polls)
    
    def create_pollvote(self, guild_id: str, channel_id: str, creator_id: str,
                        poll_title: str, vote_title: str,
                        poll_hours: float, vote_hours: float,
                        poll_reminder: float = 6, vote_reminder: float = 4,
                        custom_buttons: List[str] = None) -> Dict:
        """Создать опрос-голосование"""
        pv = {
            "id": f"pv_{int(datetime.now().timestamp())}",
            "guild_id": str(guild_id),
            "channel_id": str(channel_id),
            "creator_id": str(creator_id),
            "poll_title": poll_title,
            "vote_title": vote_title,
            "phase": "poll",
            "poll_hours": poll_hours,
            "poll_reminder": poll_reminder,
            "vote_hours": vote_hours,
            "vote_reminder": vote_reminder,
            "ends_at": (datetime.now() + timedelta(hours=poll_hours)).isoformat(),
            "next_reminder_at": (datetime.now() + timedelta(hours=poll_reminder)).isoformat(),
            "custom_buttons": custom_buttons or [],
            "entries": {},
            "votes": {},
            "finished": False,
            "message_id": None,
            "stats_message_id": None
        }
        self.save_pollvote(pv)
        return pv
    
    def add_pollvote_entry(self, pv: Dict, user_id: str, text: str, name: str, tag: str = None) -> bool:
        """Добавить вариант в опрос"""
        if pv.get("finished") or pv.get("phase") != "poll":
            return False
        
        pv["entries"][str(user_id)] = {
            "text": text,
            "name": name,
            "tag": tag
        }
        self.save_pollvote(pv)
        return True
    
    def vote_pollvote(self, pv: Dict, user_id: str, entry_user_id: str) -> bool:
        """Проголосовать за вариант"""
        if pv.get("finished") or pv.get("phase") != "vote":
            return False
        
        if entry_user_id not in pv["entries"]:
            return False
        
        pv["votes"][str(user_id)] = entry_user_id
        self.save_pollvote(pv)
        return True
    
    def compute_vote_results(self, pv: Dict) -> Tuple[List[Dict], int]:
        """Подсчитать результаты голосования"""
        total = len(pv.get("votes", {}))
        results = []
        
        for uid, entry in pv["entries"].items():
            cnt = sum(1 for v in pv.get("votes", {}).values() if v == uid)
            percent = (cnt / total * 100) if total else 0.0
            results.append({
                "uid": uid,
                "label": entry["text"],
                "name": entry["name"],
                "votes": cnt,
                "percent": percent
            })
        
        results.sort(key=lambda r: -r["votes"])
        return results, total
    
    def start_vote_phase(self, pv: Dict):
        """Перейти к фазе голосования"""
        pv["phase"] = "vote"
        pv["votes"] = {}
        pv["ends_at"] = (datetime.now() + timedelta(hours=pv["vote_hours"])).isoformat()
        pv["next_reminder_at"] = (datetime.now() + timedelta(hours=pv["vote_reminder"])).isoformat()
        self.save_pollvote(pv)
    
    def finish_pollvote(self, pv: Dict) -> Dict:
        """Завершить опрос-голосование"""
        pv["finished"] = True
        self.save_pollvote(pv)
        
        results, total = self.compute_vote_results(pv)
        return {
            "title": pv["vote_title"],
            "results": results,
            "total": total
        }
