/* Answer matching for Tank Trivia.
 *
 * Goals
 *  - Accept every sensible spelling of the same tank: case, punctuation, spacing,
 *    roman numerals ("Panzer IV" = "panzer 4" = "pz.kpfw. iv"), Mk/Mark/Ausf noise.
 *  - Accept variants of the right tank: "Panzer IV Ausf. H", "Leopard 2A6", "M1A2 SEPv3".
 *  - Tolerate small typos - but never turn one tank into a different one: if the digits
 *    differ ("T-54" vs "T-55") a fuzzy match is refused, and an exact hit on another
 *    tank always beats a fuzzy hit on the right one.
 *
 * verdict.kind:
 *   exact    - an accepted name/alias
 *   variant  - right tank plus a variant suffix (accepted)
 *   typo     - right tank with a small spelling error (accepted)
 *   other    - you named a different tank (verdict.tank = that tank)
 *   wrong    - no idea
 *   empty
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.Matcher = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const ROMAN = { i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7, viii: 8, ix: 9, x: 10 };
  const NOISE = new Set(["tank", "the", "mbt", "ausf", "ausfuhrung", "mk", "mark", "mod", "model",
    "main", "battle", "heavy", "medium", "light", "german", "soviet", "russian", "american", "british",
    "chinese", "japanese", "french", "sd", "kfz", "pz", "panzerkampfwagen", "pzkpfw", "pzkpfw."]);
  // Words dropped only when they are the *leading* "pz"/"panzerkampfwagen" style prefix handled below.

  function stripDiacritics(s) {
    return s.normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/ß/g, "ss").replace(/ø/g, "o");
  }

  /* Normalise to a compact comparison key. */
  function norm(raw, opts) {
    opts = opts || {};
    let s = stripDiacritics(String(raw || "")).toLowerCase();
    s = s.replace(/&/g, " and ");
    // split letter/digit boundaries into tokens: "t72b3" -> "t 72 b 3" (for roman/noise handling)
    s = s.replace(/[^a-z0-9]+/g, " ").trim();
    if (!s) return "";
    let toks = s.split(" ");
    // pz / panzerkampfwagen prefix before a roman/number => "panzer"
    toks = toks.map((t, i) => {
      if ((t === "pz" || t === "pzkpfw" || t === "panzerkampfwagen" || t === "pzkpfw") ) return "panzer";
      return t;
    });
    // collapse "panzer panzer"
    toks = toks.filter((t, i) => !(t === "panzer" && toks[i - 1] === "panzer"));
    toks = toks.filter(t => !NOISE.has(t) || t === "panzer");
    // roman numerals -> digits (whole tokens only; "v" alone after a word counts as 5)
    toks = toks.map((t, i) => (i > 0 && ROMAN[t] ? String(ROMAN[t]) : t));
    // glued roman: "panzeriv" handled by compact stage
    let k = toks.join("");
    // roman suffix glued to a name e.g. "tigerii", "panzeriv", "leopardii", "challengerii"
    k = k.replace(/^([a-z]{4,})(viii|vii|iii|ii|iv|vi|ix|v|x|i)$/, (m, a, r) => a + ROMAN[r]);
    return k;
  }

  function lev(a, b, max) {
    if (a === b) return 0;
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev = new Array(b.length + 1), cur = new Array(b.length + 1);
    for (let j = 0; j <= b.length; j++) prev[j] = j;
    for (let i = 1; i <= a.length; i++) {
      cur[0] = i;
      let rowMin = cur[0];
      for (let j = 1; j <= b.length; j++) {
        const c = a[i - 1] === b[j - 1] ? 0 : 1;
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + c);
        if (cur[j] < rowMin) rowMin = cur[j];
      }
      if (rowMin > max) return max + 1;
      [prev, cur] = [cur, prev];
    }
    return prev[b.length];
  }

  const digits = s => s.replace(/[^0-9]/g, "");

  function maxTypos(len) {
    if (len <= 4) return 0;
    if (len <= 7) return 1;
    if (len <= 12) return 2;
    return 3;
  }

  /* Is `input` the alias followed by a plausible variant suffix? e.g. m1 + a2sepv3 */
  function variantOf(input, alias) {
    if (alias.length < 2 || input.length <= alias.length || !input.startsWith(alias)) return false;
    const suffix = input.slice(alias.length);
    const endsDigit = /[0-9]$/.test(alias);
    if (endsDigit && /^[0-9]/.test(suffix)) return false; // t72 vs t726 / m1 vs m10
    // variant suffix: short letter/digit groups, e.g. "a6", "b3", "ms", "a1e1", "sepv3", "h", "e8"
    return suffix.length <= 10 && /^[a-z0-9]+$/.test(suffix);
  }

  /* Records: {id, name, aliases, family, familyName, isFamily, isVariant}. A record can be a pure family ("T-72"),
     a pure variant ("T-72B3"), or both (a vehicle with no variants). */
  function buildIndex(records) {
    const idx = [];
    for (const t of records) {
      const names = [t.name].concat(t.aliases || []);
      const seen = new Set();
      for (const n of names) {
        const k = norm(n);
        if (!k || seen.has(k)) continue;
        seen.add(k);
        idx.push({ key: k, tank: t, display: n, fam: t.family || t.id, famOnly: !!t.isFamily && !t.isVariant });
      }
    }
    return idx;
  }

  /* Judge a typed answer.
   *   level "family"  - any variant of the right family counts ("T-72", "T-72B3", "t72 ural" all fine for any T-72)
   *   level "variant" - must be the exact variant; the bare family name gives kind "family",
   *                     another variant of the same family gives kind "sibling" (both are NOT correct).
   */
  function judge(input, correct, index, level) {
    level = level || "family";
    const k = norm(input);
    if (!k) return { kind: "empty" };
    const fam = correct.family || correct.id;
    const hitOk = e => level === "family" ? e.fam === fam : e.tank.id === correct.id;

    // classify a matched entry that is not the right answer
    const wrongHit = (e, extra) => {
      if (level === "variant" && e.fam === fam) return Object.assign({ kind: e.famOnly ? "family" : "sibling", tank: e.tank }, extra);
      return Object.assign({ kind: "other", tank: e.tank }, extra);
    };

    // 1. exact hits (a variant record beats a bare family record sharing the same key)
    const exact = index.filter(e => e.key === k);
    if (exact.length) {
      if (exact.some(hitOk)) return { kind: "exact", tank: correct };
      if (level === "variant" && exact.some(e => e.famOnly && e.fam === fam)) return { kind: "family", tank: exact.find(e => e.famOnly && e.fam === fam).tank };
      exact.sort((a, b) => a.famOnly - b.famOnly);
      return wrongHit(exact[0]);
    }

    // 2. variant suffix on the right vehicle (family level only): "panzer 4 ausf h", "leopard 2a6", "m1a2 sepv3"
    if (level === "family") {
      let bestVar = null;
      for (const e of index) if (variantOf(k, e.key) && (!bestVar || e.key.length > bestVar.key.length)) bestVar = e;
      if (bestVar) return hitOk(bestVar) ? { kind: "variant", tank: correct } : wrongHit(bestVar);
    }

    // 3. fuzzy: same digits, same final character, small edit distance, unique best record
    let best = null, tie = false;
    const dIn = digits(k);
    for (const e of index) {
      if (digits(e.key) !== dIn) continue;
      if (k[k.length - 1] !== e.key[e.key.length - 1]) continue; // "panzer4g" must not drift to "panzer4h"
      const max = maxTypos(Math.min(k.length, e.key.length));
      if (!max) continue;
      const d = lev(k, e.key, max);
      if (d <= max) {
        if (!best || d < best.d) { best = { d, e }; tie = false; }
        else if (d === best.d && e.tank.id !== best.e.tank.id && !(level === "family" && e.fam === best.e.fam)) tie = true;
      }
    }
    if (best && !tie) return hitOk(best.e) ? { kind: "typo", tank: correct } : wrongHit(best.e, { fuzzy: true });
    return { kind: "wrong" };
  }

  const isCorrect = v => v.kind === "exact" || v.kind === "variant" || v.kind === "typo";

  return { norm, judge, buildIndex, isCorrect, lev };
});
