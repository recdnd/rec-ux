// 946 = デザイン支援会社型 UI/UX 版(2026-12-03 主筆「作品集鏈結應該是那個網絡的那個有視頻的作品集，對應pdf內容，不是一個pdf網頁版，也要針對goodpatch建模的」).
//   骨格は 7xw(左 = 舞台, 右 = 板塊と事例の列 + 説明)から. 違い:
//   - 板塊 = PDF 作品集の目次の一行ずつ. 右の灰字 = PDF の頁(boards.json kind).
//   - 事例は 2 種: 動画(c.video, 7xw と同じ録画)/ PDF のその頁の図(c.panel -> p/<頁>.html を舞台の iframe に収める, 頁の中で縮尺を合わせる).
//   - 説明は c.rows([[札, 文], ...])をそのまま並べる. 動画 = 課題 / 設計 / 結果, 図 = 旧 / 判断 / 今 など PDF の字.
//   - 日本語だけ(PDF と同じ). 燈泡なし.
//   - 板塊名に live があれば 🕹️: 押すとその真頁面を舞台に.
// データは PD+FC 側 Goodpatch 作品集 build.py が書く(data/cases.json, data/boards.json, p/, img/, movies/).
(async () => {
  const [cases, boards] = await Promise.all(
    ["data/cases.json", "data/boards.json"].map((u) => fetch(u, { cache: "no-cache" }).then((r) => r.json())));
  const board = Object.fromEntries(boards.map((b) => [b.id, b]));
  const $ = (id) => document.getElementById(id);
  const list = $("list"), vid = $("vid"), frame = $("live"), rows = $("rows"), root = document.documentElement;
  const size = (w, h) => {
    root.style.setProperty("--r", `${w}/${h}`);
    root.style.setProperty("--nw", `${w / 2}px`);
  };
  vid.addEventListener("loadedmetadata", () => { if (vid.videoWidth) size(vid.videoWidth, vid.videoHeight); });

  const link = (url) => {
    const lk = document.createElement("a");
    lk.className = "lk";
    lk.href = url; lk.target = "_blank"; lk.rel = "noopener";
    lk.innerHTML = `🔗<span></span>`;
    lk.querySelector("span").textContent = url.replace(/^https?:\/\//, "").replace(/\/$/, "");
    return lk;
  };

  const items = [];
  let last = null, n = 0;
  cases.forEach((c) => {
    if (c.board !== last) {
      last = c.board; n = 0;
      const b = board[c.board] || { id: c.board, name: c.board };
      const h = document.createElement("div");
      h.className = "bd";
      h.innerHTML = `<span class="t"></span><span class="k"></span>`;
      h.querySelector(".t").textContent = b.name;
      h.querySelector(".k").textContent = b.kind || "";
      if (b.live) {
        h.classList.add("live");
        h.setAttribute("role", "button");
        h.tabIndex = 0;
        h.insertAdjacentHTML("beforeend", `<span class="p">🕹️</span>`);
        h.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); h.click(); } });
        items.push({ key: c.board, el: h, kind: "board", ref: b });
      }
      if (b.url) {
        const lk = link(b.url);
        lk.addEventListener("click", (e) => e.stopPropagation());
        h.appendChild(lk);
      }
      list.appendChild(h);
    }
    const r = document.createElement("button");
    r.className = "row";
    r.innerHTML = `<span class="n">${++n}</span><span class="t"></span><span class="m"></span>`;
    r.querySelector(".t").textContent = c.title + (c.phone ? " 📱" : "");
    r.querySelector(".m").textContent = c.video ? "▶" : "";
    items.push({ key: c.id, el: r, kind: "case", ref: c });
    list.appendChild(r);
  });
  items.forEach((it, j) => it.el.addEventListener("click", () => { cur = show(j); }));

  const fill = (it) => {
    const c = it.kind === "case" ? it.ref : null;
    $("t").textContent = c ? c.title + (c.phone ? " 📱" : "") : it.ref.name;
    $("line").textContent = c ? c.line || "" : (it.ref.live || "").replace(/^https?:\/\//, "").replace(/\/$/, "") + " をそのまま触れます";
    rows.textContent = "";
    rows.hidden = !c;
    (c ? c.rows || [] : []).forEach(([k, v]) => {
      const dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = k; dd.textContent = v; rows.append(dt, dd);
    });
    $("role").textContent = c && c.role ? c.role.join(" / ") : "";
  };
  const side = $("side"), detail = $("detail"), desk = matchMedia("(min-width:761px)");
  const reserve = () => {
    detail.style.minHeight = "";
    if (!desk.matches) return;
    let h = 0;
    items.forEach((it) => { fill(it); h = Math.max(h, detail.scrollHeight); });
    // 列はスクロールするので, 説明は最長の事例の高さを取る(右欄の 6 割まで)
    detail.style.minHeight = Math.min(h, side.clientHeight * 0.6) + "px";
    fill(items[cur]);
    items[cur].el.scrollIntoView({ block: "nearest" });   // 説明の高さが決まって列が縮んだあとに, 選んだ行を見える所へ
  };

  const stageVideo = (c) => {
    size(...(c.size || "2000x1600").split("x").map(Number));
    vid.hidden = false; frame.hidden = true; frame.removeAttribute("src"); root.classList.remove("pnl");
    vid.src = c.video + (c.v ? "?v=" + c.v : ""); vid.play().catch(() => {});
  };
  const stageFrame = (src, pnl) => {
    vid.hidden = true; frame.hidden = false; root.classList.toggle("pnl", !!pnl);
    vid.removeAttribute("src"); vid.load();
    if (frame.getAttribute("src") !== src) frame.src = src;
  };
  function show(j) {
    const it = items[j];
    items.forEach((x, k) => x.el.classList.toggle("on", k === j));
    fill(it);
    if (it.kind === "board") stageFrame(it.ref.live, false);
    else if (it.ref.video) stageVideo(it.ref);
    else stageFrame(`p/${it.ref.panel}.html`, true);
    history.replaceState(null, "", "#" + it.key);
    it.el.scrollIntoView({ block: "nearest" });
    return j;
  }
  const find = (k) => {
    const j = items.findIndex((x) => x.key === k);
    if (j >= 0) return j;
    const s = items.findIndex((x) => x.kind === "case" && x.ref.start);
    return s >= 0 ? s : items.findIndex((x) => x.kind === "case");
  };

  let cur = show(find(location.hash.slice(1)));
  reserve();
  addEventListener("resize", reserve);
  addEventListener("hashchange", () => { cur = show(find(location.hash.slice(1))); });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const j = cur + (e.key === "ArrowDown" ? 1 : -1);
    if (j >= 0 && j < items.length) cur = show(j);
  });
})();
