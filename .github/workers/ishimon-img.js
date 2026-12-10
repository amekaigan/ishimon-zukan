// ishimon-img — 石モンの絵を描く Cloudflare Worker
// 本番の置き場所：Cloudflare（ishimonzukan アカウント）の Worker「ishimon-img」。
// このファイルは控え。Cloudflareの「コードを編集」で全部を貼り替えて「デプロイ」する。
//
// 必要な設定（Worker の「設定」→「変数とシークレット」）
//   REPLICATE_TOKEN … Replicate のキー（シークレット）
//   DEEPINFRA_KEY   … DeepInfra のキー（シークレット・オーナーの切替用の予備）
//   POLLI_KEY       … Pollinations のキー（シークレット・空でも動く）
//   RATELIMIT       … KV（回数を数える保存場所）
// ※ キーはこのファイルに書かない（リポジトリは誰でも見られるため）
//
// 2026-12-10 1日の予算を追加：自作LoRA（Replicate）に使うお金を、全員あわせて1日30円まで。
//   超えたら 402 {error:"daily_budget"} を返す。ゲーム側はそれを受けて「あさ うまれるタマゴ」にする。
//   日付は日本時間の0時で切り替わる。オーナーは数えない。

const BUDGET_TENTHS_PER_DAY = 300; // 1日の予算（0.1円単位）＝30円
const COST_IMAGE_TENTHS = 22;      // 1枚（1024px・20手順・約15秒）≒ 2.2円
const COST_WARM_TENTHS = 5;        // ウォームアップ（512px・1手順）≒ 0.5円
const OWNER_UID = "A44cCf969SgqHopUgcXht9rBA9O2";

