"""Modelli locali: catalogo, installazione automatica, env e server locale.

Alternative con consumo crescente (tutte OpenAI-compatibili per OmniMCP):

=====================  ==========================  ========  ==========  ==========
Profilo                Modelli                     Download  RAM         VRAM
=====================  ==========================  ========  ==========  ==========
1 Leggero (CPU)        LFM2.5-Embedding-350M Q8    ~1,4 GB   ~2 GB       nessuna
                       LFM3-1.7B Q4_K_M
2 Medio (CPU/GPU)      LFM2.5-Embedding-350M Q8    ~1,8 GB   ~3 GB       2 GB (GPU)
                       LFM3-1.7B Q6_K
3 Pesante (GPU)        LFM2.5-Embedding-350M Q8    ~5 GB     ~6-8 GB     8 GB (GPU)
                       Qwen2.5-7B-Instruct Q4_K_M
=====================  ==========================  ========  ==========  ==========

Uso da riga di comando (usato anche dall'interfaccia tramite il Runner):

    python -m omnimcp_studio.local_models --print-plan --tier 1
    python -m omnimcp_studio.local_models --install --tier 1 --device cpu
    python -m omnimcp_studio.local_models --serve   --tier 1 --device cpu

I file scaricati vanno in ``%LOCALAPPDATA%\\OmniMCP-Studio\\local-llm``.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

EMBEDDING_FILE = {
    "1": "LFM2.5-Embedding-350M-Q8_0.gguf",
    "2": "LFM2.5-Embedding-350M-Q8_0.gguf",
    "3": "LFM2.5-Embedding-350M-Q8_0.gguf",
}
EMBEDDING_REPO = "LiquidAI/LFM2.5-Embedding-350M-GGUF"

DESCRIPTOR_FILE = {
    "1": "LFM3-1.7B-Q4_K_M.gguf",
    "2": "LFM3-1.7B-Q6_K.gguf",
    "3": "Qwen2.5-7B-Instruct-Q4_K_M.gguf",
}
DESCRIPTOR_REPO = {
    "1": "LiquidAI/LFM3-1.7B-GGUF",
    "2": "LiquidAI/LFM3-1.7B-GGUF",
    "3": "bartowski/Qwen2.5-7B-Instruct-GGUF",
}

# porte dei due server locali (embedding e chat)
EMBEDDING_PORT = 8081
CHAT_PORT = 8082

TIERS = {
    "1": {
        "name": "Leggero (CPU)",
        "name_key": "set.local.tier.1",
        "ram": "~2 GB",
        "vram": "0 GB",
        "device": "cpu",
        "note": "Embedding 350M multilingua (11 lingue, italiano incluso) + descrittore LFM3-1.7B 4-bit. Tutto in RAM, nessuna VRAM: va bene su qualsiasi PC. Qualità descrittive buone (IFStruct 93.7).",
    },
    "2": {
        "name": "Medio (CPU o GPU)",
        "name_key": "set.local.tier.2",
        "ram": "~3 GB",
        "vram": "2 GB (GPU)",
        "device": "cpu",
        "note": "Stessi modelli con quantizzazione 6-bit: descrizioni più precise, ~1,4 GB in più. Con GPU lo scarico via --n-gpu-layers libera RAM.",
    },
    "3": {
        "name": "Pesante (GPU)",
        "name_key": "set.local.tier.3",
        "ram": "~6-8 GB",
        "vram": "8 GB (GPU)",
        "device": "gpu",
        "note": "Descrittore Qwen2.5-7B-Instruct 4-bit: massima qualità, ma GPU fortemente consigliata (su CPU è molto lento).",
    },
}

ENGINES = {
    "llamacpp": {
        "name": "llama.cpp (precompilato)",
        "name_key": "set.local.engine.llamacpp",
        "note": "Scarica il binario ufficiale per Windows e i file GGUF, avvia due server OpenAI-compatibili (embedding 8081, chat 8082). Nessuna installazione di sistema, funziona anche solo CPU.",
    },
    "ollama": {
        "name": "Ollama",
        "name_key": "set.local.engine.ollama",
        "note": "Installa Ollama (winget) e scarica i modelli dal suo catalogo. Più semplice da aggiornare, ma l'installazione è di sistema e usa la GPU se disponibile.",
    },
    "vllm": {
        "name": "vLLM",
        "name_key": "set.local.engine.vllm",
        "note": "Massima velocità con GPU NVIDIA (batch). Richiede pip install vllm + CUDA: sconsigliato su CPU.",
    },
}

LLAMA_CPP_API = "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest"
HF_RESOLVE = "https://huggingface.co/{repo}/resolve/main/{file}"


# ------------------------------------------------------------ localizzazione
def tier_name(tier: str) -> str:
    """Nome localizzato del profilo di consumo."""
    from .i18n import tr

    info = TIERS.get(tier, TIERS["1"])
    key = info.get("name_key")
    return tr(key) if key else info["name"]


def engine_name(engine: str) -> str:
    """Nome localizzato del motore di inferenza."""
    from .i18n import tr

    info = ENGINES.get(engine, ENGINES["llamacpp"])
    key = info.get("name_key")
    return tr(key) if key else info["name"]


def tier_note(tier: str) -> str:
    """Nota localizzata del profilo di consumo."""
    from .i18n import tr

    key = f"local.tier.{tier}.note"
    text = tr(key)
    return TIERS.get(tier, TIERS["1"])["note"] if text == key else text


def engine_note(engine: str) -> str:
    """Nota localizzata del motore di inferenza."""
    from .i18n import tr

    key = f"local.engine.{engine}.note"
    text = tr(key)
    info = ENGINES.get(engine, ENGINES["llamacpp"])
    return info["note"] if text == key else text


# ------------------------------------------------------------------ percorsi
def local_root() -> Path:
    from .config import state_dir

    return state_dir() / "local-llm"


def _download(url: str, target: Path, on_line=print) -> bool:
    target.parent.mkdir(parents=True, exist_ok=True)
    on_line(f"[Local] download {url}")
    try:
        with urllib.request.urlopen(url, timeout=60) as response, open(target, "wb") as handle:
            shutil.copyfileobj(response, handle, length=1024 * 256)
    except (urllib.error.URLError, OSError) as exc:
        on_line(f"[Local] errore download: {exc}")
        if target.exists():
            target.unlink(missing_ok=True)
        return False
    on_line(f"[Local] salvato {target} ({target.stat().st_size // 1024 // 1024} MB)")
    return True


def _latest_llamacpp_url(device: str) -> str | None:
    """URL dello zip binario di llama.cpp (CPU o CUDA) dall'ultima release."""
    try:
        with urllib.request.urlopen(LLAMA_CPP_API, timeout=60) as response:
            release = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError):
        return None
    needle = "bin-win-cuda-" if device == "gpu" else "bin-win-cpu-"
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if name.endswith(".zip") and needle in name:
            return asset.get("browser_download_url")
    return None


