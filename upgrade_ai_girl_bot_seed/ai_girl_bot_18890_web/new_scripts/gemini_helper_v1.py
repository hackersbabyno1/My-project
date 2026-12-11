import json, os, urllib.error, urllib.request

DEFAULT_MODEL = "gemini-flash-lite-latest"
FALLBACK_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-flash-latest"]
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_OPENAI_FALLBACK_MODELS = ["gpt-4.1-mini", "gpt-4o"]


def ask_gemini(prompt, api_key=None, model=None, timeout=90, max_tokens=8192):
    key = (api_key if api_key is not None else os.environ.get("GEMINI_API_KEY") or "").strip()
    mdl = ((model if model is not None else os.environ.get("GEMINI_MODEL")) or DEFAULT_MODEL).strip()
    text = (prompt or "").strip()
    if not text:
        return {"ok": False, "provider": "gemini", "model": mdl, "error": "empty_prompt", "text": None}
    if not key:
        return {"ok": False, "provider": "gemini", "model": mdl, "error": "missing_api_key", "text": None}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key}"
    payload = {"contents": [{"parts": [{"text": text}]}], "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.7}}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore") or "{}")
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            out_txt = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
            return {"ok": bool(out_txt), "provider": "gemini", "model": mdl, "error": None if out_txt else "empty_response", "text": out_txt or None}
    except urllib.error.HTTPError as e:
        eb = e.read().decode("utf-8", errors="ignore") if e.fp else ""
        return {"ok": False, "provider": "gemini", "model": mdl, "error": f"http_{e.code}:{eb[:160]}", "text": None}
    except Exception as e:
        return {"ok": False, "provider": "gemini", "model": mdl, "error": str(e)[:160], "text": None}


def ask_openai(prompt, api_key=None, model=None, timeout=90, max_tokens=8192):
    key = (api_key if api_key is not None else os.environ.get("OPENAI_API_KEY") or "").strip()
    mdl = ((model if model is not None else os.environ.get("OPENAI_MODEL")) or DEFAULT_OPENAI_MODEL).strip()
    text = (prompt or "").strip()
    if not text:
        return {"ok": False, "provider": "openai", "model": mdl, "error": "empty_prompt", "text": None}
    if not key:
        return {"ok": False, "provider": "openai", "model": mdl, "error": "missing_openai_api_key", "text": None}
    base = (os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").strip().rstrip("/")
    url = base + "/chat/completions"
    payload = {"model": mdl, "messages": [{"role": "user", "content": text}], "max_tokens": max_tokens, "temperature": 0.7}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}", "User-Agent": "ai-girl-bot/1.0"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore") or "{}")
            choices = data.get("choices") or []
            msg = (choices[0].get("message") or {}) if choices else {}
            content = msg.get("content")
            out_txt = "".join(p.get("text", "") for p in content if isinstance(p, dict)).strip() if isinstance(content, list) else (content or "").strip()
            return {"ok": bool(out_txt), "provider": "openai", "model": mdl, "error": None if out_txt else "empty_response", "text": out_txt or None}
    except urllib.error.HTTPError as e:
        eb = e.read().decode("utf-8", errors="ignore") if e.fp else ""
        return {"ok": False, "provider": "openai", "model": mdl, "error": f"http_{e.code}:{eb[:160]}", "text": None}
    except Exception as e:
        return {"ok": False, "provider": "openai", "model": mdl, "error": str(e)[:160], "text": None}


def ask_openai_smart(prompt, api_key=None, model=None, timeout=90, max_tokens=8192):
    primary = ((model if model is not None else os.environ.get("OPENAI_MODEL")) or DEFAULT_OPENAI_MODEL).strip()
    raw_fb = (os.environ.get("OPENAI_FALLBACK_MODELS") or "").strip()
    fb_list = [x.strip() for x in raw_fb.split(",") if x.strip()] if raw_fb else list(DEFAULT_OPENAI_FALLBACK_MODELS)
    models = []
    for m in [primary] + fb_list:
        if m and m not in models:
            models.append(m)
    last_res = None
    for m in models:
        res = ask_openai(prompt, api_key=api_key, model=m, timeout=timeout, max_tokens=max_tokens)
        last_res = res
        if isinstance(res, dict) and res.get("ok") and (res.get("text") or "").strip():
            return res
    return last_res or {"ok": False, "provider": "openai", "model": primary, "error": "no_response", "text": None}


