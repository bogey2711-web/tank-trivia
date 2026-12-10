/* Tank Trivia - static quiz app (GitHub Pages). No build step, no dependencies. */
(function () {
  "use strict";
  const $ = s => document.querySelector(s);
  const el = (tag, attrs, ...kids) => {
    const e = document.createElement(tag);
    for (const k in (attrs || {})) {
      if (k === "class") e.className = attrs[k];
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    }
    for (const kid of kids.flat()) if (kid != null) e.append(kid.nodeType ? kid : document.createTextNode(kid));
    return e;
  };

  /* ------------------------------------------------------------------ constants */
  const CLASSES = [
    ["light", "Light tanks"], ["medium", "Medium tanks"], ["heavy", "Heavy tanks"], ["mbt", "Main battle tanks"],
    ["td", "Tank destroyers / assault guns"], ["spg", "Self-propelled artillery"], ["spaa", "SPAA"],
    ["ifv", "IFVs"], ["apc", "APCs"],
  ];
  const PRESETS = [
    ["Tanks", ["light", "medium", "heavy", "mbt"]], ["IFVs", ["ifv"]], ["APCs", ["apc"]],
    ["Tank destroyers", ["td"]], ["Artillery", ["spg"]], ["SPAA", ["spaa"]], ["All vehicles", CLASSES.map(c => c[0])],
  ];
  const ERAS = [["W", "WWII"], ["C", "Cold War"], ["M", "Modern"]];
  const GROUPS = [["west", "NATO / West (incl. WWII Western Allies)"], ["east", "East (USSR / Russia / China, Warsaw Pact)"],
    ["axis", "Axis (WWII)"], ["asia", "Asia-Pacific"], ["other", "Other / non-aligned"]];
  const PARTS = [["any", "Random part"], ["front", "Front"], ["hull", "Hull"], ["turret", "Turret"], ["side", "Side"], ["rear", "Rear"], ["gun", "Gun"]];
  const MIN_IMAGES = 3; // a vehicle needs at least this many usable photos to appear

  /* ------------------------------------------------------------------ state */
  let DATA = null, IMAGES = null, INDEX = null, BYID = {};
  const cfg = {
    classes: new Set(["light", "medium", "heavy", "mbt"]),
    filter: "all", eras: new Set(), groups: new Set(), lookalike: "any", country: "",
    view: "full", part: "any", len: 0, hints: true, level: "variant",
  };
  const store = {
    get(k, d) { try { return JSON.parse(localStorage.getItem("tt." + k)) ?? d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem("tt." + k, JSON.stringify(v)); } catch (e) {} },
  };
  let stats = store.get("stats", {}), imgSeen = store.get("imgseen", {}), flags = store.get("flags", {});
  let game = null;

  /* ------------------------------------------------------------------ boot */
  const optional = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null);
  Promise.all([fetch("data/tanks.json?v=6").then(r => r.json()), optional("data/images.json?v=6")])
    .then(([roster, im]) => {
      DATA = { vehicles: roster.tanks, lookalikes: roster.lookalikes };
      IMAGES = im || {};
      DATA.vehicles.forEach(t => BYID[t.id] = t);
      INDEX = Matcher.buildIndex(DATA.vehicles);
      DATA.lookalikes = DATA.lookalikes.map(l => ({ ...l, members: l.members.filter(m => BYID[m]) })).filter(l => l.members.length >= 2);
      buildMenu();
    })
    .catch(err => { $("#screen-menu").prepend(el("p", { class: "muted" }, "Could not load data: " + err)); });
  const isStatic = v => (IMAGES[v.id] || []).length >= MIN_IMAGES;

  /* ------------------------------------------------------------------ screens */
  function show(name) {
    document.querySelectorAll(".screen").forEach(s => s.classList.add("hidden"));
    $("#screen-" + name).classList.remove("hidden");
    window.scrollTo(0, 0);
  }
  ["#brand", "#btn-menu2", "#btn-menu3", "#btn-menu4"].forEach(s => $(s).addEventListener("click", e => { e.preventDefault(); game = null; show("menu"); updatePool(); }));
  $("#nav-stats").onclick = () => { renderStats(); show("stats"); };
  $("#nav-credits").onclick = () => { renderCredits(); show("credits"); };

  /* ------------------------------------------------------------------ menu */
  function chip(label, active, on, disabled) {
    const b = el("button", { class: "chip" + (active ? " active" : ""), type: "button", onclick: on }, label);
    if (disabled) b.disabled = true;
    return b;
  }
  function availableClasses() {
    const s = new Set(); DATA.vehicles.forEach(v => s.add(v.cls)); return s;
  }
  function buildMenu() {
    const avail = availableClasses();
    const pr = $("#preset-row"); pr.textContent = "";
    PRESETS.forEach(([name, cls]) => {
      if (!cls.some(c => avail.has(c))) return;
      pr.append(el("button", { type: "button", onclick: () => { cfg.classes = new Set(cls.filter(c => avail.has(c))); buildMenu(); } }, name));
    });
    const cc = $("#class-chips"); cc.textContent = "";
    CLASSES.forEach(([id, label]) => cc.append(chip(label + (avail.has(id) ? "" : " (coming soon)"), cfg.classes.has(id), () => {
      cfg.classes.has(id) ? cfg.classes.delete(id) : cfg.classes.add(id); buildMenu();
    }, !avail.has(id))));

    // filter tabs
    const ft = $("#filter-tabs"); ft.textContent = "";
    [["all", "Everything"], ["era", "Era"], ["look", "Look-alikes"], ["group", "Region / bloc"], ["country", "Country"]].forEach(([id, label]) =>
      ft.append(el("button", { type: "button", class: cfg.filter === id ? "active" : "", onclick: () => { cfg.filter = id; buildMenu(); } }, label)));
    const fb = $("#filter-body"); fb.textContent = ""; let help = "";
    if (cfg.filter === "all") help = "Every vehicle in the chosen classes.";
    if (cfg.filter === "era") {
      help = "WWII, Cold War and Modern overlap: a vehicle that served in several eras appears in each.";
      ERAS.forEach(([id, label]) => fb.append(chip(label, cfg.eras.has(id), () => { cfg.eras.has(id) ? cfg.eras.delete(id) : cfg.eras.add(id); buildMenu(); })));
    }
    if (cfg.filter === "group") {
      help = "Some vehicles belong to more than one bloc (e.g. a Chinese tank is both East and Asia-Pacific).";
      GROUPS.forEach(([id, label]) => fb.append(chip(label, cfg.groups.has(id), () => { cfg.groups.has(id) ? cfg.groups.delete(id) : cfg.groups.add(id); buildMenu(); })));
    }
    if (cfg.filter === "look") {
      help = "Sets of intentionally similar vehicles. You will only get members of the chosen set - the point is to learn to tell them apart.";
      fb.append(chip("Any look-alike set", cfg.lookalike === "any", () => { cfg.lookalike = "any"; buildMenu(); }));
      lookalikeSets().forEach(l => fb.append(chip(l.name, cfg.lookalike === l.id, () => { cfg.lookalike = l.id; buildMenu(); })));
    }
    if (cfg.filter === "country") {
      help = "";
      const countries = [...new Set(classFiltered().map(v => v.country))].sort();
      const sel = el("select", { onchange: e => { cfg.country = e.target.value; updatePool(); } },
        el("option", { value: "" }, "Pick a country..."),
        countries.map(c => el("option", { value: c, ...(cfg.country === c ? { selected: "" } : {}) }, c)));
      fb.append(sel);
    }
    $("#filter-help").textContent = help;

    // part chips
    const pb = $("#part-body"); pb.textContent = "";
    PARTS.forEach(([id, label]) => pb.append(chip(label, cfg.part === id, () => { cfg.part = id; buildMenu(); })));
    $("#part-body").classList.toggle("hidden", cfg.view !== "part");
    $("#part-help").classList.toggle("hidden", cfg.view !== "part");
    document.querySelectorAll("#view-tabs button").forEach(b => b.classList.toggle("active", b.dataset.view === cfg.view));
    document.querySelectorAll("#len-tabs button").forEach(b => b.classList.toggle("active", +b.dataset.len === cfg.len));
    document.querySelectorAll("#level-tabs button").forEach(b => b.classList.toggle("active", b.dataset.level === cfg.level));
    $("#level-help").textContent = cfg.level === "variant"
      ? "You must name the exact variant, e.g. T-72B3 or M1A2 SEPv3. Naming only the family (\"T-72\") tells you you're close but doesn't score. Vehicles without variants just need their name."
      : "Any variant of the right family counts, e.g. \"T-72\" or \"T-72B3\" for any T-72.";
    updatePool();
  }
  document.querySelectorAll("#view-tabs button").forEach(b => b.onclick = () => { cfg.view = b.dataset.view; buildMenu(); });
  document.querySelectorAll("#len-tabs button").forEach(b => b.onclick = () => { cfg.len = +b.dataset.len; buildMenu(); });
  document.querySelectorAll("#level-tabs button").forEach(b => b.onclick = () => { cfg.level = b.dataset.level; buildMenu(); });
  $("#opt-hints").onchange = e => { cfg.hints = e.target.checked; };

  function classFiltered() { return DATA.vehicles.filter(v => cfg.classes.has(v.cls) && (cfg.level === "family" ? v.isFamily : v.isVariant)); }
  function lookalikeSets() {
    return DATA.lookalikes.filter(l => l.members.filter(m => cfg.classes.has(BYID[m].cls)).length >= 2);
  }
  function filteredVehicles() {
    let vs = classFiltered();
    if (cfg.filter === "era" && cfg.eras.size) vs = vs.filter(v => v.eras.some(e => cfg.eras.has(e)));
    if (cfg.filter === "group" && cfg.groups.size) vs = vs.filter(v => v.groups.some(g => cfg.groups.has(g)));
    if (cfg.filter === "country" && cfg.country) vs = vs.filter(v => v.country === cfg.country);
    if (cfg.filter === "look") {
      const sets = cfg.lookalike === "any" ? lookalikeSets() : lookalikeSets().filter(l => l.id === cfg.lookalike);
      const ids = new Set(sets.flatMap(l => l.members));
      vs = vs.filter(v => ids.has(v.family));
    }
    return vs;
  }
  const LIVE_PARTS = ["turret", "hull"]; // parts we can crop on untagged (live) photos
  function poolFor() {
    const parts = cfg.view === "part" ? (cfg.part === "any" ? PARTS.slice(1).map(p => p[0]) : [cfg.part]) : [null];
    const pool = [];
    for (const v of filteredVehicles()) {
      if (isStatic(v)) {
        const imgs = usableImages(v, parts);
        if (imgs.length >= 1) pool.push({ v, imgs, parts });
      } else if (parts[0] === null || parts.some(p => LIVE_PARTS.includes(p))) {
        pool.push({ v, imgs: null, parts }); // photos fetched live when first needed
      }
    }
    return pool;
  }
  function usableImages(v, parts, list) {
    const out = [];
    (list || IMAGES[v.id] || []).forEach(im => {
      if (flags[im.k]) return;
      for (const p of parts) {
        if (p === null) { out.push({ im, part: null }); break; }
        if (flags[im.k + "|" + p]) continue;
        const c = Crops.crop(im, p, v);
        if (c) out.push({ im, part: p, crop: c });
      }
    });
    return out;
  }
  function updatePool() {
    if (!DATA) return;
    const pool = poolFor();
    const n = pool.length, live = pool.filter(p => !p.imgs).length;
    $("#pool-info").textContent = n ? `${n} vehicle${n === 1 ? "" : "s"} in play` + (live ? " - photos load live from Wikimedia as you play" : "") : "Nothing matches these settings - widen a filter.";
    $("#btn-start").disabled = n < 2;
    if (n === 1) $("#pool-info").textContent += " (need at least 2 vehicles)";
  }

  /* ------------------------------------------------------------------ part crops (computed from per-photo tags) */
  const Crops = (function () {
    const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
    const box = (x0, y0, x1, y1) => {
      x0 = clamp(x0, 0, 1); x1 = clamp(x1, 0, 1); y0 = clamp(y0, 0, 1); y1 = clamp(y1, 0, 1);
      return x1 - x0 > 0.08 && y1 - y0 > 0.08 ? [x0, y0, x1, y1] : null;
    };
    const pad = (b, f) => { const w = b[2] - b[0], h = b[3] - b[1]; return box(b[0] - w * f, b[1] - h * f, b[2] + w * f, b[3] + h * f); };
    /* im: {v: view s|f|r|fq|rq, d: L|R (the way the front points), b:[x0,y0,x1,y1] body without barrel, tb: turret box|null, m: muzzle tip x|null} */
    function crop(im, part, veh) {
      const v = im.v, b = im.b, tb = im.tb, d = im.d;
      if (!b || !v) { // untagged (live) photo: rough presets assuming the vehicle fills the frame
        if (part === "turret") return veh.turret === false ? null : [0.22, 0.08, 0.78, 0.58];
        if (part === "hull") return [0.02, 0.42, 0.98, 0.98];
        return null;
      }
      const bw = b[2] - b[0], bh = b[3] - b[1];
      const hasT = !!tb && veh.turret !== false;
      switch (part) {
        case "turret":
          return hasT ? pad(tb, 0.18) : null;
        case "hull": {
          const y0 = hasT ? tb[1] + (tb[3] - tb[1]) * 0.62 : b[1];
          return pad(box(b[0], y0, b[2], b[3]), 0.06);
        }
        case "side":
          if (v === "s") return pad(box(b[0], b[1], b[2], b[3]), 0.05);
          if (v === "fq" || v === "rq") return pad(box(b[0], b[1], b[2], b[3]), 0.04);
          return null;
        case "front":
          if (v === "f") return pad(box(b[0], b[1], b[2], b[3]), 0.05);
          if (v === "fq") return pad(d === "R" ? box(b[0] + bw * 0.4, b[1], b[2], b[3]) : box(b[0], b[1], b[2] - bw * 0.4, b[3]), 0.05);
          return null;
        case "rear":
          if (v === "r") return pad(box(b[0], b[1], b[2], b[3]), 0.05);
          if (v === "rq") return pad(d === "R" ? box(b[0], b[1], b[0] + bw * 0.6, b[3]) : box(b[2] - bw * 0.6, b[1], b[2], b[3]), 0.05);
          return null;
        case "gun": {
          if (!hasT && veh.turret !== false) return null;
          const t = tb || [b[0] + bw * 0.3, b[1], b[0] + bw * 0.7, b[1] + bh * 0.5];
          const th = t[3] - t[1], cx = (t[0] + t[2]) / 2;
          const y0 = t[1] - th * 0.15, y1 = t[1] + th * 0.9;
          if (v === "s") {
            if (!d) return null;
            const m = im.m != null ? im.m : (d === "R" ? b[2] : b[0]);
            return d === "R" ? pad(box(cx, y0, Math.max(m, b[2]), y1), 0.08) : pad(box(Math.min(m, b[0]), y0, cx, y1), 0.08);
          }
          if (v === "f" || v === "fq") {
            const half = Math.max(bw * 0.2, (t[2] - t[0]) * 0.5);
            let x0 = cx - half, x1 = cx + half;
            if (im.m != null) { x0 = Math.min(x0, im.m); x1 = Math.max(x1, im.m); }
            return pad(box(x0, y0, x1, y1), 0.05);
          }
          return null;
        }
      }
      return null;
    }
    return { crop };
  })();

  /* ------------------------------------------------------------------ images */
  function imgUrl(im, part) {
    const want = part ? (im.w >= 1920 ? 1920 : im.w >= 1280 ? 1280 : 960) : (im.w >= 1280 ? 1280 : 960);
    return im.u.replace(/\/\d+px-/, "/" + want + "px-");
  }
  function loadImage(url) {
    return new Promise((res, rej) => {
      const i = new Image();
      i.onload = () => res(i); i.onerror = () => rej(new Error("image failed"));
      i.referrerPolicy = "no-referrer";
      i.src = url;
    });
  }

  /* ------------------------------------------------------------------ question selection */
  function weight(v) {
    const s = stats[v.id];
    if (!s || !s.n) return 2.5;
    const r = s.r || [];
    const acc = r.length ? r.reduce((a, b) => a + b, 0) / r.length : 0.5;
    return 0.6 + 3 * (1 - acc);
  }
  async function pickQuestion() {
    for (;;) {
      const pool = game.pool;
      if (pool.length < 1) throw new Error("no vehicles left");
      const recent = game.recent;
      let cands = pool.filter(p => !recent.includes(p.v.id));
      if (cands.length < 1) cands = pool;
      let tot = cands.reduce((a, p) => a + weight(p.v), 0), r = Math.random() * tot, chosen = cands[0];
      for (const p of cands) { r -= weight(p.v); if (r <= 0) { chosen = p; break; } }
      if (!chosen.imgs) { // fetch this vehicle's photos from Wikimedia now
        const list = await Live.photos(chosen.v);
        chosen.imgs = usableImages(chosen.v, chosen.parts, list);
        if (chosen.imgs.length < MIN_IMAGES && chosen.parts[0] === null || chosen.imgs.length < 1) {
          game.pool = game.pool.filter(p => p !== chosen); // not enough photos: drop it from this game
          continue;
        }
      }
      const seenKey = c => c.im.k + (c.part ? "|" + c.part : "");
      const live = chosen.imgs.filter(c => !flags[c.im.k] && !(c.part && flags[c.im.k + "|" + c.part]));
      const list = live.length ? live : chosen.imgs;
      const min = Math.min(...list.map(c => imgSeen[seenKey(c)] || 0));
      const low = list.filter(c => (imgSeen[seenKey(c)] || 0) === min);
      const c = low[Math.floor(Math.random() * low.length)];
      recent.push(chosen.v.id);
      while (recent.length > Math.min(3, pool.length - 1)) recent.shift();
      return { v: chosen.v, im: c.im, part: c.part, crop: c.crop, key: seenKey(c) };
    }
  }
  async function prepare() {
    const q = await pickQuestion();
    q.img = await loadImage(imgUrl(q.im, q.part)).catch(() => loadImage(q.im.u));
    return q;
  }

  /* ------------------------------------------------------------------ game flow */
  $("#btn-start").onclick = startGame;
  $("#btn-again").onclick = startGame;
  function startGame() {
    const pool = poolFor();
    if (pool.length < 2) return;
    game = { pool, recent: [], round: 0, score: 0, streak: 0, best: 0, answered: 0, misses: [], q: null, next: null, state: "idle", hinted: 0 };
    show("game");
    buildFinishButton();
    nextQuestion();
  }
  function buildFinishButton() {
    let b = $("#btn-finish");
    if (!b) { b = el("button", { id: "btn-finish", class: "link", type: "button" }, "Finish"); $(".hudstats").append(b); b.onclick = () => endGame(); }
    b.classList.toggle("hidden", cfg.len !== 0);
  }
  $("#btn-quit").onclick = () => { game = null; show("menu"); updatePool(); };

  async function nextQuestion() {
    if (cfg.len && game.round >= cfg.len) return endGame();
    game.round++; game.state = "loading"; game.hinted = 0;
    $("#feedback").classList.add("hidden"); $("#hint").textContent = "";
    const inp = $("#answer"); inp.value = ""; inp.readOnly = false;
    $("#btn-submit").textContent = "Guess"; $("#btn-submit").classList.remove("hidden");
    $("#btn-hint").classList.toggle("hidden", !cfg.hints);
    $("#btn-skip").classList.remove("hidden");
    updateHud();
    const token = game; const pq = game.next || prepare(); game.next = null; game.q = null;
    $("#spinner").classList.remove("hidden"); $("#stage-badge").textContent = "";
    let q;
    try { q = await pq; } catch (e) {
      if (game !== token) return;
      if (e && e.message === "no vehicles left") { game.round--; alert("Not enough photos could be loaded for these settings. Try widening the filters."); return endGame(); }
      $("#spinner").textContent = "Couldn't load a photo (check your connection) - retrying";
      game.round--; setTimeout(() => { $("#spinner").textContent = "loading photo..."; if (game === token) nextQuestion(); }, 1500); return;
    }
    if (game !== token) return;
    game.q = q; $("#spinner").classList.add("hidden");
    drawQuestion(q, false);
    $("#stage-badge").textContent = q.part ? "Focus: " + PARTS.find(p => p[0] === q.part)[1] : "";
    game.state = "asking"; inp.focus();
    imgSeen[q.key] = (imgSeen[q.key] || 0) + 1; store.set("imgseen", imgSeen);
    // preload the next one while the player thinks
    if (!cfg.len || game.round < cfg.len) { game.next = prepare(); game.next.catch(() => { game && (game.next = null); }); }
  }

  function drawQuestion(q, reveal) {
    const cv = $("#canvas"), st = $("#stage");
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const W = st.clientWidth, H = st.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    const ctx = cv.getContext("2d"); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
    const img = q.img, iw = img.naturalWidth, ih = img.naturalHeight;
    let c = (q.part && !reveal && q.crop) ? q.crop : [0, 0, 1, 1];
    const sx = c[0] * iw, sy = c[1] * ih, sw = (c[2] - c[0]) * iw, sh = (c[3] - c[1]) * ih;
    const s = Math.min(W / sw, H / sh), dw = sw * s, dh = sh * s, dx = (W - dw) / 2, dy = (H - dh) / 2;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh);
    if (reveal && q.part && q.crop) { // outline the cropped region on the full photo
      const [a, b, c2, d] = q.crop;
      ctx.strokeStyle = "#c9a227"; ctx.lineWidth = 3; ctx.setLineDash([8, 5]);
      ctx.strokeRect(dx + a * dw, dy + b * dh, (c2 - a) * dw, (d - b) * dh);
    }
  }
  window.addEventListener("resize", () => { if (game && game.q && game.q.img) drawQuestion(game.q, game.state === "answered"); });

  function updateHud() {
    $("#hud-round").textContent = cfg.len ? `Round ${Math.min(game.round, cfg.len)}/${cfg.len}` : `Round ${game.round}`;
    $("#hud-score").textContent = `Score ${fmt(game.score)}/${game.answered}`;
    $("#hud-streak").textContent = game.streak > 1 ? `Streak ${game.streak}` : "";
  }
  const fmt = n => (Math.round(n * 2) / 2).toString();

  $("#answer-form").addEventListener("submit", e => {
    e.preventDefault();
    if (!game) return;
    if (game.state === "answered") return nextQuestion();
    if (game.state !== "asking") return;
    const text = $("#answer").value;
    if (!text.trim()) return;
    resolve(Matcher.judge(text, game.q.v, INDEX, cfg.level), text);
  });
  $("#btn-skip").onclick = () => { if (game && game.state === "asking") resolve({ kind: "skip" }, ""); };
  $("#btn-next").onclick = () => nextQuestion();
  $("#btn-hint").onclick = () => {
    if (!game || game.state !== "asking") return;
    const v = game.q.v;
    game.hinted++;
    const cls = (CLASSES.find(c => c[0] === v.cls) || [0, v.cls])[1];
    if (game.hinted === 1) $("#hint").textContent = `Hint: ${v.country} - ${cls.toLowerCase()}.`;
    else {
      const name = cfg.level === "family" ? v.familyName : v.name, shape = name.replace(/[A-Za-z0-9]/g, (c, i) => i === 0 ? c : "_");
      $("#hint").textContent = `Hint: ${v.country} - ${cls.toLowerCase()}. Name: ${shape}`;
    }
  };
  $("#btn-flag").onclick = () => {
    if (!game || !game.q) return;
    const q = game.q, k = q.part ? q.im.k + "|" + q.part : q.im.k;
    flags[k] = 1; store.set("flags", flags);
    $("#btn-flag").textContent = "Flagged - hidden from now on";
    $("#btn-flag").disabled = true;
    game.pool.forEach(p => { p.imgs = p.imgs.filter(c => !(c.im.k === q.im.k && (!q.part || c.part === q.part))); });
    game.pool = game.pool.filter(p => p.imgs.length);
  };

  function resolve(verdict, text) {
    const q = game.q, v = q.v, ok = Matcher.isCorrect(verdict);
    game.state = "answered"; game.answered++;
    const pts = ok ? (game.hinted ? 0.5 : 1) : 0;
    game.score += pts;
    game.streak = ok ? game.streak + 1 : 0; game.best = Math.max(game.best, game.streak);
    if (!ok) game.misses.push({ v, im: q.im, text, part: q.part, crop: q.crop });
    const s = stats[v.id] || { n: 0, c: 0, r: [] };
    s.n++; if (ok) s.c++; s.r = (s.r || []).concat(ok ? 1 : 0).slice(-8); stats[v.id] = s; store.set("stats", stats);

    const fb = $("#feedback"); fb.classList.remove("hidden", "good", "bad"); fb.classList.add(ok ? "good" : "bad");
    let msg;
    switch (verdict.kind) {
      case "exact": msg = game.hinted ? "Correct (with a hint, half a point)" : "Correct!"; break;
      case "variant": msg = "Correct - right vehicle, and your variant is fine"; break;
      case "typo": msg = "Correct - minor typo forgiven"; break;
      case "family": msg = `Right family, wrong level - you need the exact variant (${v.familyName} → ?)`; break;
      case "sibling": msg = `Right family, wrong variant - you said ${verdict.tank.name}`; break;
      case "other": msg = `Not this one - you said ${verdict.tank.name}`; break;
      case "skip": msg = "Skipped"; break;
      default: msg = "Not quite";
    }
    $("#fb-verdict").textContent = msg;
    const shownName = cfg.level === "family" ? v.familyName : v.name;
    $("#fb-name").textContent = shownName;
    const era = v.eras.map(e => (ERAS.find(x => x[0] === e) || [0, e])[1]).join(" / ");
    const cls = (CLASSES.find(c => c[0] === v.cls) || [0, v.cls])[1];
    $("#fb-meta").textContent = `${v.country} · ${cls} · ${era}` + (cfg.level === "variant" && v.isVariant && !v.isFamily ? ` · ${v.familyName} family` : "") + (v.aliases && v.aliases.length ? ` · also: ${v.aliases.slice(0, 4).join(", ")}` : "");
    let tell = v.tell || "";
    if (verdict.kind === "other" && verdict.tank.tell) tell += `  (${verdict.tank.name}: ${verdict.tank.tell})`;
    $("#fb-tell").textContent = tell;
    const im = q.im;
    $("#fb-credit").textContent = "";
    $("#fb-credit").append("Photo: ", el("a", { href: im.p, target: "_blank", rel: "noopener" }, (im.a || "Unknown") + " · " + im.l + " · Wikimedia Commons"));
    $("#btn-flag").disabled = false; $("#btn-flag").textContent = q.part ? "Flag bad crop / photo" : "Flag bad photo";
    $("#btn-submit").classList.add("hidden");
    $("#btn-hint").classList.add("hidden"); $("#btn-skip").classList.add("hidden");
    $("#answer").readOnly = true;
    $("#hint").textContent = "";
    drawQuestion(q, true);
    updateHud();
    $("#btn-next").textContent = cfg.len && game.round >= cfg.len ? "See results" : "Next →";
    $("#btn-next").focus({ preventScroll: true });
    fb.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  function endGame() {
    if (!game) return;
    const g = game;
    $("#res-score").textContent = `${fmt(g.score)} / ${g.answered}` + (g.answered ? `  (${Math.round(100 * g.score / g.answered)}%)` : "") + (g.best > 1 ? ` · best streak ${g.best}` : "");
    const box = $("#res-misses"); box.textContent = "";
    if (g.misses.length) box.append(el("h2", {}, "Ones to revisit"));
    g.misses.forEach(m => box.append(el("div", { class: "miss" },
      el("img", { src: imgUrl(m.im, null).replace(/\/\d+px-/, "/500px-"), alt: m.v.name, loading: "lazy", referrerpolicy: "no-referrer" }),
      el("div", {}, el("strong", {}, cfg.level === "family" ? m.v.familyName : m.v.name), el("div", { class: "muted small" }, m.text ? `You said: ${m.text}` : "Skipped"), el("div", { class: "small" }, m.v.tell || "")))));
    show("results");
    game = null;
  }

  /* ------------------------------------------------------------------ stats & credits */
  function renderStats() {
    const body = $("#stats-body"); body.textContent = "";
    const rows = Object.keys(stats).map(id => ({ v: BYID[id], s: stats[id] })).filter(r => r.v && r.s.n);
    if (!rows.length) body.append(el("p", {}, "Nothing yet - play a round first."));
    else {
      rows.sort((a, b) => a.s.c / a.s.n - b.s.c / b.s.n);
      const t = el("table", {}, el("tr", {}, el("th", {}, "Vehicle"), el("th", {}, "Seen"), el("th", {}, "Right"), el("th", {}, "Accuracy")));
      rows.forEach(({ v, s }) => { const p = Math.round(100 * s.c / s.n); t.append(el("tr", {}, el("td", {}, v.name), el("td", {}, s.n), el("td", {}, s.c),
        el("td", {}, el("span", { class: "bar", style: `width:${p * 0.8}px` }), " " + p + "%"))); });
      body.append(t);
    }
    $("#flag-list").value = Object.keys(flags).join("\n");
  }
  $("#btn-reset").onclick = () => { if (confirm("Reset all stats?")) { stats = {}; imgSeen = {}; store.set("stats", stats); store.set("imgseen", imgSeen); renderStats(); } };
  $("#btn-clearflags").onclick = () => { flags = {}; store.set("flags", flags); renderStats(); };

  function renderCredits() {
    const body = $("#credits-body"); body.textContent = "";
    DATA.vehicles.forEach(v => {
      const ims = IMAGES[v.id] || [];
      body.append(el("details", { class: "credit-group" }, el("summary", {}, `${v.name} (${ims.length})`),
        el("ul", {}, ims.map(im => el("li", {}, el("a", { href: im.p, target: "_blank", rel: "noopener" }, decodeURIComponent(im.k)), ` - ${im.a || "Unknown"}, ${im.l}`)))));
    });
  }
})();
