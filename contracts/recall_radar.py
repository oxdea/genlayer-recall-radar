# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

import json
from genlayer import *

VERDICTS = ("recalled", "not_recalled", "insufficient_evidence")


class RecallRadar(gl.Contract):
    watches: TreeMap[str, str]
    checks: TreeMap[str, str]
    watch_count: u256
    check_count: u256

    def __init__(self):
        self.watch_count = u256(0)
        self.check_count = u256(0)

    @gl.public.write
    def register_watch(self, product: str, brand_model: str, region: str, source_url: str) -> str:
        product = product.strip()
        brand_model = brand_model.strip()
        region = region.strip()
        source_url = source_url.strip()
        if not (3 <= len(product) <= 160):
            raise gl.vm.UserError("product must be 3-160 characters")
        if not (2 <= len(brand_model) <= 160):
            raise gl.vm.UserError("brand_model must be 2-160 characters")
        if not (2 <= len(region) <= 90):
            raise gl.vm.UserError("region must be 2-90 characters")
        if not source_url.startswith("https://"):
            raise gl.vm.UserError("source_url must start with https://")
        watch_id = str(int(self.watch_count))
        self.watches[watch_id] = json.dumps({
            "id": watch_id, "product": product, "brand_model": brand_model,
            "region": region, "source_url": source_url, "check_ids": [],
            "owner": str(gl.message.sender_address),
        })
        self.watch_count = u256(int(self.watch_count) + 1)
        return watch_id

    @gl.public.write
    def check_watch(self, watch_id: str) -> str:
        if watch_id not in self.watches:
            raise gl.vm.UserError("unknown watch_id")
        watch = json.loads(self.watches[watch_id])
        product = watch["product"]
        brand_model = watch["brand_model"]
        region = watch["region"]
        source_url = watch["source_url"]

        def assess() -> str:
            try:
                page = gl.nondet.web.render(source_url, mode="text")[:9000]
            except Exception:
                page = "[source page could not be fetched]"
            prompt = (
                "You are checking a product safety recall for RecallRadar. Use ONLY the fetched "
                "official source text below. Verdict 'recalled' only if the text identifies this "
                "product/brand/model (or a clearly matching product class) as recalled. "
                "'not_recalled' only if the text is a relevant recall listing and the product is "
                "clearly absent or explicitly cleared. Otherwise 'insufficient_evidence'. "
                "evidence_quote must be copied from the fetched text, max 40 words, or empty. "
                "Reply with ONLY JSON: {\"verdict\": recalled|not_recalled|insufficient_evidence, "
                "\"hazard\": string max 30 words, \"remedy\": string max 30 words, "
                "\"evidence_quote\": string, \"confidence\": high|medium|low}.\n\n"
                f"Product: {product}\nBrand/model: {brand_model}\nRegion: {region}\n"
                f"Source: {source_url}\nFetched text: {page}"
            )
            return gl.nondet.exec_prompt(prompt)

        raw = gl.eq_principle.prompt_non_comparative(
            assess,
            task="Decide from the fetched official source whether the watched product is recalled.",
            criteria=(
                "Verdict must be supported by the fetched source text alone; 'recalled' requires "
                "the text to identify the product/brand/model or matching class as recalled; "
                "evidence_quote must appear in the fetched text; hazard and remedy must not be invented."
            ),
        )
        try:
            parsed = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
        except Exception:
            raise gl.vm.UserError("assessment was not valid JSON")
        verdict = str(parsed.get("verdict", "")).strip().lower()
        if verdict not in VERDICTS:
            raise gl.vm.UserError("assessment verdict invalid")
        check_id = str(int(self.check_count))
        record = {
            "id": check_id, "watch_id": watch_id, "product": product,
            "brand_model": brand_model, "region": region, "source_url": source_url,
            "verdict": verdict,
            "hazard": str(parsed.get("hazard", ""))[:400],
            "remedy": str(parsed.get("remedy", ""))[:400],
            "evidence_quote": str(parsed.get("evidence_quote", ""))[:600],
            "confidence": str(parsed.get("confidence", "low"))[:20],
            "checker": str(gl.message.sender_address),
        }
        self.checks[check_id] = json.dumps(record)
        watch["check_ids"].append(check_id)
        self.watches[watch_id] = json.dumps(watch)
        self.check_count = u256(int(self.check_count) + 1)
        return json.dumps(record)

    @gl.public.view
    def get_watch(self, watch_id: str) -> str:
        if watch_id not in self.watches:
            raise gl.vm.UserError("unknown watch_id")
        return self.watches[watch_id]

    @gl.public.view
    def get_check(self, check_id: str) -> str:
        if check_id not in self.checks:
            raise gl.vm.UserError("unknown check_id")
        return self.checks[check_id]

    @gl.public.view
    def get_counts(self) -> str:
        return json.dumps({"watches": str(int(self.watch_count)), "checks": str(int(self.check_count))})
