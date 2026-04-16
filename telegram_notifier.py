"""Telegram notifications for Security Agent (Russian/Kazakh) - BROADCAST"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()


class TelegramNotifier:
    """Send notifications to Telegram in Russian and Kazakh"""

    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "")

        # Load chat IDs from environment variable (comma-separated)
        chat_ids_str = os.getenv("TELEGRAM_CHAT_IDS", "")
        if chat_ids_str:
            self.chat_ids = [
                cid.strip() for cid in chat_ids_str.split(",") if cid.strip()
            ]
        else:
            # Default: load from TELEGRAM_CHAT_ID for backward compatibility
            default_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
            self.chat_ids = [default_chat_id] if default_chat_id else []

        self.enabled = bool(self.token and self.chat_ids)
        if self.enabled:
            print(
                f"[OK] Telegram configured. Broadcasting to {len(self.chat_ids)} users"
            )
        else:
            print(
                "[!] Telegram not configured - set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_IDS"
            )

    def send_message(self, message: str):
        """Send message to ALL users"""
        if not self.enabled:
            return False

        success_count = 0
        for chat_id in self.chat_ids:
            try:
                url = f"https://api.telegram.org/bot{self.token}/sendMessage"
                payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
                response = requests.post(url, json=payload, timeout=10)
                if response.status_code == 200:
                    success_count += 1
                    print(f"[OK] Sent to {chat_id}")
                else:
                    print(f"[!] Error for {chat_id}: {response.text}")
            except Exception as e:
                print(f"[!] Error for {chat_id}: {e}")

        print(f"[DONE] Total: {success_count}/{len(self.chat_ids)}")
        return success_count > 0

    def send_scan_summary(
        self,
        total_findings: int,
        critical: int,
        high: int,
        repo_name: str,
        lang: str = "ru",
    ):
        """Send scan summary"""
        if not self.enabled:
            return False

        medium_low = total_findings - critical - high
        if medium_low < 0:
            medium_low = 0

        if lang == "kz":
            if total_findings == 0:
                message = (
                    "[OK] <b>SKANIRU ATYKTALDЫ</b>\n\nRepository: "
                    + repo_name
                    + "\nTabylgan osaldyktar: 0\nBari taza!"
                )
            else:
                message = (
                    "[REPORT] <b>SKANU NATIZHELERI</b>\n\nRepository: "
                    + repo_name
                    + "\nBarlagy tabyldy: "
                    + str(total_findings)
                    + "\nCritical: "
                    + str(critical)
                    + "\nHigh: "
                    + str(high)
                    + "\nMedium/Low: "
                    + str(medium_low)
                )
        else:
            if total_findings == 0:
                message = (
                    "[OK] <b>SCAN COMPLETED</b>\n\nRepository: "
                    + repo_name
                    + "\nFound vulnerabilities: 0\nAll clean!"
                )
            else:
                message = (
                    "[REPORT] <b>SCAN RESULTS</b>\n\nRepository: "
                    + repo_name
                    + "\nTotal found: "
                    + str(total_findings)
                    + "\nCritical: "
                    + str(critical)
                    + "\nHigh: "
                    + str(high)
                    + "\nMedium/Low: "
                    + str(medium_low)
                )

        return self.send_message(message)

    def send_vulnerability_alert(self, finding: dict, repo_name: str, lang: str = "ru"):
        """Send vulnerability notification"""
        if not self.enabled:
            return False

        rule_id = finding.get("check_id", "unknown")
        message_text = ""

        if "message" in finding:
            message_text = finding["message"][:200]
        elif "extra" in finding and "message" in finding["extra"]:
            message_text = finding["extra"]["message"][:200]

        file_path = finding.get("path", "unknown")

        if lang == "kz":
            message = (
                "[!] <b>QAUIPSIZDIIK ESKERTUI</b>\n\nRepository: "
                + repo_name
                + "\nTuri: "
                + rule_id
                + "\n\nSipattama:\n"
                + message_text
                + "\n\nFile: "
                + file_path
            )
        else:
            message = (
                "[!] <b>VULNERABILITY ALERT</b>\n\nRepository: "
                + repo_name
                + "\nType: "
                + rule_id
                + "\n\nDescription:\n"
                + message_text
                + "\n\nFile: "
                + file_path
            )

        return self.send_message(message)

    def send_bilingual_report(
        self, total_findings: int, critical: int, high: int, repo_name: str
    ):
        """Send report in two languages to ALL users"""
        if not self.enabled:
            return False

        self.send_scan_summary(total_findings, critical, high, repo_name, lang="ru")
        self.send_scan_summary(total_findings, critical, high, repo_name, lang="kz")
        return True


if __name__ == "__main__":
    notifier = TelegramNotifier()
    notifier.send_message("[TEST] Broadcasting test to all users!")
