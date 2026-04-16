#!/usr/bin/env python
"""Простой запуск сканирования без LangGraph и CrewAI"""

import os
import sys
import json
from datetime import datetime
from telegram_notifier import TelegramNotifier

# Добавляем путь к src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Импортируем только нужное
from scanners.code_scanner import MultiLayerScanner, CodeScannerConfig
from agents.llm_client import LocalLLMClient


def main():
    print("=" * 60)
    print("Kazakhstan Security Agent - Scanning Kolesa.kz Repository")
    print("=" * 60)

    # Путь к репозиторию Kolesa
    repo_path = "./repos/wooppay"

    print(f"\n📂 Scanning repository: {repo_path}")

    # Проверяем, существует ли папка
    if not os.path.exists(repo_path):
        print(f"❌ ERROR: Repository path not found: {repo_path}")
        print("\n   Solutions:")
        print("   1. Create folder: mkdir repos\\wooppay")
        print("   2. Clone kolesa repo: git clone https://github.com/kolesa-team/wooppay.git repos/wooppay")
        return

    # Инициализируем LLM
    print("\n🤖 Initializing Local LLM (Qwen 2.5 3B)...")
    try:
        llm = LocalLLMClient()
        if llm.health_check():
            print("✅ LLM is reachable!")
            print(f"   Model: {llm.model}")
            print(f"   Endpoint: {llm.endpoint}")
        else:
            print("⚠️  WARNING: LLM endpoint not reachable.")
            print("   Make sure Ollama is running: ollama serve")
            return
    except Exception as e:
        print(f"❌ LLM initialization failed: {e}")
        return

    # Настраиваем сканер
    print("\n🔍 Configuring security scanners...")
    scanner_config = CodeScannerConfig()
    scanner_config.target_languages = ["php", "javascript", "python"]
    scanner_config.semgrep_enabled = True
    scanner_config.bandit_enabled = False
    scanner_config.codeql_enabled = False
    scanner_config.llm_review_enabled = True

    print(f"   Languages: {scanner_config.target_languages}")
    print(f"   Semgrep: {scanner_config.semgrep_enabled}")
    print(f"   LLM Review: {scanner_config.llm_review_enabled}")

    # Запускаем сканирование
    print(f"\n🚀 Starting security scan...")
    print("   (This may take a few moments)\n")

    scanner = MultiLayerScanner(scanner_config, llm)

    try:
        result = scanner.scan_repository(repo_path)

        # Выводим результаты
        print("\n" + "=" * 60)
        print("📊 SCAN RESULTS")
        print("=" * 60)
        print(f"Total findings: {result.total_findings}")
        print(f"Critical findings: {len(result.critical_findings)}")

        for scan_result in result.scanner_results:
            print(f"\n  🔧 {scan_result.scanner.upper()}:")
            print(f"     Findings: {len(scan_result.findings)}")
            print(f"     Severity: {scan_result.severity_counts}")
            if scan_result.errors:
                print(f"     Errors: {scan_result.errors[:2]}")

        # Показываем критические находки
        if result.critical_findings:
            print("\n" + "=" * 60)
            print("🚨 CRITICAL FINDINGS (need attention)")
            print("=" * 60)
            for i, finding in enumerate(result.critical_findings[:5], 1):
                print(f"\n  {i}. Scanner: {finding.get('scanner', 'unknown')}")
                if 'message' in finding:
                    print(f"     Message: {finding['message'][:200]}")
                elif 'extra' in finding and 'message' in finding['extra']:
                    print(f"     Message: {finding['extra']['message'][:200]}")
                if 'path' in finding:
                    print(f"     File: {finding['path']}")

        # LLM Review
        if result.llm_review:
            print("\n" + "=" * 60)
            print("🤖 LLM REVIEW")
            print("=" * 60)
            review = result.llm_review.get('review', 'No review generated')
            print(review[:800])
            if len(review) > 800:
                print("   ... (truncated)")

        print("\n✅ Scan completed!")

        # Отправка в Telegram
        notifier = TelegramNotifier()

        # Считаем правильно: просто суммируем готовые счетчики по каждому сканеру
        critical_count = sum(r.severity_counts.get("critical", 0) for r in result.scanner_results)
        high_count = sum(r.severity_counts.get("high", 0) for r in result.scanner_results)

        # Отправляем сводку
        notifier.send_bilingual_report(
            total_findings=result.total_findings,
            critical=critical_count,
            high=high_count,
            repo_name="Kolesa.kz (wooppay)"
        )

        # Отправляем каждое критическое нарушение отдельно
        for finding in result.critical_findings:
            notifier.send_vulnerability_alert(finding, "Kolesa.kz")

        # Сохраняем отчет
        report_dir = "./reports"
        os.makedirs(report_dir, exist_ok=True)
        report_path = f"{report_dir}/scan_wooppay_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        scanner.export_json(result, report_path)
        print(f"\n📄 Report saved to: {report_path}")

    except Exception as e:
        print(f"❌ Scan failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()