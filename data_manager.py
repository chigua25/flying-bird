"""
============================================================
  用户数据管理系统  v1.0
============================================================
  功能：保存游戏历史分数，退出程序后数据不丢失
  存储方式：JSON 文件（桌面双击就能打开看）
  依赖：Python 标准库，无需安装任何东西

  使用示例：
      from data_manager import DataManager
      dm = DataManager("bird_data.json")
      dm.add_score(42)                    # 保存一条分数
      print(dm.get_best_score())          # 查看最高分
      print(dm.get_all_scores())          # 查看所有历史
============================================================
"""

import json
import os
import shutil
from datetime import datetime


class DataManager:
    """用户数据管理器——负责分数的保存、读取、统计"""

    def __init__(self, file_path: str = "user_data.json"):
        self.file_path = file_path
        self.data = self._load()

    # ── 内部方法 ──

    def _load(self) -> dict:
        if not os.path.exists(self.file_path):
            return {"scores": []}
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            print(f"  Data file corrupted, reset: {self.file_path}")
            return {"scores": []}

    def _save(self):
        temp_path = self.file_path + ".tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            shutil.move(temp_path, self.file_path)
        except Exception as e:
            print(f"  Save failed: {e}")

    # ── 公开方法 ──

    def add_score(self, score: int):
        record = {
            "score": score,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.data["scores"].append(record)
        self._save()

    def get_all_scores(self) -> list:
        return self.data["scores"]

    def get_best_score(self) -> int:
        if not self.data["scores"]:
            return 0
        return max(s["score"] for s in self.data["scores"])

    def get_recent_scores(self, n: int = 5) -> list:
        return self.data["scores"][-n:]

    def get_total_games(self) -> int:
        return len(self.data["scores"])

    def get_average_score(self) -> float:
        if not self.data["scores"]:
            return 0.0
        total = sum(s["score"] for s in self.data["scores"])
        return round(total / len(self.data["scores"]), 1)

    def clear_all(self):
        self.data = {"scores": []}
        self._save()

    def get_stats(self) -> dict:
        scores = self.data["scores"]
        if not scores:
            return {
                "total_games": 0,
                "best_score": 0,
                "average_score": 0.0,
                "latest_score": 0,
            }
        return {
            "total_games": len(scores),
            "best_score": max(s["score"] for s in scores),
            "average_score": round(
                sum(s["score"] for s in scores) / len(scores), 1
            ),
            "latest_score": scores[-1]["score"],
        }


if __name__ == "__main__":
    print("=" * 50)
    print("  DataManager Demo")
    print("=" * 50)

    dm = DataManager("demo_data.json")
    dm.clear_all()

    print("\n>> Saving 3 scores...")
    dm.add_score(30)
    dm.add_score(55)
    dm.add_score(42)

    print("\n>> All history:")
    for s in dm.get_all_scores():
        print(f"   {s['date']}  ->  {s['score']} pts")

    print("\n>> Stats:")
    stats = dm.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")

    dm.clear_all()
    if os.path.exists("demo_data.json"):
        os.remove("demo_data.json")

    print("\nDone!")
    print("=" * 50)
