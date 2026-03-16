import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

os.environ.setdefault("BROWSER_USE_SETUP_LOGGING", "false")

from browser_use import Agent, Browser, ChatOpenAI, Tools
from browser_use.tools.element_ui_select_tools import register_element_ui_select_tools
from browser_use.tools.element_ui_tools import register_element_ui_tools
from browser_use.tools.excel_export_tools import register_excel_export_tools


load_dotenv()

for stream_name in ("stdin", "stdout", "stderr"):
    stream = getattr(sys, stream_name, None)
    if stream and hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")


def _read_payload() -> dict[str, Any]:
    raw = sys.stdin.read()
    if not raw.strip():
        raise ValueError("Missing JSON payload on stdin")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a JSON object")
    return payload


def _normalize_headers(value: Any) -> dict[str, str] | None:
    if not isinstance(value, dict):
        return None
    result: dict[str, str] = {}
    for key, item in value.items():
        if key is None or item is None:
            continue
        result[str(key)] = str(item)
    return result or None


def _build_tools() -> Tools:
    tools = Tools()
    register_element_ui_tools(tools)
    register_excel_export_tools(tools)
    register_element_ui_select_tools(tools)
    return tools


def _build_browser(payload: dict[str, Any]) -> Browser:
    browser_kwargs: dict[str, Any] = {
        "headless": bool(payload.get("headless", False)),
    }
    # `user_data_dir` and `cdp_url` are intentionally left unused in the current
    # runner. They stay in the payload/config as reserved fields for a later
    # profile-reuse / attach-to-existing-browser mode.

    downloads_path = str(payload.get("downloads_path") or "").strip()
    if downloads_path:
        Path(downloads_path).mkdir(parents=True, exist_ok=True)
        browser_kwargs["downloads_path"] = downloads_path
    else:
        browser_kwargs["downloads_path"] = str(Path("../downloads"))

    allowed_domains = payload.get("allowed_domains")
    if isinstance(allowed_domains, list) and allowed_domains:
        browser_kwargs["allowed_domains"] = [str(domain) for domain in allowed_domains]

    return Browser(**browser_kwargs)


async def _run(payload: dict[str, Any]) -> dict[str, Any]:
    task = str(payload.get("task") or "").strip()
    model = str(payload.get("model") or "").strip()
    api_key = str(payload.get("api_key") or "").strip()
    api_base = str(payload.get("api_base") or "").strip()
    if not task:
        raise ValueError("Missing required field: task")
    if not model or not api_key or not api_base:
        raise ValueError("Missing model, api_key, or api_base")

    llm = ChatOpenAI(
        model=model,
        base_url=api_base,
        api_key=api_key,
        default_headers=_normalize_headers(payload.get("extra_headers")),
        temperature=float(payload.get("temperature", 0.3)),
        max_retries=int(payload.get("max_retries", 2)),
    )

    browser = _build_browser(payload)
    tools = _build_tools()
    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
        tools=tools,
        use_vision=bool(payload.get("use_vision", True)),
        max_history_items=int(payload.get("max_history_items", 6)),
        max_failures=int(payload.get("max_failures", 2)),
    )

    try:
        history = await agent.run(max_steps=int(payload.get("max_steps") or 30))
        errors = [str(item) for item in history.errors() if item]
        urls = [str(url) for url in history.urls() if url]
        screenshots = [str(path) for path in history.screenshot_paths() if path]
        return {
            "success": bool(history.is_successful()),
            "final_result": history.final_result(),
            "errors": errors,
            "visited_urls": urls,
            "artifacts": [{"type": "screenshot", "path": path} for path in screenshots],
            "steps": len(history.history),
        }
    finally:
        await agent.close()


def main() -> int:
    try:
        result = asyncio.run(_run(_read_payload()))
    except Exception as exc:
        result = {
            "success": False,
            "final_result": None,
            "errors": [str(exc)],
            "visited_urls": [],
            "artifacts": [],
            "steps": 0,
        }
    sys.stdout.write(json.dumps(result, ensure_ascii=False))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