def generate_with_fallback(prompt, fallback_reply, api_key=None, model=None, max_tokens=8192):
    res = ask_gemini(prompt, api_key=api_key, model=model, max_tokens=max_tokens)
    if res.get("ok") and res.get("text"):
        return res["text"], True, res.get("model")
    return fallback_reply, False, res.get("model")


def ask_gemini_smart(prompt, api_key=None, model=None, timeout=90, max_tokens=8192, openai_api_key=None, openai_model=None, provider_order=None):
    primary = ((model if model is not None else os.environ.get("GEMINI_MODEL")) or DEFAULT_MODEL).strip()
    models = []
    for m in [primary] + list(FALLBACK_MODELS):
        if m and m not in models:
            models.append(m)
    raw_order = (provider_order or os.environ.get("AI_PROVIDER_ORDER") or "gemini,openai").strip().lower()
    order = [p.strip() for p in raw_order.split(",") if p.strip() in ("gemini", "openai")] or ["gemini", "openai"]
    errors, last_res = [], None
    for prov in order:
        if prov == "gemini":
            for m in models:
                res = ask_gemini(prompt, api_key=api_key, model=m, timeout=timeout, max_tokens=max_tokens)
                last_res = res
                if isinstance(res, dict) and res.get("ok") and (res.get("text") or "").strip():
                    return res
                if isinstance(res, dict) and res.get("error"):
                    errors.append(f"gemini:{m}:{res['error']}")
        elif prov == "openai":
            o_key = (openai_api_key if openai_api_key is not None else os.environ.get("OPENAI_API_KEY") or "").strip()
            if o_key:
                o_res = ask_openai_smart(prompt, api_key=o_key, model=openai_model, timeout=timeout, max_tokens=max_tokens)
                last_res = o_res
                if isinstance(o_res, dict) and o_res.get("ok") and (o_res.get("text") or "").strip():
                    return o_res
                if isinstance(o_res, dict) and o_res.get("error"):
                    errors.append(f"openai:{o_res.get('model')}:{o_res['error']}")
    return {"ok": False, "provider": order[-1], "model": primary, "error": (" | ".join(errors[-4:]) or (last_res or {}).get("error") or "no_response")[:320], "text": None}


def _split_models(primary, raw_fb, defaults):
    fb = [x.strip() for x in (raw_fb or "").split(",") if x.strip()] if raw_fb else list(defaults)
    out = []
    for m in [primary] + fb:
        if m and m not in out:
            out.append(m)
    return out


def ask_compatible(prompt, api_key=None, base_url=None, model=None, fallback_models=None, provider="openai", timeout=90, max_tokens=8192):
    key = (api_key or "").strip()
    base = (base_url or "https://api.openai.com/v1").strip().rstrip("/")
    primary = (model or "gpt-4o-mini").strip()
    text = (prompt or "").strip()
    if not text:
        return {"ok": False, "provider": provider, "model": primary, "error": "empty_prompt", "text": None}
    if not key:
        return {"ok": False, "provider": provider, "model": primary, "error": f"missing_{provider}_api_key", "text": None}

    models = _split_models(primary, fallback_models, [])
    url = base + "/chat/completions"
    last_res = None

    for m in models:
        payload = {
            "model": m,
            "messages": [{"role": "user", "content": text}],
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
                "User-Agent": "ai-girl-bot/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore") or "{}")
                choices = data.get("choices") or []
                msg = (choices[0].get("message") or {}) if choices else {}
                content = msg.get("content")
                if isinstance(content, list):
                    out_txt = "".join(p.get("text", "") for p in content if isinstance(p, dict)).strip()
                else:
                    out_txt = (content or "").strip()
                if out_txt:
                    return {"ok": True, "provider": provider, "model": m, "error": None, "text": out_txt}
                last_res = {"ok": False, "provider": provider, "model": m, "error": "empty_response", "text": None}
        except urllib.error.HTTPError as e:
            eb = e.read().decode("utf-8", errors="ignore") if e.fp else ""
            last_res = {"ok": False, "provider": provider, "model": m, "error": f"http_{e.code}:{eb[:160]}", "text": None}
        except Exception as e:
            last_res = {"ok": False, "provider": provider, "model": m, "error": str(e)[:160], "text": None}

    return last_res or {"ok": False, "provider": provider, "model": primary, "error": "no_response", "text": None}


