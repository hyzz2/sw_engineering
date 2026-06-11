"""
KG의 모든 Song에 대해 ms:releasedDate를 ms:releaseYear/Month/Day로 분리 저장.
Fuseki SPARQL UPDATE 사용.
"""
import asyncio
import httpx

UPDATE = "http://localhost:3030/moodia/update"
QUERY  = "http://localhost:3030/moodia/sparql"

SELECT_Q = """
PREFIX ms: <http://music-search.org/ontology#>
SELECT ?s ?date WHERE { ?s a ms:Song ; ms:releasedDate ?date }
"""


def update_for(uri: str, y: int, m: int, d: int) -> str:
    return f"""
PREFIX ms:  <http://music-search.org/ontology#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

DELETE {{ <{uri}> ms:releaseYear ?y ; ms:releaseMonth ?m ; ms:releaseDay ?d }}
WHERE  {{ OPTIONAL {{ <{uri}> ms:releaseYear ?y }}
          OPTIONAL {{ <{uri}> ms:releaseMonth ?m }}
          OPTIONAL {{ <{uri}> ms:releaseDay ?d }} }};

INSERT DATA {{
  <{uri}> ms:releaseYear  "{y}"^^xsd:integer ;
          ms:releaseMonth "{m}"^^xsd:integer ;
          ms:releaseDay   "{d}"^^xsd:integer .
}}
"""


async def main():
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(QUERY, params={"query": SELECT_Q},
                             headers={"Accept": "application/sparql-results+json"})
        bindings = r.json()["results"]["bindings"]
        print(f"[load] {len(bindings)} songs with releasedDate", flush=True)

        ok = fail = 0
        for i, b in enumerate(bindings, 1):
            uri = b["s"]["value"]
            d = b["date"]["value"]  # yyyy-mm-dd
            try:
                y, m, day = d.split("-")
                up = update_for(uri, int(y), int(m), int(day))
                rr = await client.post(UPDATE, content=up.encode("utf-8"),
                                       headers={"Content-Type": "application/sparql-update"})
                if rr.status_code in (200, 204):
                    ok += 1
                else:
                    fail += 1
            except Exception as e:
                fail += 1
                if fail < 5:
                    print(f"  [fail] {uri}: {e}", flush=True)
            if i % 50 == 0 or i == len(bindings):
                print(f"  [{i}/{len(bindings)}] ok={ok} fail={fail}", flush=True)
        print(f"[done] ok={ok} fail={fail}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
