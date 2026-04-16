"""Автоматический мониторинг изменений в репозитории Kolesa"""

import time
import subprocess
import os
from datetime import datetime
import yaml


class RepoWatcher:
    def __init__(self, repo_path, repo_name):
        self.repo_path = repo_path
        self.repo_name = repo_name
        self.last_commit = self.get_current_commit()

    def get_current_commit(self):
        """Получить текущий хэш коммита"""
        result = subprocess.run(
            ["git", "-C", self.repo_path, "rev-parse", "HEAD"],
            capture_output=True, text=True
        )
        return result.stdout.strip()

    def check_for_changes(self):
        """Проверить, были ли новые коммиты"""
        current = self.get_current_commit()
        if current != self.last_commit:
            print(f"[{datetime.now()}] New commit detected in {self.repo_name}!")
            print(f"  Old: {self.last_commit[:8]}")
            print(f"  New: {current[:8]}")

            # Запускаем сканирование
            os.system(f"python run_scan.py --repo {self.repo_name}")

            self.last_commit = current
            return True
        return False

    def watch(self, interval_seconds=300):  # проверять каждые 5 минут
        print(f"Watching {self.repo_name} for changes...")
        while True:
            try:
                self.check_for_changes()
                time.sleep(interval_seconds)
            except KeyboardInterrupt:
                print("\nStopping watcher...")
                break


if __name__ == "__main__":
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)

    for repo in config["repositories"]:
        watcher = RepoWatcher(repo["path"], repo["name"])
        watcher.watch()