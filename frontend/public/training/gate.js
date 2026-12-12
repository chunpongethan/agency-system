/* 承瑞 培训页 · 密码
   Every page in /training/ (loaded by tracker.js; the 演练剧本 page loads it directly).
   Before the learner can start anything (start / chapter / play / quiz buttons, the video itself)
   it asks for the training password. A correct entry is remembered in this browser for 3 days.
   Pages whose own content is the material (data-gate="load" on the script tag) ask on open.
   This is a soft gate to keep casual visitors out, not real access control: the files are public.
   To change the password: set HASH to sha256("heritree-training|" + newPassword) in hex. */
(function () {
  if (window.__htGate) return; window.__htGate = true;
  var HASH = "cb2ec9b06912f504dd1b3e5d05439fb0cab78c9c4247436376a2c3d446e2feb2";
  var KEY = "ht-train-pass", DAYS = 3;
  var me = document.currentScript;
  var onLoad = !!(me && me.getAttribute("data-gate") === "load");

  function ok() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || "null");
      return !!(v && v.h === HASH && v.exp > Date.now());
    } catch (e) { return false; }
  }
  function remember() {
    try { localStorage.setItem(KEY, JSON.stringify({ h: HASH, exp: Date.now() + DAYS * 864e5 })); } catch (e) {}
  }

  /* SHA-256 (small, so it also works where crypto.subtle isn't available) */
  function sha256(s) {
    var K = [], H = [], i, j;
    function frac(x) { return ((x - Math.floor(x)) * 4294967296) | 0; }
    for (var c = 0, n = 2; c < 64; n++) {
      for (j = 2; j * j <= n; j++) if (n % j === 0) break;
      if (j * j > n) { if (c < 8) H[c] = frac(Math.pow(n, 1 / 2)); K[c++] = frac(Math.pow(n, 1 / 3)); }
    }
    var b = unescape(encodeURIComponent(s)), l = b.length * 8, w = [];
    b += "\x80"; while (b.length % 64 !== 56) b += "\x00";
    for (i = 0; i < b.length; i++) w[i >> 2] |= b.charCodeAt(i) << (24 - (i % 4) * 8);
    w.push(0, l);
    function r(x, n) { return (x >>> n) | (x << (32 - n)); }
    for (i = 0; i < w.length; i += 16) {
      var W = w.slice(i, i + 16), a = H.slice(0);
      for (j = 0; j < 64; j++) {
        if (j >= 16) {
          var x = W[j - 15], y = W[j - 2];
          W[j] = (W[j - 16] + (r(x, 7) ^ r(x, 18) ^ (x >>> 3)) + W[j - 7] + (r(y, 17) ^ r(y, 19) ^ (y >>> 10))) | 0;
        }
        var e = a[4], t1 = a[7] + (r(e, 6) ^ r(e, 11) ^ r(e, 25)) + ((e & a[5]) ^ (~e & a[6])) + K[j] + W[j];
        var A = a[0], t2 = (r(A, 2) ^ r(A, 13) ^ r(A, 22)) + ((A & a[1]) ^ (A & a[2]) ^ (a[1] & a[2]));
        a = [(t1 + t2) | 0].concat(a); a[4] = (a[4] + t1) | 0; a.pop();
      }
      for (j = 0; j < 8; j++) H[j] = (H[j] + a[j]) | 0;
    }
    return H.map(function (v) { return ("00000000" + (v >>> 0).toString(16)).slice(-8); }).join("");
  }

  var css = ".htpw-ov{position:fixed;inset:0;z-index:10000;background:rgba(59,34,15,.6);display:flex;align-items:center;justify-content:center;padding:16px}" +
    ".htpw-box{background:#FFFBF3;color:#3B220F;border-radius:16px;max-width:340px;width:100%;padding:22px 20px;box-shadow:0 12px 40px rgba(0,0,0,.25);font-family:'PingFang SC','Noto Sans SC','Microsoft YaHei',system-ui,sans-serif}" +
    ".htpw-box h2{margin:0 0 6px;font-size:19px}.htpw-box p{margin:0 0 12px;color:#6E5238;font-size:14px;line-height:1.6}" +
    ".htpw-box input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:10px 12px;border:1px solid #E7D5B2;border-radius:10px;background:#fff;color:inherit}" +
    ".htpw-box input:focus{outline:2px solid #C9862E;outline-offset:1px}" +
    ".htpw-err{color:#A52A1F;font-size:13px;min-height:18px;margin:6px 0 4px}" +
    ".htpw-row{display:flex;gap:8px}.htpw-row button{flex:1;border:0;border-radius:10px;padding:11px;font:inherit;font-weight:700;font-size:15px;cursor:pointer}" +
    ".htpw-go{background:#5A2E12;color:#FCE9C8}.htpw-no{background:#F3E6CF;color:#5A2E12}";

  var open = false;
  function ask(then, canCancel) {
    if (open) return; open = true;
    if (!document.getElementById("htpw-css")) {
      var st = document.createElement("style"); st.id = "htpw-css"; st.textContent = css; document.head.appendChild(st);
    }
    var ov = document.createElement("div"); ov.className = "htpw-ov";
    ov.innerHTML = '<form class="htpw-box" role="dialog" aria-modal="true" aria-labelledby="htpw-t">' +
      '<h2 id="htpw-t">请输入培训密码</h2>' +
      '<p>承瑞内部培训材料。输入一次，这部手机 3 天内不用再输。</p>' +
      '<label for="htpw-in" style="position:absolute;left:-9999px">培训密码</label>' +
      '<input id="htpw-in" type="password" autocomplete="current-password" placeholder="培训密码">' +
      '<div class="htpw-err" id="htpw-err" aria-live="polite"></div>' +
      '<div class="htpw-row">' + (canCancel ? '<button type="button" class="htpw-no">取消</button>' : '') +
      '<button type="submit" class="htpw-go">确定</button></div></form>';
    document.body.appendChild(ov);
    var inp = ov.querySelector("input"); setTimeout(function () { inp.focus(); }, 50);
    function close() { open = false; if (ov.parentNode) ov.parentNode.removeChild(ov); }
    var no = ov.querySelector(".htpw-no"); if (no) no.addEventListener("click", close);
    ov.querySelector("form").addEventListener("submit", function (e) {
      e.preventDefault();
      if (sha256("heritree-training|" + inp.value.trim()) === HASH) { remember(); close(); if (then) then(); }
      else { document.getElementById("htpw-err").textContent = "密码不正确，请再试一次。"; inp.select(); }
    });
  }

  var SEL = "button,a[href],input,select,textarea,video,audio,[role=button],.ep,.mod,.card,.opt,.o,#stage,#bstart";
  function guard(e) {
    if (ok()) return;
    var t = e.target && e.target.closest ? e.target.closest(SEL) : null;
    if (!t || t.closest(".htpw-ov") || t.closest(".htqa-ov")) return;
    // 同页锚点（目录跳转）不拦
    if (t.tagName === "A" && (t.getAttribute("href") || "").charAt(0) === "#") return;
    e.stopImmediatePropagation();
    if (e.type !== "touchstart") e.preventDefault();   // 不能挡 touchstart，否则手机上不会产生 click
    if (e.type === "click") ask(function () { try { t.click(); } catch (x) {} }, true);
  }
  ["pointerdown", "mousedown", "touchstart", "click"].forEach(function (ev) {
    document.addEventListener(ev, guard, { capture: true, passive: false });
  });
  document.addEventListener("keydown", function (e) {
    if (!ok() && (e.key === "Enter" || e.key === " ") && !(e.target.closest && e.target.closest(".htpw-ov,.htqa-ov"))) {
      var t = e.target.closest && e.target.closest(SEL);
      if (t) { e.preventDefault(); e.stopImmediatePropagation(); ask(function () { try { t.click(); } catch (x) {} }, true); }
    }
  }, true);
  // 媒体在未解锁时一律不播放
  document.addEventListener("play", function (e) {
    if (!ok() && e.target && e.target.pause) { e.target.pause(); ask(function () { try { e.target.play(); } catch (x) {} }, true); }
  }, true);

  function init() { if (onLoad && !ok()) ask(null, false); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