export default {
  async fetch(request, env) {
    const CORS = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, OPTIONS",
      "Access-Control-Allow-Headers": "*",
    };
    if (request.method === "OPTIONS") return new Response(null, { headers: CORS });

    const DEEPINFRA_KEY = env.DEEPINFRA_KEY || "";
    const POLLI_KEY = env.POLLI_KEY || "";

    try {
      const u = new URL(request.url);

      // ===== 悪用対策：自サイトからのGETのみ許可 =====
      const __src = (request.headers.get("Origin") || "") + " " + (request.headers.get("Referer") || "");
      if (request.method === "GET" && !["ishimonzukan.com", "www.ishimonzukan.com"].some(function (h) { return __src.indexOf(h) !== -1; })) {
        return new Response("Forbidden", { status: 403 });
      }

      const engine = u.searchParams.get("engine") || "turbo";
      const isWarm = u.searchParams.get("warm") === "1"; // ウォームアップは軽量1step・512px（コンテナを起こすのが目的）
      const __uid = (u.searchParams.get("uid") || "").slice(0, 64);
      const isOwner = __uid === OWNER_UID;
      const __jst = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10).replace(/-/g, "");
      const __budgetKey = "budget:" + __jst;

      // ===== 予算の残りを見るだけ（?budget=1）=====
      if (u.searchParams.get("budget") === "1") {
        const used = parseInt((await env.RATELIMIT.get(__budgetKey)) || "0", 10);
        return new Response(JSON.stringify({ day: __jst, usedYen: used / 10, limitYen: BUDGET_TENTHS_PER_DAY / 10 }),
          { headers: { ...CORS, "Content-Type": "application/json" } });
      }

      // ===== 1日の予算（全員あわせて・自作LoRAだけ）=====
      // 先に見ておき、超えていれば Replicate を呼ばずに返す（1人あたりの枠も減らさない）
      let __budgetUsed = 0;
      if (engine === "ishimon" && !isOwner) {
        __budgetUsed = parseInt((await env.RATELIMIT.get(__budgetKey)) || "0", 10);
        const cost = isWarm ? COST_WARM_TENTHS : COST_IMAGE_TENTHS;
        if (__budgetUsed + cost > BUDGET_TENTHS_PER_DAY) {
          return new Response(JSON.stringify({ error: "daily_budget" }),
            { status: 402, headers: { ...CORS, "Content-Type": "application/json" } });
        }
      }

      // ===== レート制限（KV）: 1IP あたり MAX_PER_MIN リクエスト/分 =====
      const MAX_PER_MIN = 4;
      const __ip = request.headers.get("CF-Connecting-IP") || "unknown";
      const __bucket = Math.floor(Date.now() / 60000);
      const __rlKey = "rl:" + __ip + ":" + __bucket;
      const __used = parseInt((await env.RATELIMIT.get(__rlKey)) || "0", 10);
      if (__used >= MAX_PER_MIN) {
        return new Response(JSON.stringify({ error: "rate_limited" }), { status: 429, headers: CORS });
      }
      await env.RATELIMIT.put(__rlKey, String(__used + 1), { expirationTtl: 120 });

      const prompt = u.searchParams.get("prompt");
      if (!prompt) return new Response("missing prompt", { status: 400, headers: CORS });
      const width = u.searchParams.get("width") || "1024";
      const height = u.searchParams.get("height") || "1024";

      // ===== 1日の生成上限（uid単位）=====
      // 端末のlocalStorageは消せば突破できるため、Worker側でも数える。
      // ウォームアップは対象外。リトライは gid が同じなので二重計上しない。
      const DAILY_MAX = 5;
      if (!isWarm && __uid !== OWNER_UID) {
        const __who = __uid || ("ip_" + __ip);
        const __qKey = "q:" + __who + ":" + __jst;
        const __gid = (u.searchParams.get("gid") || "").slice(0, 40);
        const __seen = __gid ? await env.RATELIMIT.get("gid:" + __gid) : null;
        const __cnt = parseInt((await env.RATELIMIT.get(__qKey)) || "0", 10);
        if (!__seen && __cnt >= DAILY_MAX) {
          return new Response(JSON.stringify({ error: "daily_quota", used: __cnt, limit: DAILY_MAX }), { status: 402, headers: CORS });
        }
        if (!__seen) {
          await env.RATELIMIT.put(__qKey, String(__cnt + 1), { expirationTtl: 90000 });
          if (__gid) await env.RATELIMIT.put("gid:" + __gid, "1", { expirationTtl: 600 });
        }
      }

      // ===== 石モン自前LoRA（Replicate / zylim）=====
      if (engine === "ishimon") {
        // 予算を使った分だけ足す（実際に Replicate を呼ぶ直前。リトライも1回ずつ費用がかかるので数える）
        if (!isOwner) {
          await env.RATELIMIT.put(__budgetKey, String(__budgetUsed + (isWarm ? COST_WARM_TENTHS : COST_IMAGE_TENTHS)), { expirationTtl: 172800 });
        }
        const LORA_URL = "https://github.com/amekaigan/ishimon-zukan/releases/download/lora-v1/trained_model.tar";
        const NEGATIVE = "realistic, 3d render, photo, blurry, multiple characters, text, watermark, human, girl";
        const modelRes = await fetch(
          "https://api.replicate.com/v1/models/zylim0702/sdxl-lora-customize-model",
          { headers: { "Authorization": "Bearer " + env.REPLICATE_TOKEN } }
        );
        const modelInfo = await modelRes.json();
        const version = modelInfo.latest_version && modelInfo.latest_version.id;
        if (!version) return new Response("ishimon no version", { status: 502, headers: CORS });

        const create = await fetch("https://api.replicate.com/v1/predictions", {
          method: "POST",
          headers: {
            "Authorization": "Bearer " + env.REPLICATE_TOKEN,
            "Content-Type": "application/json",
            "Prefer": "wait=55",
          },
          body: JSON.stringify({
            version: version,
            input: {
              Lora_url: LORA_URL,
              prompt: prompt,
              negative_prompt: NEGATIVE,
              lora_scale: 0.9,
              width: isWarm ? 512 : (Number(width) || 1024),
              height: isWarm ? 512 : (Number(height) || 1024),
              num_outputs: 1,
              num_inference_steps: isWarm ? 1 : 20,
              apply_watermark: false,
            },
          }),
        });
        const createText = await create.text();
        console.log("replicate status:", create.status, isOwner ? "(owner)" : "", "budget:", __budgetUsed / 10, "yen");
        // ウォームアップは画像不要。結果を待たず即返す（502防止）
        if (isWarm) return new Response("warmed", { headers: CORS });
        let pred;
        try { pred = JSON.parse(createText); }
        catch (e) { return new Response("ishimon non-JSON: " + createText.slice(0, 500), { status: 502, headers: CORS }); }
        let out = pred.output;
        const getUrl = pred.urls && pred.urls.get;
        let tries = 0;
        while (!out && getUrl && tries < 20 &&
               (pred.status === "starting" || pred.status === "processing")) {
          await new Promise(function (r) { setTimeout(r, 2000); });
          const poll = await fetch(getUrl, { headers: { "Authorization": "Bearer " + env.REPLICATE_TOKEN } });
          pred = await poll.json();
          if (pred.status === "succeeded") { out = pred.output; break; }
          if (pred.status === "failed" || pred.status === "canceled") break;
          tries++;
        }
        const imgUrl = Array.isArray(out) ? out[0] : out;
        if (!imgUrl) return new Response("ishimon " + (pred.error || "generation failed"), { status: 502, headers: CORS });
        const imgRes = await fetch(imgUrl);
        const buf = await imgRes.arrayBuffer();
        const ct = imgRes.headers.get("content-type") || "image/png";
        return new Response(buf, { headers: { ...CORS, "Content-Type": ct } });
      }

      // ===== Pollinations 経路（フォールバック用） =====
      if (engine === "pollinations") {
        const params = new URLSearchParams({
          width, height,
          seed: u.searchParams.get("seed") || String(Math.floor(Math.random() * 1000000)),
          nologo: "true",
          model: u.searchParams.get("model") || "flux",
        });
        const target = "https://gen.pollinations.ai/image/" + encodeURIComponent(prompt) + "?" + params.toString();
        const headers = {};
        if (POLLI_KEY) headers["Authorization"] = "Bearer " + POLLI_KEY;
        const up = await fetch(target, { headers });
        if (!up.ok) {
          const t = await up.text();
          return new Response("pollinations " + up.status + ": " + t.slice(0, 300), { status: 502, headers: CORS });
        }
        const buf = await up.arrayBuffer();
        const ct = up.headers.get("content-type") || "image/jpeg";
        return new Response(buf, { headers: { ...CORS, "Content-Type": ct } });
      }

      // ===== DeepInfra SDXL-Turbo 経路（オーナーの切替用） =====
      if (!DEEPINFRA_KEY) return new Response("deepinfra key not set", { status: 502, headers: CORS });
      const up = await fetch("https://api.deepinfra.com/v1/openai/images/generations", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Bearer " + DEEPINFRA_KEY },
        body: JSON.stringify({ prompt, size: width + "x" + height, model: "stabilityai/sdxl-turbo", n: 1 }),
      });
      if (!up.ok) {
        const t = await up.text();
        return new Response("deepinfra " + up.status + ": " + t.slice(0, 300), { status: 502, headers: CORS });
      }
      const json = await up.json();
      const b64 = json && json.data && json.data[0] && json.data[0].b64_json;
      if (!b64) return new Response("no image in response", { status: 502, headers: CORS });
      const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      return new Response(bytes, { headers: { ...CORS, "Content-Type": "image/jpeg" } });

    } catch (e) {
      return new Response("worker error: " + (e && e.message), { status: 500, headers: CORS });
    }
  },
};