# -------------------------------------------------------------------- piano
def plan(tier: str, device: str, engine: str = "llamacpp") -> dict:
    """Descrive cosa installare, cosa avviare e quali chiavi .env scrivere."""
    tier = tier if tier in TIERS else "1"
    embedding_file = EMBEDDING_FILE[tier]
    descriptor_file = DESCRIPTOR_FILE[tier]
    root = local_root()
    llama_dir = root / "llama.cpp"
    models_dir = root / "models"
    env_updates = {
        "OPENAI_API_KEY": "not-needed",
        "OPENAI_BASE_URL": f"http://127.0.0.1:{CHAT_PORT}/v1",
        "EMBEDDING_BASE_URL": f"http://127.0.0.1:{EMBEDDING_PORT}/v1",
        "EMBEDDING_MODEL_NAME": embedding_file,
        "DIMENSIONS": "1024",
        "EMBEDDING_SEND_DIMENSIONS": "false",
        "DESCRIPTOR_BASE_URL": f"http://127.0.0.1:{CHAT_PORT}/v1",
        "DESCRIPTOR_MODEL_NAME": descriptor_file,
        "DESCRIPTOR_STRUCTURED_OUTPUT": "false",
    }
    if engine == "ollama":
        env_updates["EMBEDDING_BASE_URL"] = "http://127.0.0.1:11434/v1"
        env_updates["DESCRIPTOR_BASE_URL"] = "http://127.0.0.1:11434/v1"
    return {
        "tier": tier,
        "engine": engine,
        "device": device,
        "tier_info": TIERS[tier],
        "engine_info": ENGINES.get(engine, ENGINES["llamacpp"]),
        "root": str(root),
        "llama_dir": str(llama_dir),
        "models_dir": str(models_dir),
        "embedding_model": {
            "repo": EMBEDDING_REPO,
            "file": embedding_file,
            "path": str(models_dir / embedding_file),
        },
        "descriptor_model": {
            "repo": DESCRIPTOR_REPO[tier],
            "file": descriptor_file,
            "path": str(models_dir / descriptor_file),
        },
        "env": env_updates,
    }


def apply_env(paths, plan_data: dict) -> Path:
    """Scrive/aggiorna il .env della deployment con gli endpoint locali."""
    env_file = paths.env_file
    if env_file.exists():
        env_file.with_suffix(env_file.suffix + ".bak").write_text(
            env_file.read_text(encoding="utf-8", errors="replace"), encoding="utf-8"
        )
    values = paths.read_env_file(env_file)
    values.update({key: value for key, value in plan_data["env"].items() if value})
    header = (
        "# OmniMCP configuration — local models (OmniMCP-Studio setup)\n"
        "# Configurazione OmniMCP — modelli locali (setup OmniMCP-Studio)\n"
    )
    body = "".join(f"{key}={value}\n" for key, value in values.items())
    env_file.parent.mkdir(parents=True, exist_ok=True)
    env_file.write_text(header + body, encoding="utf-8")
    return env_file


