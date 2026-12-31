"""Smoke test headless di OmniMCP-Studio (QT_QPA_PLATFORM=offscreen).

Verifica in ordine:
  1. controllo prerequisiti (`--check` via le API dirette);
  2. pagina di controllo prerequisiti;
  3. configurazione guidata del primo avvio (applicazione completa);
  4. finestra principale in italiano e in inglese.

Uso (dalla radice del repository, con la venv attiva):
    QT_QPA_PLATFORM=offscreen .venv\\Scripts\\python.exe scripts\\smoke_headless.py
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# Cartella di stato SEMPRE temporanea: il wizard scrive state.json, quindi un
# LOCALAPPDATA reale verrebbe sovrascritto (omnimcp_dir, lingua, tema).
# Always force a temporary state directory: the wizard writes state.json, so a
# real LOCALAPPDATA would be overwritten.
os.environ["LOCALAPPDATA"] = str(Path(tempfile.mkdtemp(prefix="studio-smoke-")))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QGroupBox, QWidget, QWizard  # noqa: E402

from omnimcp_studio import __version__, i18n  # noqa: E402
from omnimcp_studio.app import MainWindow, _show_main_window  # noqa: E402
from omnimcp_studio.config import AppPaths, validate_env_text  # noqa: E402
from omnimcp_studio.firstrun import (  # noqa: E402
    blocking_failures,
    check_prerequisites,
    find_uv,
    needs_setup,
    report,
)
from omnimcp_studio.ui.first_run import (  # noqa: E402
    PrereqPage,
    SetupWizard,
    count_servers,
    create_servers_file,
    find_vendor,
    write_env,
)

FAILURES = 0


def check(label: str, condition) -> None:
    global FAILURES
    if not condition:
        FAILURES += 1
    print(f"[{'OK ' if condition else 'FAIL'}] {label}", flush=True)


def main() -> int:
    app = QApplication(sys.argv)
    paths = AppPaths().load_state()
    i18n.translator.set_language("it")

    # 1. prerequisiti ------------------------------------------------------
    checks = check_prerequisites(paths)
    check("check_prerequisites returns one entry per component", len(checks) == 7)
    check("bundled engine imports", all(c.ok for c in checks if c.key == "pr.engine"))
    check("no blocking failures", not blocking_failures(checks))
    critical, lines = report(paths)
    check("report prints one line per check", len(lines) == 3 + len(checks) + 1)
    check("report exit code is 0 without blocking failures", critical == 0)
    for code in ("it", "en"):
        i18n.translator.set_language(code)
        _, localized = report(paths)
        check(f"report localized ({code})", len(localized) == len(lines))
    i18n.translator.set_language("it")
    check("find_uv resolves", find_uv() is not None)
    check("find_vendor resolves", find_vendor() is not None)

    # 2. pagina prerequisiti -------------------------------------------------
    page = PrereqPage(paths)
    check("prereq page renders every check", page.tree.topLevelItemCount() == len(checks))
    check("prereq page header labels localized",
          page.tree.headerItem().text(0) == i18n.tr("prereq.col.check"))
    page.run_checks()
    check("prereq page re-check works", page.tree.topLevelItemCount() == len(checks))

    # 3. configurazione guidata ----------------------------------------------
    work = Path(tempfile.mkdtemp(prefix="studio-smoke-deploy-"))
    wizard = SetupWizard(paths)
    wizard.welcome_page.language.setCurrentIndex(
        wizard.welcome_page.language.findData("en")
    )
    wizard.environment_page.deployment.setText(str(work))
    config = wizard.config_page
    config.api_key.setText("sk-test-smoke")
    config.base_url.setText("https://example.invalid/v1")
    config.descriptor.setText("gpt-4o-mini")
    config.embedding.setText("text-embedding-3-small")
    config.index_name.setText("smoke_idx")
    config.qdrant_path.setText(str(work / "qdrant_data"))
    check("wizard has five pages", len(wizard.pageIds()) == 5)
    check("environment page completes when folder set",
          wizard.environment_page.isComplete() is True)
    check("config page completes when key set", wizard.config_page.isComplete() is True)

    # il pulsante "Avanti" deve essere disponibile su ogni pagina (regressione:
    # i campi "obbligatori" di QWizard lo lasciavano disabilitato); nell'ultima
    # pagina compare "Fine", che deve essere abilitato.
    wizard_nav = SetupWizard(paths)
    wizard_nav.show()
    last_id = wizard_nav.pageIds()[-1]
    for page_id in wizard_nav.pageIds():
        wizard_nav.setCurrentId(page_id)
        page = wizard_nav.currentPage()
        # senza deployment il campo chiave e' vuoto: simulo l'inserimento
        # dell'utente (su una macchina pulita la chiave va digitata).
        if isinstance(page, wizard.config_page.__class__) and not page.api_key.text():
            page.api_key.setText("sk-test-smoke")
            check("config page completes after typing a key", page.isComplete() is True)
        if page_id == last_id:
            check(f"wizard finish enabled on {type(page).__name__}",
                  wizard_nav.button(QWizard.WizardButton.FinishButton).isEnabled() is True)
        else:
            check(f"wizard next enabled on {type(page).__name__}",
                  wizard_nav.button(QWizard.WizardButton.NextButton).isEnabled() is True)
    wizard_nav.reject()
    for wiz_page in wizard._pages:
        wiz_page.initializePage()
    wizard.accept()
    check("wizard marks setup completed", paths.setup_completed is True)
    check("deployment applied", paths.omnimcp_dir == str(work))
    check("language applied and persisted",
          i18n.translator.language == "en" and paths.language == "en")

    env_file = work / ".env"
    check("env file written", env_file.exists())
    env_text = env_file.read_text(encoding="utf-8")
    check("env keeps api key", "OPENAI_API_KEY=sk-test-smoke" in env_text)
    check("env keeps index name", "INDEX_NAME=smoke_idx" in env_text)
    config_file = work / "mcp-servers.json"
    check("servers file created", config_file.exists())
    check("servers file parses", isinstance(count_servers(config_file), int))

    state_file = Path(os.environ["LOCALAPPDATA"]) / "OmniMCP-Studio" / "state.json"
    check("state file persisted", "setup_completed" in state_file.read_text(encoding="utf-8"))
    check("needs_setup false after apply", needs_setup(paths) is False)
    write_env(env_file, {"OPENAI_API_KEY": "sk-second"})
    merged = AppPaths().read_env_file(env_file)
    check("env merge preserves keys", merged.get("INDEX_NAME") == "smoke_idx")
    check("env merge updates key", merged.get("OPENAI_API_KEY") == "sk-second")

    i18n.translator.set_language("it")
    wizard2 = SetupWizard(paths)
    wizard2.retranslate()
    check("wizard retranslates", wizard2.windowTitle() == i18n.tr("wizard.title"))
    en_idx = wizard2.welcome_page.language.findData("en")
    wizard2.welcome_page.language.setCurrentIndex(en_idx)
    check("wizard live language switch updates title",
          wizard2.windowTitle() == i18n.STRINGS["en"]["wizard.title"])
    i18n.translator.set_language("it")

    # 4. finestra principale ---------------------------------------------------
    for language in ("it", "en"):
        i18n.translator.set_language(language)
        window = MainWindow(paths)
        check(f"main window created ({language})", window.tabs.count() == 6)
        window.retranslate()
        del window
    check("_show_main_window returns a window", _show_main_window(app, paths) is not None)

    # timbro di build: rende evidente quale codice è in esecuzione
    window = _show_main_window(app, paths)
    stamp = window.build_label.text()
    check("build stamp shows source mode", i18n.tr("build.source") in stamp)
    check("build stamp shows version", __version__ in stamp)
    check("build stamp shows a date", "20" in stamp)
    del window

    # 5. impostazioni: avvio automatico / manuale --------------------------------
    from omnimcp_studio import local_models, stats as stats_module
    from omnimcp_studio.ui.settings_view import SettingsView

    settings = SettingsView(paths)
    check("start mode radios exist",
          settings.start_auto.isChecked() is False and settings.start_manual.isChecked() is True)
    settings.start_auto.setChecked(True)
    settings.save()
    check("auto start mode persisted", paths.start_mode == "auto")
    settings.start_manual.setChecked(True)
    settings.save()
    check("manual start mode persisted", paths.start_mode == "manual")

    # provider modelli locali: opzioni, persistenza e piano
    check("provider radios exist", settings.provider_local.isChecked() is False)
    check("local engine combo has 3 engines", settings.local_engine.count() == 3)
    check("local tier combo has 3 profiles", settings.local_tier.count() == 3)
    check("local device combo has cpu/gpu", settings.local_device.count() == 2)
    settings.local_tier.setCurrentIndex(settings.local_tier.findData("2"))
    settings.local_device.setCurrentIndex(settings.local_device.findData("gpu"))
    settings.provider_local.setChecked(True)
    settings.save()
    check("local provider persisted", paths.provider == "local")
    check("local tier persisted", paths.local_tier == "2")
    check("local device persisted", paths.local_device == "gpu")
    check("local engine persisted", paths.local_engine == "llamacpp")

    # regressione layout: nessun controllo "foglia" deve sovrapporsi a un altro
    # (il caso QFormLayout: etichetta e campo che si sovrappongono)
    from PySide6.QtWidgets import (  # noqa: E402
        QCheckBox,
        QComboBox,
        QLabel,
        QLineEdit,
        QPushButton,
        QRadioButton,
        QSpinBox,
    )

    leaf_types = (QLabel, QLineEdit, QComboBox, QSpinBox, QPushButton,
                  QCheckBox, QRadioButton)
    overlaps = []
    for group in settings.findChildren(QGroupBox):
        leaves = [
            child for child in group.findChildren(QWidget, options=Qt.FindChildOption.FindChildrenRecursively)
            if isinstance(child, leaf_types) and child.isVisible()
            and child.geometry().width() > 1 and child.geometry().height() > 1
        ]
        for index, first in enumerate(leaves):
            for second in leaves[index + 1:]:
                if first.geometry().intersects(second.geometry()):
                    overlaps.append(
                        f"{type(first).__name__}/{type(second).__name__} in {group.title()}"
                    )
    check("settings panels have no overlapping controls", not overlaps)
    if overlaps:
        print("  overlap:", overlaps[:5], flush=True)

    data = local_models.plan("1", "cpu", "llamacpp")
    check("plan points to local endpoints",
          data["env"]["EMBEDDING_BASE_URL"] == "http://127.0.0.1:8081/v1"
          and data["env"]["DESCRIPTOR_BASE_URL"] == "http://127.0.0.1:8082/v1")
    check("plan keeps dimensions at 1024", data["env"]["DIMENSIONS"] == "1024")
    check("plan disables structured output", data["env"]["DESCRIPTOR_STRUCTURED_OUTPUT"] == "false")
    check("plan serve commands", len(local_models.serve_commands(data)) == 2)
    check("tier catalog grows", len(local_models.TIERS) == 3 and len(local_models.ENGINES) == 3)
    del settings

    # 6. dashboard: statistiche per server e operazioni ---------------------------
    i18n.translator.set_language("it")
    window = MainWindow(paths)
    dashboard = window.dashboard
    expected_rows = len(stats_module.server_rows(paths))
    check("per-server table covers every configured server",
          dashboard.servers_table.rowCount() == max(expected_rows, 1))
    check("activity table has time/action/status/duration/detail",
          dashboard.table.columnCount() == 5)
    dashboard._on_request_added(999)
    dashboard._on_runner_started("Indicizzazione", 999)
    dashboard._on_phase("Completato: 1 server, 2 tool, 0 errori")
    dashboard._on_request_updated(999, "OK", "Indicizzazione")
    check("session ops summary updated", "1" in dashboard.ops_summary.text())

    # dati di utilizzo dal log live (Qdrant-free)
    dashboard._on_line('INFO:     127.0.0.1:50899 - "POST /mcp HTTP/1.1" 200 OK')
    check("served requests counter", dashboard._requests == 1)
    dashboard._on_line("[forma] Found 21 tools")
    check("session tools per server", dashboard._server_tools.get("forma") == 21)
    dashboard._on_line(
        "Processing background tool task 7f2a for tool 'browser_navigate' on server 'playwright'"
    )
    check("tool usage counter", dashboard._tool_calls == 1)
    check("tool usage entry", dashboard._tool_usage.get("browser_navigate", {}).get("count") == 1)
    check("usage table has one row", dashboard.usage_table.rowCount() == 1)
    check("servers table has 8 rich stats columns", dashboard.servers_table.columnCount() == 8)

    # foreground tool call log parsing (new engine format)
    dashboard._on_line("Tool call [git/git_status] ok (23ms)")
    check("foreground tool call counter", dashboard._tool_calls == 2)
    check("foreground tool call entry", dashboard._tool_usage.get("git_status", {}).get("count") == 1)

    # stats snapshot integration (live /stats or persisted usage_stats.json)
    dashboard.apply_stats_snapshot({
        "status": "ok",
        "uptime_s": 120,
        "indexed_tools_count": 30,
        "totals": {"requests": 14, "searches": 5, "tool_calls": 9, "tool_errors": 1, "avg_ms": 42.5, "error_rate": 11.1},
        "session": {"requests": 4, "searches": 2, "tool_calls": 3, "tool_errors": 0},
        "servers": {
            "playwright": {"server": "playwright", "state": "running", "indexed_tools": 21, "calls": 6, "ok": 5, "errors": 1, "avg_ms": 55.0, "last_used": "2026-12-29T08:00:00+00:00", "last_tool": "browser_navigate", "last_error": "timeout"},
            "git": {"server": "git", "state": "stopped", "indexed_tools": 9, "calls": 3, "ok": 3, "errors": 0, "avg_ms": 17.5, "last_used": "2026-12-29T07:55:00+00:00", "last_tool": "git_status", "last_error": ""},
        },
        "top_tools": [
            {"server": "playwright", "tool": "browser_navigate", "calls": 6, "errors": 1, "avg_ms": 55.0, "last_used": "2026-12-29T08:00:00+00:00"},
        ],
        "hourly": [{"hour": f"2026-12-29T{h:02d}", "label": f"{h:02d}:00", "tool_calls": h % 4, "errors": 0} for h in range(24)],
        "recent_errors": [{"ts": "2026-12-29T08:00:00+00:00", "server": "playwright", "tool": "browser_navigate", "message": "timeout"}],
    }, source="live")
    check("snapshot updates indexed tools tile", dashboard.tile_indexed_tools.value_label.text() == "30")
    check("snapshot updates tool calls tile", dashboard.tile_tool_calls.value_label.text() == "9")
    check("snapshot updates latency tile", "42ms" in dashboard.tile_latency.value_label.text() or "43ms" in dashboard.tile_latency.value_label.text())

    # network helpers & close_behavior persistence
    from omnimcp_studio import monitor as monitor_module
    lan_urls = monitor_module.display_urls("0.0.0.0", 18000, "http")
    check("wildcard host resolves local probe url", lan_urls["local_url"] == "http://127.0.0.1:18000/mcp")
    check("wildcard host flagged as network exposed", lan_urls["is_network"] is True)
    snippets = monitor_module.client_config_snippets("http://192.168.1.10:18000/mcp", auth_token="abc")
    check("client snippets include auth header when token set", "Authorization" in snippets["opencode"] and "Authorization" in snippets["generic"])
    paths.close_behavior = "exit"
    paths.save_state()
    reloaded_paths = AppPaths().load_state()
    check("close_behavior=exit persisted without enabling tray", reloaded_paths.close_behavior == "exit" and reloaded_paths.close_to_tray is False)

    # updater, attribution, charts, topbar & secure defaults
    import hashlib
    from omnimcp_studio import updater as updater_module
    from omnimcp_studio.ui.widgets import make_hourly_chart, make_pie_chart
    check("default host is loopback 127.0.0.1", AppPaths().host == "127.0.0.1")
    check("updater semver compares newer version", updater_module.is_newer_version("1.3.0", "1.2.0") is True)
    check("updater semver rejects equal version", updater_module.is_newer_version("1.2.0", "1.2.0") is False)
    check("updater semver rejects prerelease against final", updater_module.is_newer_version("1.2.0-rc.1", "1.2.0") is False)
    picked = updater_module._pick_release_assets([
        {"name": "OmniMCP-Studio-v1.2.1-win64.zip", "browser_download_url": "https://github.com/marcoand75/omnimcp-studio/releases/download/v1.2.1/OmniMCP-Studio-v1.2.1-win64.zip"},
        {"name": "OmniMCP-Studio-v1.2.1-win64.zip.sha256", "browser_download_url": "https://github.com/marcoand75/omnimcp-studio/releases/download/v1.2.1/OmniMCP-Studio-v1.2.1-win64.zip.sha256"},
        {"name": "OmniMCP-Studio-v1.2.1-win64-setup.exe", "browser_download_url": "https://github.com/marcoand75/omnimcp-studio/releases/download/v1.2.1/OmniMCP-Studio-v1.2.1-win64-setup.exe"},
        {"name": "evil.zip", "browser_download_url": "https://evil.example/evil.zip"},
    ])
    check("updater picks zip and installer urls", bool(picked["zip_url"] and picked["zip_sha_url"] and picked["installer_url"]))
    sample_zip = Path(os.environ["LOCALAPPDATA"]) / "sample.zip"
    sample_zip.write_bytes(b"omnimcp-studio")
    sample_sha = hashlib.sha256(b"omnimcp-studio").hexdigest()
    check("updater sha256 verification succeeds", updater_module.verify_sha256_file(sample_zip, f"{sample_sha}  sample.zip"))
    check("updater sha256 verification rejects mismatch", not updater_module.verify_sha256_file(sample_zip, "0" * 64))
    check("topbar shows author badge and help button", window.topbar.repo_button.text() == i18n.tr("shell.repo") and window.topbar.help_button.text() == "?")
    pie_chart = make_pie_chart({"In corso": 3, "Ignorati": 1}, "dark")
    check("pie chart legend aligned bottom to avoid truncation", pie_chart.legend().alignment() == Qt.AlignmentFlag.AlignBottom)
    hourly_chart = make_hourly_chart([{"label": f"{h:02d}:00", "tool_calls": h, "errors": 0} for h in range(24)], "dark")
    check("hourly chart builds axis without truncation", len(hourly_chart.axes()) == 2)
    wiz_local = SetupWizard(paths)
    wiz_local.config_page.api_key.setText("")
    wiz_local.config_page.base_url.setText("http://127.0.0.1:8082/v1")
    check("wizard allows local OpenAI-compatible url without key", wiz_local.config_page.isComplete())
    del wiz_local
    for lang in ("it", "en"):
        i18n.translator.set_language(lang)
        about_text = i18n.tr("about.body")
        guide_text = i18n.tr("guide.body")
        check(f"about & guide credit author & upstream ({lang})", "Marco Andreacchio" in about_text and "Ibrahima BA" in about_text and "Marco Andreacchio" in guide_text)
    i18n.translator.set_language("it")

    # 7. i18n completo, editor, segmented radio e layout split ---------------
    check("i18n IT/EN key parity",
          set(i18n.STRINGS["it"].keys()) == set(i18n.STRINGS["en"].keys()))
    check("logs segmented group uses localized label",
          window.logs.level._buttons["all"].text() == i18n.tr("log.all"))
    check("logs segmented group has active default",
          window.logs.level.value() == "all")

    # config editor: valida chiavi env e non perde modifiche al cambio lingua
    check("env validator catches invalid key", bool(validate_env_text("BAD KEY=1")))
    check("servers view has 8 rich stats columns", window.servers.table.columnCount() == 8)
    check("config editor has syntax highlighters", len(window.config_editor._highlighters) == 3)
    check("operations output has copy/clear controls", window.operations.copy_output_button.isEnabled() and window.operations.clear_output_button.isEnabled())
    check("settings about & updates card exists", window.settings.about_updates_btn.isEnabled())
    window.config_editor.editors[".env"].setPlainText("CUSTOM_KEEP=1\n")
    check("config editor marks dirty tab with asterisk", "*" in window.config_editor.tabs.tabText(1))
    check("config editor reports unsaved changes", ".env" in window.config_editor.has_unsaved_changes())
    i18n.translator.set_language("en")
    app.processEvents()
    check("config editor preserves unsaved text on retranslate",
          "CUSTOM_KEEP=1" in window.config_editor.editors[".env"].toPlainText())
    check("logs category combo exists and retranslates",
          window.logs.category.count() == 6 and window.logs.category.itemText(0) == i18n.tr("log.cat.all"))
    check("dashboard group title retranslated",
          window.dashboard._group_titles[0][0].title() == i18n.tr("detail.controls"))
    check("operations group title retranslated",
          window.operations._groups[0][0].title() == i18n.tr("act.group.env"))
    check("logs segmented group retranslated",
          window.logs.level._buttons["all"].text() == i18n.tr("log.all"))
    check("menu actions retranslated",
          window._menu_actions[0][0].text() == i18n.tr(window._menu_actions[0][1]))

    # layout settings a 1280px: la colonna form non viene schiacciata
    window.resize(1280, 840)
    window.tabs.setCurrentWidget(window.settings)
    window.show()
    app.processEvents()
    sizes = window.settings._splitter.sizes()
    check("settings forms column not crushed at 1280px", sizes[0] >= 550 and sizes[1] >= 300)
    window._force_quit = True
    window.hide()
    del window

    print("---", flush=True)
    print(f"FAILURES: {FAILURES}", flush=True)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()