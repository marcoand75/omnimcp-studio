"""Verifica che il server OmniMCP HTTP accetti connessioni multiple in ingresso.

Esegue tre prove contro un server già avviato (porta 18000 di default):
  1. due client sequenziali;
  2. due client contemporanei (asyncio.gather);
  3. due sessioni sovrapposte: la prima resta aperta e continua a rispondere
     mentre la seconda lavora (e dopo la sua chiusura).

L'operazione chiamata è `list_running_servers`: non usa l'indice vettoriale né
il provider LLM, quindi il test è sicuro su un server di produzione.

Uso (dalla venv della deployment):
    .venv\\Scripts\\python.exe scripts\\check-multi-connection.py [--url http://127.0.0.1:18000/mcp]
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

FAILURES = 0


def verify(tag: str, texts: list[str]) -> None:
    global FAILURES
    text = " ".join(texts)
    bad = text.startswith("Error") or "Router failed" in text or not text.strip()
    if bad:
        FAILURES += 1
    print(f"[{'OK ' if not bad else 'FAIL'}] {tag}: {text[:100]!r}", flush=True)


async def client_call(url: str, tag: str) -> None:
    async with streamablehttp_client(url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "semantic_router", {"operation": "list_running_servers"}
            )
            verify(tag, [c.text for c in result.content if getattr(c, "type", "") == "text"])


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:18000/mcp",
                        help="endpoint MCP del server OmniMCP")
    args = parser.parse_args()
    url = args.url

    print(f"Checking concurrent incoming connections on {url}", flush=True)
    await client_call(url, "sequential-1")
    await client_call(url, "sequential-2")
    await asyncio.gather(client_call(url, "concurrent-A"), client_call(url, "concurrent-B"))

    async with streamablehttp_client(url) as (first_read, first_write, _):
        async with ClientSession(first_read, first_write) as first:
            await first.initialize()
            result = await first.call_tool(
                "semantic_router", {"operation": "list_running_servers"}
            )
            verify("overlap-first-session",
                   [c.text for c in result.content if getattr(c, "type", "") == "text"])
            async with streamablehttp_client(url) as (second_read, second_write, _):
                async with ClientSession(second_read, second_write) as second:
                    await second.initialize()
                    result = await second.call_tool(
                        "semantic_router", {"operation": "list_running_servers"}
                    )
                    verify("overlap-second-session",
                           [c.text for c in result.content if getattr(c, "type", "") == "text"])
            result = await first.call_tool(
                "semantic_router", {"operation": "list_running_servers"}
            )
            verify("overlap-first-session-after",
                   [c.text for c in result.content if getattr(c, "type", "") == "text"])

    print("---", flush=True)
    print(f"FAILURES: {FAILURES}", flush=True)
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))