# --------------------------------------------------------------- installazione
def install(plan_data: dict, on_line=print) -> bool:
    """Scarica binario e modelli del profilo scelto (llama.cpp)."""
    root = Path(plan_data["root"])
    llama_dir = Path(plan_data["llama_dir"])
    models_dir = Path(plan_data["models_dir"])
    device = plan_data["device"]

    server_exe = llama_dir / "llama-server.exe"
    if not server_exe.exists():
        url = _latest_llamacpp_url(device)
        if url is None:
            on_line("[Local] release llama.cpp non trovata (rete?)")
            return False
        zip_path = root / "llama.cpp.zip"
        if not _download(url, zip_path, on_line):
            return False
        on_line("[Local] estraggo llama.cpp...")
        shutil.unpack_archive(str(zip_path), str(root))
        # lo zip estrae una cartella: ne cerchiamo il contenuto con llama-server
        found = next(iter(root.rglob("llama-server.exe")), None)
        if found is None:
            on_line("[Local] llama-server.exe non trovato nello zip")
            return False
        llama_dir.mkdir(parents=True, exist_ok=True)
        for item in found.parent.iterdir():
            target = llama_dir / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
            else:
                shutil.copy2(item, target)
        shutil.rmtree(found.parent, ignore_errors=True)
        zip_path.unlink(missing_ok=True)

    ok = True
    for key in ("embedding_model", "descriptor_model"):
        model = plan_data[key]
        target = Path(model["path"])
        if target.exists():
            on_line(f"[Local] gia' presente: {target.name}")
            continue
        url = HF_RESOLVE.format(repo=model["repo"], file=model["file"])
        ok = _download(url, target, on_line) and ok
    on_line("[Local] installazione completata" if ok else "[Local] installazione incompleta")
    return ok


# --------------------------------------------------------------------- serve
def serve_commands(plan_data: dict) -> list[list[str]]:
    """Comandi dei due server locali (embedding + chat)."""
    llama_dir = Path(plan_data["llama_dir"])
    server = str(llama_dir / "llama-server.exe")
    embedding = plan_data["embedding_model"]["path"]
    descriptor = plan_data["descriptor_model"]["path"]
    gpu = plan_data["device"] == "gpu"
    layers = ["--n-gpu-layers", "999"] if gpu else []
    return [
        [server, "-m", embedding, "--embedding", "--pooling", "cls",
         "--ctx-size", "512", "--port", str(EMBEDDING_PORT), *layers],
        [server, "-m", descriptor, "--ctx-size", "8192", "--port", str(CHAT_PORT), *layers],
    ]


def serve(plan_data: dict, on_line=print) -> None:
    """Avvia i due server locali e li sorveglia (bloccante: usato dal Runner)."""
    import threading
    import time as _time

    procs: list[subprocess.Popen] = []
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0

    def _pump(stream, label: str) -> None:
        if stream is None:
            return
        for raw in iter(stream.readline, ""):
            line = raw.rstrip("\r\n")
            if line:
                on_line(f"[Local:{label}] {line}")

    try:
        labels = ("embed", "chat")
        for idx, command in enumerate(serve_commands(plan_data)):
            label = labels[idx] if idx < len(labels) else str(idx)
            on_line("[Local] " + " ".join(command))
            proc = subprocess.Popen(
                command,
                cwd=plan_data["llama_dir"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=creationflags,
            )
            procs.append(proc)
            threading.Thread(target=_pump, args=(proc.stdout, label), daemon=True).start()
        on_line(f"[Local] server avviati: embedding :{EMBEDDING_PORT}, chat :{CHAT_PORT}")

        while True:
            for proc in procs:
                if proc.poll() is not None:
                    on_line(f"[Local] server terminato (exit {proc.returncode})")
                    return
            _time.sleep(2)
    finally:
        for proc in procs:
            if proc.poll() is None:
                proc.terminate()
        for proc in procs:
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()


# ---------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-plan", action="store_true")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--tier", default="1", choices=TIERS)
    parser.add_argument("--engine", default="llamacpp", choices=ENGINES)
    parser.add_argument("--device", default="cpu", choices=["cpu", "gpu"])
    parser.add_argument("--deployment", default=None, help="cartella deployment per --apply-env")
    parser.add_argument("--apply-env", action="store_true")
    args = parser.parse_args(argv)

    data = plan(args.tier, args.device, args.engine)
    if args.print_plan:
        print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
    if args.apply_env:
        from .config import AppPaths

        paths = AppPaths()
        if args.deployment:
            paths.omnimcp_dir = args.deployment
        path = apply_env(paths, data)
        print(f"[Local] .env aggiornato: {path}")
    if args.install:
        return 0 if install(data) else 1
    if args.serve:
        serve(data)
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())