def ask_extra_providers(prompt, timeout=90, max_tokens=8192):
    specs = [
        ("openrouter", "OPENROUTER_API_KEY", "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1", "OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct:free", "OPENROUTER_FALLBACK_MODELS"),
        ("github", "GITHUB_MODELS_API_KEY", "GITHUB_MODELS_BASE_URL", "https://models.inference.ai.azure.com", "GITHUB_MODELS_MODEL", "gpt-4o-mini", "GITHUB_MODELS_FALLBACK_MODELS"),
        ("cerebras", "CEREBRAS_API_KEY", "CEREBRAS_BASE_URL", "https://api.cerebras.ai/v1", "CEREBRAS_MODEL", "llama-3.3-70b", "CEREBRAS_FALLBACK_MODELS"),
        ("mistral", "MISTRAL_API_KEY", "MISTRAL_BASE_URL", "https://api.mistral.ai/v1", "MISTRAL_MODEL", "mistral-small-latest", "MISTRAL_FALLBACK_MODELS"),
        ("huggingface", "HF_API_KEY", "HF_BASE_URL", "https://router.huggingface.co/v1", "HF_MODEL", "Qwen/Qwen2.5-72B-Instruct", "HF_FALLBACK_MODELS"),
    ]
    errors = []
    for prov, k_env, u_env, u_def, m_env, m_def, fb_env in specs:
        k_val = (os.environ.get(k_env) or "").strip()
        if not k_val:
            continue
        res = ask_compatible(
            prompt,
            api_key="<REDACTED_KEY>"
            base_url=os.environ.get(u_env) or u_def,
            model=os.environ.get(m_env) or m_def,
            fallback_models=os.environ.get(fb_env) or "",
            provider=prov,
            timeout=timeout,
            max_tokens=max_tokens,
        )
        if res.get("ok") and (res.get("text") or "").strip():
            return res
        if res.get("error"):
            errors.append(f"{prov}:{res.get('model')}:{res['error']}")
    loc_res = ask_ollama_local(prompt, timeout=60, max_tokens=max_tokens)
    if loc_res.get("ok") and (loc_res.get("text") or "").strip():
        return loc_res
    if loc_res.get("error"):
        errors.append(f"local:{loc_res['error']}")
    return {"ok": False, "provider": "extra", "model": None, "error": (" | ".join(errors[-4:]) or "no_extra_key"), "text": None}


def ask_ollama_local(prompt, timeout=60, max_tokens=2048):
    base = (os.environ.get("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip("/")
    model = (os.environ.get("OLLAMA_MODEL") or "qwen2.5:0.5b").strip()
    short_prompt = (prompt or "").strip()
    if len(short_prompt) > 3500:
        short_prompt = short_prompt[-3500:]
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "คุณคือ AI Girl Bot ตอบภาษาไทยสั้น กระชับ ชัดเจน เป็นกันเอง"},
            {"role": "user", "content": short_prompt},
        ],
        "stream": False,
        "options": {"num_predict": min(int(max_tokens or 2048), 2048)},
    }
    req = urllib.request.Request(
        base + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore") or "{}")
            msg = (data.get("message") or {}).get("content") or data.get("response") or ""
            out_txt = msg.strip()
            if out_txt:
                return {"ok": True, "provider": "local", "model": model, "error": None, "text": out_txt}
            return {"ok": False, "provider": "local", "model": model, "error": "empty_response", "text": None}
    except Exception as e:
        return {"ok": False, "provider": "local", "model": model, "error": str(e)[:160], "text": None}
