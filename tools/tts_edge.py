#!/usr/bin/env python3
"""Резервна озвучка: edge-tts, uk-UA-PolinaNeural, rate +10%.
Використання: python3 tools/tts_edge.py "текст" out.mp3
У хмарному середовищі edge-tts не бачить CA проксі — тут це виправлено."""
import asyncio, os, sys, certifi
CA = "/root/.ccr/ca-bundle.crt"
if os.path.exists(CA):
    certifi.where = lambda: CA
import edge_tts, edge_tts.communicate as _c
_c.certifi = certifi

async def main(text, out):
    await edge_tts.Communicate(text, "uk-UA-PolinaNeural", rate="+10%",
                               proxy=os.environ.get("HTTPS_PROXY")).save(out)

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
