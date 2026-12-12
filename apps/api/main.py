# QG Workspace Mistral — proxy transparent vers le Worker QG.
# REGLE ABSOLUE inchangée : aucune action financière, aucun scope trading,
# aucun secret exposé au navigateur. La base canonique reste D1 (Cloudflare).
import os

import httpx
from fastapi import FastAPI, Request, Response

UPSTREAM = os.environ.get(
    "QG_UPSTREAM_URL", "https://qg-workspace-qg.titouantitouantitouan42.workers.dev"
).rstrip("/")
AGENT_TOKEN = os.environ.get("QG_AGENT_TOKEN", "").strip()

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host",
    "content-length", "content-encoding",
}

app = FastAPI(title="QG Workspace", version="1.0.0")
client = httpx.AsyncClient(base_url=UPSTREAM, timeout=60.0, follow_redirects=False)


@app.on_event("shutdown")
async def _close() -> None:
    await client.aclose()


def _upstream_headers(request: Request) -> dict:
    headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP_BY_HOP}
    # Identité agent injectée côté serveur uniquement si absente.
    if AGENT_TOKEN and "authorization" not in {k.lower() for k in headers}:
        headers["authorization"] = f"Bearer {AGENT_TOKEN}"
    return headers


async def _proxy(request: Request) -> Response:
    body = await request.body()
    try:
        upstream_resp = await client.request(
            request.method,
            request.url.path,
            params=request.query_params,
            headers=_upstream_headers(request),
            content=body if body else None,
        )
    except httpx.HTTPError:
        return Response(
            content=b'{"error":"UPSTREAM","message":"QG Workspace injoignable"}',
            status_code=502,
            media_type="application/json",
        )
    resp_headers = {
        k: v for k, v in upstream_resp.headers.items()
        if k.lower() not in HOP_BY_HOP
    }
    return Response(
        content=upstream_resp.content,
        status_code=upstream_resp.status_code,
        headers=resp_headers,
    )


# Toutes les routes du Worker, y compris / et /brain (écran QG complet).
@app.api_route("/{path:path}", methods=["GET", "POST", "PATCH", "DELETE", "PUT", "OPTIONS", "HEAD"])
async def proxy_all(path: str, request: Request):
    return await _proxy(request)
