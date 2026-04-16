#!/usr/bin/env python
"""Запуск сканирования репозитория Kolesa.kz"""

import os
import sys
import yaml
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем путь к src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from scanners.code_scanner import MultiLayerScanner, CodeScannerConfig
from agents.llm_client import LocalLLMClient
from orchestration.agent_orchestrator import AgentOrchestrator
from telegram_notifier import TelegramNotifier


def main():
    print("=" * 60)
    print("Kazakhstan Security Agent - Scanning Kolesa.kz Repository")
    print("=" * 60)

    # 1. Загружаем конфиг
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # 2. Берем первый репозиторий из списка
    repo = config["repositories"][0]
    repo_path = repo["path"]

    print(f"\n[DIR] Scanning repository: {repo['name']}")
    print(f"   Path: {repo_path}")
    print(f"   Languages: {repo['languages']}")

    # 3. Проверяем, существует ли папка
    if not os.path.exists(repo_path):
        print(f"❌ ERROR: Repository path not found: {repo_path}")
        print("   Make sure you cloned the repository to the correct location")
        return

    # 4. Инициализируем LLM (локальный, 8GB RAM)
    print("\n[AI] Initializing Local LLM (Qwen 2.5 3B)...")
    llm = LocalLLMClient()

    if not llm.health_check():
        print("[!] WARNING: LLM endpoint not reachable. Make sure Ollama is running.")
        print("   Run: ollama serve")

    # 5. Настраиваем сканер
    print("\n[SCAN] Configuring security scanners...")
    scanner_config = CodeScannerConfig()
    scanner_config.target_languages = repo["languages"]
    scanner_config.semgrep_enabled = True
    scanner_config.bandit_enabled = True
    scanner_config.codeql_enabled = False  # CodeQL требует больше ресурсов
    scanner_config.llm_review_enabled = True

    # 6. Запускаем сканирование
    print(f"\n[START] Starting security scan of {repo['name']}...")
    scanner = MultiLayerScanner(scanner_config, llm)
    result = scanner.scan_repository(repo_path)

    # 7. Выводим результаты
    print("\n" + "=" * 60)
    print("[REPORT] SCAN RESULTS")
    print("=" * 60)
    print(f"Total findings: {result.total_findings}")
    print(f"Critical: {len(result.critical_findings)}")

    for scan_result in result.scanner_results:
        print(f"\n  [TOOL] {scan_result.scanner.upper()}:")
        print(f"     Findings: {len(scan_result.findings)}")
        print(f"     Severity: {scan_result.severity_counts}")
        if scan_result.errors:
            print(f"     Errors: {scan_result.errors}")

    # 8. Показываем критичные находки
    if result.critical_findings:
        print("\n" + "=" * 60)
        print("[!] CRITICAL FINDINGS (requires architect approval)")
        print("=" * 60)
        for i, finding in enumerate(result.critical_findings[:5], 1):
            msg = (
                finding.get("extra", {}).get("message")
                or finding.get("issue_text")
                or finding.get("message", "No message")
            )
            print(f"\n  {i}. {finding.get('scanner', 'unknown')}")
            print(f"     {msg[:200]}")

    # 9. Сохраняем отчет
    report_path = (
        f"./reports/scan_{repo['name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    os.makedirs("./reports", exist_ok=True)
    scanner.export_json(result, report_path)
    print(f"\n[FILE] Report saved to: {report_path}")

    # 10. Отправка уведомлений в Telegram
    if config["scanning"].get("notify_telegram"):
        tg = TelegramNotifier()
        if tg.enabled:
            total_critical = sum(
                s.severity_counts.get("critical", 0) for s in result.scanner_results
            )
            total_high = sum(
                s.severity_counts.get("high", 0) for s in result.scanner_results
            )
            tg.send_bilingual_report(
                result.total_findings, total_critical, total_high, repo["name"]
            )

            for finding in result.critical_findings[:3]:
                tg.send_vulnerability_alert(finding, repo["name"])

    # 11. Если нужно авто-исправление
    if config["scanning"]["auto_fix"] and result.critical_findings:
        print("\n[TOOL] Generating automatic fixes...")
        # Здесь будет код создания PR
        # (добавим позже)

    print("\n[OK] Scan completed!")


if __name__ == "__main__":
    from datetime import datetime

    main()
