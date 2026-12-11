#!/usr/bin/env python3
"""p.rec.ooo/resume/ 產出器(2026-11-08).

事實只在 tools/resume/data.json. 這支把它寫成兩張靜態頁:
  resume/index.html     英語(x-default). 瀏覽器語言是日語而且網址沒帶 ?hl= 時, 轉到 ja/.
  resume/ja/index.html  日語.
靜態寫死是為了搜尋引擎和 scout 平台的預覽讀得到內容(不靠 JS 畫).
樣式照前端契約: 系統黑字, 連結系統藍底色框 .07 / .14 / .22, 無框, 邊距 4px, 角落物件 2px, 不放說明字.
語言鍵在右上(換頁連結), 右下 🖨️ = 列印(瀏覽器存 PDF), 列印時兩顆都不出.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = json.loads((ROOT / "tools/resume/data.json").read_text())
E = html.escape

CSS = """
:root{ --ink:#000; --op:#0000ff; --bg:#fff; --dim:.55; --float-k:0,0,255;
  --font: ui-monospace,"SF Mono",Menlo,"Courier New","Hiragino Sans","PingFang TC",monospace; }
html{ background:var(--bg); }
html,body{ margin:0; padding:0; color:var(--ink); }
body{ font:12px/1.5 var(--font); padding:4px 4px 40px; box-sizing:border-box; }
button,input,select,textarea{ border:0; }
main{ max-width:640px; margin:0 auto; padding-top:24px; }
p,ul,dl,dd{ margin:0; padding:0; }
ul{ list-style:none; }
section{ margin-top:16px; }
h1{ font:inherit; font-size:16px; margin:0; }
h2{ font:inherit; opacity:var(--dim); margin:0 0 4px; }
.alias{ opacity:var(--dim); }
.contact{ display:flex; flex-wrap:wrap; gap:3px 8px; margin-top:4px; }
a{ color:var(--op); text-decoration:none; padding:1px; background:rgba(var(--float-k),.07); }
a:hover,a:focus-visible{ background:rgba(var(--float-k),.14); outline:0; }
a:active{ background:rgba(var(--float-k),.22); }
.work li{ margin-bottom:4px; }
.kind{ opacity:var(--dim); margin-left:8px; }
.row{ display:grid; grid-template-columns:200px 1fr; gap:0 8px; }
.when{ opacity:var(--dim); }
.open{ margin-top:4px; }
.hire p{ margin-bottom:4px; }
.hire .acts{ display:flex; align-items:center; gap:3px; }
.hire button{ font:inherit; padding:1px; cursor:pointer; background:none; opacity:.85; }
.hire button:hover,.hire button:focus-visible{ opacity:1; outline:0; }
.hire .ok{ opacity:var(--dim); }
/* 迷你 talk(12-11): 照 rec.ooo/talk 的櫃台, 縮成一塊. 問 = 黃, 答 = 白靠右, ➤ = 替對方先填好的答案(自動青) */
.chat{ max-width:368px; margin-bottom:6px; background:rgba(0,0,0,.86); color:#fff; }
#clog{ max-height:240px; overflow-y:auto; padding:6px; display:flex; flex-direction:column; gap:5px; }
#clog::-webkit-scrollbar{ width:4px } #clog::-webkit-scrollbar-thumb{ background:rgba(255,255,255,.2) }
.m{ white-space:pre-wrap; word-break:break-word; max-width:92%; }
.m.q{ color:#ffd400; } .m.you{ align-self:flex-end; text-align:right; }
#copts{ display:flex; flex-direction:column; align-items:flex-start; gap:2px; padding:0 6px 4px; }
#copts:empty{ display:none; }
#copts button{ padding:1px 3px; cursor:pointer; color:#00ffea; background:rgba(255,255,255,.08); }
#copts button:hover,#copts button:focus-visible{ background:rgba(255,255,255,.18); outline:0; }
#cbar{ display:flex; gap:4px; padding:4px 6px; background:rgba(255,255,255,.06); }
#cbar input{ flex:1; min-width:0; background:none; color:#fff; font:inherit; outline:0; }
#cbar button{ cursor:pointer; color:#fff; background:none; opacity:.8; } #cbar button:hover{ opacity:1; }
#cbar.off{ opacity:.3; pointer-events:none; }
.hl{ position:fixed; top:2px; right:2px; }
.dock{ position:fixed; right:2px; bottom:2px; display:flex; gap:4px; z-index:40; }
.dock button{ font:inherit; font-size:11px; line-height:1.2; padding:3px 7px; cursor:pointer; user-select:none;
  background:rgba(var(--float-k),.07); -webkit-backdrop-filter:blur(8px); backdrop-filter:blur(8px); }
.dock button:hover{ background:rgba(var(--float-k),.14); }
.dock button:active{ background:rgba(var(--float-k),.22); }
@media (max-width:560px){ main{ padding-top:20px; } .row{ grid-template-columns:1fr; margin-bottom:4px; } }
@media print{
  @page{ size:A4; margin:16mm; }
  .hl,.dock,.hire button,.hire .ok,.chat{ display:none; }
  body{ padding:0; font-size:10.5px; }
  main{ max-width:none; padding:0; }
  a{ background:none; color:var(--ink); padding:0; }
  a[data-u]::after{ content:" " attr(data-u); opacity:var(--dim); }
}
"""

def page(lang):
    ja = lang == "ja"
    L = lambda o: o[lang]
    canon = "https://p.rec.ooo/resume/ja/" if ja else "https://p.rec.ooo/resume/"
    # 2026-11-22 主筆「rec dungeons/rec ooo等都不要檢索到我resume xuejuntao 還有招人可以搜到的詞」:
    # title / description / h1 / JSON-LD 不放 Rec 與 rec.ooo, 改放本名 + 職稱 + 所在地 + 專長(職稱照 rec.ooo 首頁 jobTitle).
    # 2026-11-24 主筆「我不是uiux設計師」「用獨立開發者比較好」: 職稱只寫 Independent Developer / 個人開発者.
    # 同日「resume也必須從rec ooo 和rec dungeosn是搜不到的」: 聯絡列不放 rec.ooo 連結, Work 的樂隊條目不叫 Rec Dungeons(data.json).
    title = ("セツ シュントウ(XUE JUNTAO) 個人開発者 東京 | レジュメ" if ja
             else "Xue Juntao - Independent Developer, Tokyo | Resume")
    desc = ("XUE JUNTAO(セツ シュントウ)のレジュメ。東京の個人開発者。"
            "就職先を探しています。プロダクトデザイン、フロントエンド開発、イラスト。中国語、英語、日本語。作品、担当、学歴、語学。" if ja
            else "Resume of Xue Juntao, independent developer in Tokyo. Open to work. "
                 "Product design, front-end development, illustration. Chinese, English, Japanese. Work, role, education, languages.")
    other = ('<a class="hl" href="../?hl=en" hreflang="en" lang="en">EN</a>' if ja
             else '<a class="hl" href="ja/" hreflang="ja" lang="ja">日本語</a>')
    # 英語頁才轉: 日語瀏覽器 + 網址沒帶 ?hl= -> ja/. 從日語頁按 EN 來的帶 ?hl=en, 不轉回去.
    redirect = "" if ja else """<script>
(function(){ try{ if(location.search.indexOf("hl=")>=0) return;
  var l=((navigator.languages&&navigator.languages[0])||navigator.language||"").toLowerCase();
  if(l.indexOf("ja")===0) location.replace("ja/"); }catch(e){} })();
</script>
"""
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": canon, "inLanguage": lang,
          "mainEntity": {"@type": "Person", "name": D["name"]["en"], "alternateName": ["XUE JUNTAO", "セツ シュントウ"],
                         "jobTitle": "Independent Developer",
                         "knowsAbout": ["product design", "front-end development", "illustration"],
                         "email": "mailto:" + D["email"],
                         "address": {"@type": "PostalAddress", "addressLocality": "Tokyo", "addressCountry": "JP"},
                         "knowsLanguage": ["zh", "en", "ja"],
                         "alumniOf": ["Rikkyo University", "Virginia Tech"]}}

    work = "\n".join(
        f'    <li><a href="{E(w["url"])}" data-u="{E(w["url"])}">{E(w["name"])}</a><span class="kind">{E(L(w["kind"]))}</span><p>{E(L(w["line"]))}</p></li>'
        for w in D["work"])
    role = "\n".join(f"    <li>{E(L(r))}</li>" for r in D["role"])
    edu = "\n".join(
        f'    <li class="row"><span class="when">{E(L(x["when"]))}</span><span>{E(L(x["what"]))}</span></li>'
        for x in D["edu"])
    lng = "\n".join(f"    <li>{E(L(x))}</li>" for x in D["lang"])
    lab = {k: E(L(v)) for k, v in D["label"].items()}
    pf = D["portfolio"][lang]
    pfu = "https://p.rec.ooo/" + pf.lstrip("./")
    # 2026-12-11 主筆「應該寫清楚在找工作 ... 下方做個什麼東西讓人能直接給我發郵件」: 名字下一行寫在找工作; 頁尾 ✉️ = mailto(主旨 + 欄位先填), 📋 = 複製郵箱
    O = D["open"]
    from urllib.parse import quote
    hire_href = "mailto:" + D["email"] + "?subject=" + quote(L(O["subject"])) + "&body=" + quote(L(O["body"]))

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light">
<!-- 產物: tools/resume/build.py 從 tools/resume/data.json 寫出. 不要手改這一份. -->
{redirect}<title>{title}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="https://p.rec.ooo/resume/">
<link rel="alternate" hreflang="ja" href="https://p.rec.ooo/resume/ja/">
<link rel="alternate" hreflang="x-default" href="https://p.rec.ooo/resume/">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="profile">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📇</text></svg>">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
{other}
<main>
  <header>
    <h1>{E(L(D["name"]))}</h1>
    <p class="open">{E(L(O["line"]))}</p>
    <p class="contact"><span>{E(L(D["place"]))}</span><a href="mailto:{E(D["email"])}">{E(D["email"])}</a><a href="{pf}" data-u="{pfu}">{lab["pf"]}</a></p>
  </header>
  <section class="work">
    <h2>{lab["work"]}</h2>
    <ul>
{work}
    </ul>
  </section>
  <section>
    <h2>{lab["role"]}</h2>
    <ul>
{role}
    </ul>
  </section>
  <section>
    <h2>{lab["edu"]}</h2>
    <ul>
{edu}
    </ul>
  </section>
  <section>
    <h2>{lab["lang"]}</h2>
    <ul>
{lng}
    </ul>
  </section>
  <section class="hire">
    <h2>{E(L(O["head"]))}</h2>
    <p>{E(L(O["ask"]))}</p>
    <div class="chat"><div id="clog"></div><div id="copts"></div><div id="cbar"><input id="cin" aria-label="answer" autocomplete="off"><button type="button" id="csend" aria-label="{E(L(O["send"]))}">➤</button></div></div>
    <p>{E(L(O["or"]))}</p>
    <p class="acts"><a href="{E(hire_href)}">✉️ {E(D["email"])}</a><button type="button" id="cp" aria-label="copy email">📋</button><span class="ok" id="ok" hidden>{E(L(O["copied"]))}</span></p>
  </section>
</main>
<div class="dock"><button type="button" aria-label="print" onclick="print()">🖨️</button></div>
<script>
(function(){{ var T={json.dumps({k: L(O[k]) for k in ["q_co","q_role","a_role","q_mail","bad_mail","q_more","a_more","sending","sent","fail"]}, ensure_ascii=False)};
  var API="https://rec.ooo/api/pay?op=commission";
  if(/^(localhost|127\.0\.0\.1)$/.test(location.hostname)){{ var q=new URLSearchParams(location.search).get("api"); if(q) API=q; }}
  var $=function(i){{ return document.getElementById(i); }}, log=$("clog"), opts=$("copts"), inp=$("cin"), bar=$("cbar");
  var A={{kind:"求職", lang:"{lang}", from:"p.rec.ooo/resume"}}, step=0, busy=false;
  var Q=[["co",T.q_co],["role",T.q_role,T.a_role],["mail",T.q_mail],["more",T.q_more,T.a_more]];
  function say(t,c){{ var d=document.createElement("div"); d.className="m "+c; d.textContent=t; log.appendChild(d); log.scrollTop=log.scrollHeight; return d; }}
  function ask(){{ var q=Q[step]; say(q[1],"q"); opts.innerHTML="";
    if(q[2]){{ var b=document.createElement("button"); b.type="button"; b.textContent="➤ "+q[2];
      b.onclick=function(){{ answer(q[0]==="more"?"":q[2], q[2]); }}; opts.appendChild(b); }} }}
  function answer(v,shown){{ if(busy) return; var k=Q[step][0]; v=String(v).trim();
    if(!v && k!=="more") return;
    if(k==="mail" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)){{ say(v,"you"); say(T.bad_mail,"q"); inp.value=""; return; }}
    A[k]=v; say(shown||v,"you"); inp.value=""; step++; inp.focus();
    if(step<Q.length) ask(); else send(); }}
  function send(){{ busy=true; opts.innerHTML=""; bar.className="off"; var w=say(T.sending,"q");
    fetch(API,{{method:"POST", headers:{{"content-type":"application/json"}}, body:JSON.stringify(A)}})
      .then(function(r){{ return r.json().then(function(j){{ if(!r.ok||!j.ok) throw 0; w.textContent=T.sent.replace("{{mail}}",A.mail); }}); }})
      .catch(function(){{ w.textContent=T.fail; }}); }}
  $("csend").onclick=function(){{ answer(inp.value); }};
  inp.addEventListener("keydown",function(e){{ if(e.key==="Enter" && !e.isComposing){{ e.preventDefault(); answer(inp.value); }} }});
  ask(); }})();
document.getElementById("cp").onclick=function(){{ var ok=document.getElementById("ok");
  navigator.clipboard.writeText({json.dumps(D["email"])}).then(function(){{ ok.hidden=false; setTimeout(function(){{ ok.hidden=true; }},1500); }}); }};
</script>
<script src="/track.js" defer></script>
<script src="/rights.js" defer></script>
</body>
</html>
"""

out = ROOT / "resume"
(out / "ja").mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text(page("en"))
(out / "ja/index.html").write_text(page("ja"))
print("wrote resume/index.html, resume/ja/index.html")
