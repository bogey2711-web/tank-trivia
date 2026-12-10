/* Live photo source: fetches photos for a vehicle straight from Wikimedia Commons in the player's browser
 * (CORS-enabled API, so it works from GitHub Pages / iPhone Safari) and caches the list in localStorage.
 * Used for any vehicle that has no pre-built, tagged photo list in data/images.json. */
(function (root) {
  "use strict";
  const API = "https://commons.wikimedia.org/w/api.php";
  const CACHE_KEY = "tt.live.v4.", TTL = 1000 * 60 * 60 * 24 * 14, MAX = 24;
  const BAD = /plaque|model|diagram|drawing|\.svg|blueprint|interior|toy|lego|world of tanks|wot|screenshot|map|logo|badge|insignia|poster|stamp|painting|illustration|cutaway|turret ring|engine|gearbox|crew|soldiers|infantry|statue|sticker|cartoon|war thunder|diorama|paper|render|sketch|kit |trailer|train|rail|ship|aircraft|cover|book|document|scan|manual|drive ?train|damaged|wreck|destroyed|burning|knocked|hetzer|jagdpanzer|marder|stug|sturmgesch|bergepanzer|munition/i;
  const BAD_SUB = /destroyed|abandoned|wreck|autoloader|terminator|koalitsiya|prokhod|mock-?up|scale|videos?|firing|diesel|object \\d|hetzer|jagdpanzer|marder|flak|bergepanzer|munition|ammunition|brummbar|stug|sturmgesch|wespe|hummel|nashorn|replica|model|interior|detail|engine|plans|drawing|in art|in games|video|maintenance|accident|wreck|toy|miniature|crew|people|soldiers|monument|memorial|signs|stamps|insignia|markings|recovery|bridge|mine ?clear|flamm|crocodile|avre|ambulance|chassis|unidentified|trailer|logistics/i;
  const OK_LIC = /^(cc[- ]by|cc0|public domain|pd|attribution|gfdl|fal|ogl|open government)/i;

  const strip = s => (s || "").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#0?39;/g, "'").trim();
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  async function api(params, tries) {
    const url = API + "?" + new URLSearchParams(Object.assign({ format: "json", formatversion: "2", origin: "*" }, params));
    let delay = 1500;
    for (let i = 0; i < (tries || 4); i++) {
      try {
        const r = await fetch(url);
        if (r.ok) return await r.json();
      } catch (e) { /* network hiccup, retry */ }
      await new Promise(r => setTimeout(r, delay)); delay *= 2;
    }
    throw new Error("Wikimedia request failed");
  }

  function usable(title, ii) {
    if (!ii || ii.mime !== "image/jpeg") return null;
    const w = ii.width, h = ii.height;
    if (w < 1000 || h < 560 || w / h > 3.2 || w / h < 0.6) return null;
    if (BAD.test(title)) return null;
    const em = ii.extmetadata || {};
    const lic = strip((em.LicenseShortName || {}).value);
    if (!OK_LIC.test(lic)) return null;
    return { k: title.replace(/^File:/, ""), u: ii.thumburl, w, h, a: strip((em.Artist || {}).value).slice(0, 80) || "Unknown", l: lic, p: ii.descriptionurl };
  }

  async function filesIn(cat) {
    const d = await api({ action: "query", generator: "categorymembers", gcmtitle: cat, gcmtype: "file", gcmlimit: 40,
      prop: "imageinfo", iiprop: "url|size|mime|extmetadata", iiurlwidth: 960, iiextmetadatafilter: "LicenseShortName|Artist" });
    return ((d.query || {}).pages || []).map(p => usable(p.title, (p.imageinfo || [])[0])).filter(Boolean);
  }

  const alnum = t => t.toLowerCase().replace(/^category:/, "").replace(/\b(tanks?|\(tank\))\b/g, "").replace(/[^a-z0-9]/g, "");

  async function subcatsOf(cat) {
    const sd = await api({ action: "query", list: "categorymembers", cmtitle: cat, cmtype: "subcat", cmlimit: 100 });
    const key = alnum(cat);
    // only sub-categories that are named after the same vehicle (drops BMO-T, TOS-1, Junkers T 26, ...)
    return ((sd.query || {}).categorymembers || []).map(m => m.title).filter(t => !BAD_SUB.test(t) && alnum(t).includes(key));
  }

  async function fetchVehicle(v) {
    const cats = (v.cats || []).map(c => "Category:" + c); // verified against Commons at build time; never guessed here
    if (!cats.length) return [];
    const sources = shuffle(cats.slice()).slice(0, 8);
    const subs = shuffle((await Promise.all(sources.slice(0, 2).map(c => subcatsOf(c).catch(() => [])))).flat()).slice(0, 5);
    const lists = (await Promise.all(sources.concat(subs).map(c => filesIn(c).catch(() => [])))).map(shuffle);
    const pick = [], seen = new Set();
    for (let i = 0; pick.length < MAX && lists.some(l => i < l.length); i++)
      for (const l of lists) if (i < l.length && !seen.has(l[i].k) && pick.length < MAX) { pick.push(l[i]); seen.add(l[i].k); }
    return pick;
  }

  const pending = {};
  function photos(v) {
    try {
      const c = JSON.parse(localStorage.getItem(CACHE_KEY + v.id));
      if (c && Date.now() - c.t < TTL && c.imgs.length) return Promise.resolve(c.imgs);
    } catch (e) {}
    if (pending[v.id]) return pending[v.id];
    return pending[v.id] = fetchVehicle(v).then(imgs => {
      delete pending[v.id];
      if (imgs.length) try { localStorage.setItem(CACHE_KEY + v.id, JSON.stringify({ t: Date.now(), imgs })); } catch (e) {}
      return imgs;
    }).catch(e => { delete pending[v.id]; return []; });
  }

  root.Live = { photos };
})(window);
