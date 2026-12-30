import{j as x}from"./react-vendor-NrB_b0s1.js";import{r as L}from"./server.browser-CwR0PqJD.js";import{aC as P,v as te,H as oe,J as ne,K as ae,aD as re,G as ie,Z as se,aE as le,aF as de,aG as j,aH as ce,aI as pe,aJ as me,aK as fe,aL as ue,aM as q,aN as D,aO as F,aP as he,aQ as be,y as ge,aR as xe,aS as ve,aT as ke,aU as ye,aV as H,aW as we,aX as $e,aY as je,aZ as ze,a_ as Me}from"./triage-view-hint-C4eBsY2d.js";import{a as U}from"./bridge-CEX5SJU9.js";import{m as Se}from"./session-export-BI6FGzYP.js";import{M as Ce,e as Te,h as Ee,g as Ae}from"./markdown-D3T3p6cD.js";import"./x-D3jckPkv.js";import"./external-link-K1_iS-R2.js";import"./preload-helper-CmsKOCeN.js";import"./highlight-DnAfsgBk.js";import"./katex-CRCoICo0.js";import"./share-ttl-CxbH6ldn.js";const T="https://mira.pro/r/share-page",Le="https://mira.pro/r/share-page-top",_e=`
:root,:root[data-theme=light]{--brand-mark-ink:#16181A;--brand-mark-accent:#2A58C0}
:root[data-theme=dark]{--brand-mark-ink:#F1EFEA;--brand-mark-accent:#7499F2}
.brandbar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px 24px;
  margin:56px 0 72px;padding:18px 22px;border:1px solid var(--rule);border-radius:14px;background:var(--elev)}
.bb-id{display:flex;align-items:center;gap:14px;min-width:0}
.bb-mark{width:34px;height:34px;flex-shrink:0}
/* The mark's strokes are drawn with var() in a stroke attribute; restate them as rules so a
   browser that does not resolve var() there still paints them in the theme's colours. */
.agicode-mark-ink{stroke:var(--brand-mark-ink)}
.agicode-mark-accent{stroke:var(--brand-mark-accent)}
.bb-lines{display:flex;flex-direction:column;line-height:1.4}
.bb-en{font-size:14px;font-weight:600;color:var(--ink)}
.bb-zh{font-size:12px;color:var(--ink-3)}
.bb-dl{display:inline-flex;flex-direction:column;align-items:center;padding:9px 20px;border-radius:999px;
  background:var(--ink);color:var(--paper);text-decoration:none;line-height:1.3;transition:background .15s}
.bb-dl:hover{background:var(--accent)}
.bb-dl:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.bb-dl .bb-en{font-size:13px;color:inherit}
.bb-dl .bb-zh{font-size:11px;color:inherit;opacity:.72}
@media (max-width:560px){.brandbar{flex-direction:column;text-align:center}.bb-id{flex-direction:column;gap:10px}}
.brandtop{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:16px;
  font-size:12px;line-height:20px;color:var(--ink-3)}
.brandtop+.masthead{padding-top:32px}
.bt-id{display:flex;align-items:center;gap:7px;min-width:0}
.bt-mark{width:14px;height:14px}
/* The closing bar's button, one size down */
.bt-dl{padding:3px 13px;border-radius:999px;background:var(--ink);color:var(--paper);font-weight:500;
  text-decoration:none;white-space:nowrap;transition:background .15s}
.bt-dl:hover{background:var(--accent)}
.bt-dl:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
@media print{.brandbar,.brandtop{display:none}}
`,E=L(x.jsx(P,{size:34,className:"bb-mark"})),Be=L(x.jsx(P,{size:14,className:"bt-mark"})),Ie=`<div class="brandtop" lang="en">
<span class="bt-id">${Be}<span>Made with AgiCode</span></span>
<a class="bt-dl" href="${Le}" target="_blank" rel="noopener noreferrer">Download</a>
</div>`;function O(e){return e?.startsWith("zh")?`<footer class="brandbar">
<div class="bb-id">${E}<div class="bb-lines"><span class="bb-en" lang="en">Powered by AgiCode</span><span class="bb-zh" lang="zh-CN">由 AgiCode 提供支持</span></div></div>
<a class="bb-dl" href="${T}" target="_blank" rel="noopener noreferrer"><span class="bb-en" lang="en">Download AgiCode</span><span class="bb-zh" lang="zh-CN">下载 AgiCode</span></a>
</footer>`:e==="ja"?`<footer class="brandbar">
<div class="bb-id">${E}<div class="bb-lines"><span class="bb-en" lang="en">Powered by AgiCode</span><span class="bb-zh" lang="ja">AgiCode で作成</span></div></div>
<a class="bb-dl" href="${T}" target="_blank" rel="noopener noreferrer"><span class="bb-en" lang="en">Download AgiCode</span><span class="bb-zh" lang="ja">AgiCode をダウンロード</span></a>
</footer>`:`<footer class="brandbar" lang="en">
<div class="bb-id">${E}<div class="bb-lines"><span class="bb-en">Powered by AgiCode</span></div></div>
<a class="bb-dl" href="${T}" target="_blank" rel="noopener noreferrer"><span class="bb-en">Download AgiCode</span></a>
</footer>`}O();const Ne=new Uint32Array([1116352408,1899447441,3049323471,3921009573,961987163,1508970993,2453635748,2870763221,3624381080,310598401,607225278,1426881987,1925078388,2162078206,2614888103,3248222580,3835390401,4022224774,264347078,604807628,770255983,1249150122,1555081692,1996064986,2554220882,2821834349,2952996808,3210313671,3336571891,3584528711,113926993,338241895,666307205,773529912,1294757372,1396182291,1695183700,1986661051,2177026350,2456956037,2730485921,2820302411,3259730800,3345764771,3516065817,3600352804,4094571909,275423344,430227734,506948616,659060556,883997877,958139571,1322822218,1537002063,1747873779,1955562222,2024104815,2227730452,2361852424,2428436474,2756734187,3204031479,3329325298]),v=(e,t)=>e>>>t|e<<32-t;function Re(e){const t=new TextEncoder().encode(e),o=new Uint8Array(t.length+9+63&-64);o.set(t),o[t.length]=128;const a=new DataView(o.buffer),r=t.length*8;a.setUint32(o.length-8,Math.floor(r/4294967296),!1),a.setUint32(o.length-4,r>>>0,!1);const n=new Uint32Array([1779033703,3144134277,1013904242,2773480762,1359893119,2600822924,528734635,1541459225]),l=new Uint32Array(64);for(let i=0;i<o.length;i+=64){for(let h=0;h<16;h++)l[h]=a.getUint32(i+h*4,!1);for(let h=16;h<64;h++){const y=l[h-15],w=l[h-2],M=v(y,7)^v(y,18)^y>>>3,C=v(w,17)^v(w,19)^w>>>10;l[h]=l[h-16]+M+l[h-7]+C>>>0}let p=n[0],d=n[1],u=n[2],b=n[3],g=n[4],k=n[5],z=n[6],S=n[7];for(let h=0;h<64;h++){const y=v(g,6)^v(g,11)^v(g,25),w=g&k^~g&z,M=S+y+w+Ne[h]+l[h]>>>0,C=v(p,2)^v(p,13)^v(p,22),Z=p&d^p&u^d&u,ee=C+Z>>>0;S=z,z=k,k=g,g=b+M>>>0,b=u,u=d,d=p,p=M+ee>>>0}n[0]=n[0]+p>>>0,n[1]=n[1]+d>>>0,n[2]=n[2]+u>>>0,n[3]=n[3]+b>>>0,n[4]=n[4]+g>>>0,n[5]=n[5]+k>>>0,n[6]=n[6]+z>>>0,n[7]=n[7]+S>>>0}const m=new Uint8Array(32),f=new DataView(m.buffer);for(let i=0;i<8;i++)f.setUint32(i*4,n[i],!1);let c="";for(const i of m)c+=String.fromCharCode(i);return btoa(c)}const B=e=>`'sha256-${Re(e)}'`;function Pe(e,t){const o=["'self'","file:","blob:"];return[["default-src","'none'"],["script-src",e.map(B).join(" ")],["style-src",t.map(B).join(" ")],["img-src",[...o,"data:"].join(" ")],["media-src",o.join(" ")],["frame-src",o.join(" ")],["font-src","'none'"],["connect-src","'none'"],["object-src","'none'"],["base-uri","'none'"],["form-action","'none'"]]}function qe(e,t){return Pe(e,t).map(([o,a])=>`${o} ${a}`).join("; ")}function De(e,t){return`<meta http-equiv="Content-Security-Policy" content="${qe(e,t)}" />`}function $t(e){return e==="image"||e==="video"||e==="audio"||e==="pdf"||e==="office"||e==="binary"}function G(e){return e.path||e.fileName||""}function jt(e){if(te(e))return{kind:"image"};if(oe(e))return{kind:"video"};if(ne(e))return{kind:"audio"};if(ae(e))return{kind:"pdf"};if(re(e))return{kind:"office"};if(ie(e))return{kind:"csv"};if(se(e))return{kind:"markdown"};const t=le(e);return t?{kind:"code",lang:t}:{kind:"text"}}function zt(e){const t=[],o=Se(e),a=r=>{const n=[];return r.taskId&&n.push(r.taskId),r.anchor&&r.anchor!==r.taskId&&n.push(r.anchor),n};for(const[r,n]of e.entries()){const l=de(n),m=a(n),f=o[r],c=f?.continues&&t.at(-1)?.snap===e[f.message.headIndex]?t.at(-1):void 0;if(c){c.rounds.push(n);for(const b of m)c.ids.includes(b)||c.ids.push(b);c.at=n.updatedAt??c.at,n.error&&(c.failed=!0,c.error=j(n.error));continue}if(!l)continue;const i=n.prompt??"";if(ce(n)||pe(i))continue;const{text:p,paths:d}=me(i),u=j(p);!u||fe(u)||t.push({n:t.length+1,taskId:l,snap:n,rounds:[n],ids:m.length?m:[l],question:p.trim(),paths:d,imageRefs:(n.images??[]).map(b=>b.ref),at:n.updatedAt??n.startedAt??null,failed:!!n.error,error:n.error?j(n.error):null})}return t}const I=new Set,Fe={"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"};function s(e){return e.replace(/[&<>"']/g,t=>Fe[t])}function Mt(e){return(e||"").trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu,"-").replace(/^-+|-+$/g,"").slice(0,60)||"conversation"}function St(e,t,o=72){const a=(e??"").trim();if(a)return a.length>o?`${a.slice(0,o).trimEnd()}…`:a;const r=(t??"").split(`
`).map(l=>l.trim()).find(l=>l)??"",n=j(r);return n?n.length>o?`${n.slice(0,o).trimEnd()}…`:n:""}const He="noindex,nofollow,noarchive,nosnippet";function Ue(e,t=200){const o=A(e.turns[0]?.question??"",120);let a="";for(let n=e.turns.length-1;n>=0;n--){const l=e.turns[n].rounds.map(m=>(m.text??"").trim()).filter(Boolean).at(-1)??"";if(l){a=A(l,120);break}}const r=[o,a].filter(Boolean).join("; ");return r.length>t?`${r.slice(0,t).trimEnd()}…`:r}function Ct(e,t){const o=(e||"file").split(/[\\/]/).pop()||"file",a=o.lastIndexOf("."),n=(a>0?o.slice(a+1):"").replace(/[^\p{L}\p{N}]/gu,"").slice(0,8).toLowerCase(),l=(a>0?o.slice(0,a):o).replace(/[^\p{L}\p{N}._-]+/gu,"-").replace(/^[-.]+|[-.]+$/g,"").slice(0,48)||"file";let m=n?`${l}.${n}`:l,f=1;for(;t.has(m.toLowerCase());)m=n?`${l}-${f}.${n}`:`${l}-${f}`,f++;return t.add(m.toLowerCase()),m}const Oe={h1:({children:e})=>x.jsx("h1",{children:e}),h2:({children:e})=>x.jsx("h2",{children:e}),h3:({children:e})=>x.jsx("h3",{children:e}),h4:({children:e})=>x.jsx("h4",{children:e}),a:({href:e,children:t})=>x.jsx("a",{href:typeof e=="string"?e:void 0,target:"_blank",rel:"noopener noreferrer",children:t}),pre:({children:e})=>x.jsx(x.Fragment,{children:e}),code:({className:e,children:t})=>{const o=String(t??"").replace(/\n$/,""),a=/language-([\w-]+)/.exec(e||"");if(!a&&!e&&!o.includes(`
`))return x.jsx("code",{className:"inline",children:o});const r=H(o,a?.[1]??"");return x.jsx("pre",{children:x.jsx("code",{className:"hljs",dangerouslySetInnerHTML:{__html:r?r.html:s(o)}})})}},Ge=(e,t)=>t==="src"&&ye(e)?e:Ae(e),Ke={singleTilde:!1};function K(e){return L(x.jsx(Ce,{remarkPlugins:[[Te,Ke],ge,Ee],components:Oe,urlTransform:Ge,children:e}))}function Ve(e,t){const o=t?H(e,t):null;return`<pre class="code"><code class="hljs">${o?o.html:s(e)}</code></pre>`}function Je(e,t){const{rows:o,truncated:a}=ze(e,Me(t),500);if(!o.length)return`<pre class="code">${s(e)}</pre>`;const[r,...n]=o,l=`<thead><tr>${r.map(c=>`<th>${s(c)}</th>`).join("")}</tr></thead>`,m=`<tbody>${n.map(c=>`<tr>${c.map(i=>`<td>${s(i)}</td>`).join("")}</tr>`).join("")}</tbody>`;return`<div class="table-wrap"><table class="data">${l}${m}</table></div>${a?'<div class="ex-note">first 500 rows shown</div>':""}`}const V=new Intl.DateTimeFormat("en-US",{year:"numeric",month:"long",day:"numeric",hour:"2-digit",minute:"2-digit",hour12:!1}),J=new Intl.DateTimeFormat("en-US",{month:"short",day:"numeric",hour:"2-digit",minute:"2-digit",hour12:!1});function Ye(e){const t=e.split(`
`);for(let o=t.length-1;o>=0;o--){const a=t[o].trim();if(a)return a}return""}function A(e,t=96){const o=j(e);return o.length>t?`${o.slice(0,t).trimEnd()}…`:o}function We(e){return`<span class="chip">${e.kind==="dir"?"▸":"▪"} ${s(e.name)}</span>`}function _(e,t,o,a){const r=a?.count?`<span class="fd-count">${s(a.count)}</span>`:"";return`<details class="fold ${a?.extraClass??""}"${a?.open?" open":""}><summary><span class="fd-kind">${s(e)}</span><span class="fd-preview">${t}</span>${r}</summary><div class="fd-body">${o}</div></details>`}function Y(e){return e.stat?` <span class="dstat"><span class="dadd">+${e.stat.added}</span> <span class="ddel">-${e.stat.removed}</span></span>`:""}function Qe(e,t){const o=t?.input??e.input??null,a=t?.result??e.result??null,r=e.status==="failed"?' <span class="failed-tag">failed</span>':"",n=o?we(e.name,o):null,l=o&&!n?$e(e.name,o):null,m=n?`<pre class="io in">${s(n.command)}</pre>`+(n.meta.length?`<div class="submeta">${s(n.meta.map(c=>`${c.label} ${c.value}`).join("  |  "))}</div>`:""):l?`<pre class="io in">${s(je(l))}</pre>`:o?`<pre class="io in">${s(o)}</pre>`:"",f=a?`<pre class="io out">${s(a)}</pre>`:"";return`<div class="call"><div class="call-sum">${s(e.summary||e.name)}${Y(e)}${r}</div>${m}${f}</div>`}function Xe(e,t){if(!e.length)return"";const o=e[e.length-1],a=e.length-1,r=e.map(n=>Qe(n,t.get(n.id))).join("");return _("Tools",s(o.summary||o.name)+Y(o),r,{count:a>0?`+${a}`:void 0,extraClass:"tools"})}function Ze(e){const{label:t,model:o}=xe(e,"Sub-agent"),a=(i,p)=>`<div class="subpart"><span class="sublabel">${i}</span>${p}</div>`,r=e.prompt?a("Brief",`<pre class="io in">${s(e.prompt)}</pre>`):"",n=e.tools.length?a("Trail",`<div class="subtools">${e.tools.map(i=>`<div class="subtool">${s(i.summary||i.name)}</div>`).join("")}</div>`):"",l=e.report?a("Result",`<pre class="io out">${s(e.report)}</pre>`):"",m=Math.max(e.tools.length,e.toolCount??0),f=[o,m&&`${m} calls`,e.totalTokens&&`${ve(e.totalTokens)} tok`,e.durationMs&&ke(e.durationMs)].filter(Boolean).join(" · "),c=e.kind?.trim()?`<div class="submeta">${s(t)}</div>`:"";return _("Sub-agent",s(e.description||t),r+n+l+c,{count:f||void 0,extraClass:"agent"})}function et(e){return`<a class="ex-open" href="${s(e)}" download target="_blank" rel="noopener">Open ↗</a>`}function tt(e,t){const o=s(e.fileName||e.path||"artifact");if(!t)return`<div class="ex-note">${s(e.path||e.fileName||"")}</div>`;const a=t.assetPath?s(t.assetPath):"";switch(t.kind){case"image":return a?`<img class="ex-img zoomable" src="${a}" alt="${o}" loading="lazy" />`:`<div class="ex-note">${s(t.note||"image unavailable")}</div>`;case"video":return a?`<video class="ex-media" src="${a}" controls preload="metadata"></video>`:`<div class="ex-note">${s(t.note||"video unavailable")}</div>`;case"audio":return a?`<audio class="ex-audio" src="${a}" controls preload="metadata"></audio>`:`<div class="ex-note">${s(t.note||"audio unavailable")}</div>`;case"pdf":return a?`<iframe class="ex-pdf" src="${a}" title="${o}" loading="lazy"></iframe>`:`<div class="ex-note">${s(t.note||"pdf unavailable")}</div>`;case"office":case"binary":return a?`<a class="ex-file" href="${a}" download target="_blank" rel="noopener"><span class="ex-file-ic">▤</span><span class="ex-file-name">${o}</span><span class="ex-file-hint">download</span></a>`:`<div class="ex-note">${s(t.note||e.path||e.fileName||"")}</div>`;case"markdown":return t.text!=null?`<div class="md">${K(t.text)}</div>`:`<div class="ex-note">${s(t.note||"")}</div>`;case"csv":return t.text!=null?Je(t.text,e.fileName||e.path||""):`<div class="ex-note">${s(t.note||"")}</div>`;case"code":case"text":return t.text!=null?Ve(t.text,t.lang):`<div class="ex-note">${s(t.note||"")}</div>`;default:return`<div class="ex-note">${s(t.note||"")}</div>`}}function N(e,t){const o=t.get(G(e)),a=s(e.fileName||e.path||"artifact"),r=e.caption?`<span class="ex-cap">${s(e.caption)}</span>`:"",n=o?.assetPath?et(o.assetPath):"";return`<figure class="exhibit${o?` ex-${o.kind}`:""}"><figcaption><span class="ex-label">Exhibit</span><span class="ex-name">${a}</span>${r}<span class="ex-sp"></span>${n}</figcaption><div class="ex-body">${tt(e,o)}</div></figure>`}function ot(e,t){const o=e.rounds.flatMap(a=>nt(a,t));if(e.failed&&e.error){const a=e.rounds.some(r=>r.text?.trim())?"⚠ ":"";o.push(`<div class="failed">${a}${s(e.error)}</div>`)}return o.join(`
`)||'<div class="empty">No response.</div>'}function nt(e,t){const o=e.text??"",a=e.reasoning??"",r=new Map((e.toolCalls??[]).map(i=>[i.id,i])),n=new Map((e.subAgents??[]).map(i=>[i.id,i])),l=q(e.subAgents??[]),{byCall:m,trailing:f}=D(e),c=[];for(const i of F(e))if(i.kind==="text"){const p=o.slice(i.from,i.to);p.trim()&&c.push(`<div class="md">${K(p)}</div>`)}else if(i.kind==="thinking"){const p=a.slice(i.from,i.to).trim();p&&c.push(_("Thinking",s(Ye(p)),`<div class="thinking-body">${s(p)}</div>`,{extraClass:"thinking"}))}else if(i.kind==="agents")for(const p of i.ids){const d=n.get(p);d&&c.push(Ze(d))}else if(i.kind==="tools"){const p=i.ids.map(u=>r.get(u)).filter(u=>!!u&&!l.has(u.id));p.length&&c.push(Xe(p,t.toolDetails));const d=i.ids.flatMap(u=>m.get(u)??[]);for(const u of d)c.push(N(u,t.artifacts))}for(const i of f)c.push(N(i,t.artifacts));return c}function at(e,t){const o=r=>`<span class="tok">${s(r)}</span>`,a=r=>he(r).map(n=>n.kind==="session"?o(n.byTitle?`@${n.id}`:`@session:${n.id}`):be(n.text).map(l=>l.kind==="text"?s(l.text):o(l.text)).join("")).join("");return ue(e,t?.skills??I,t?.commands??I).map(r=>r.kind==="text"?a(r.text):o(`/${r.name}`)).join("")}function rt(e,t){const o=e.at?`<time>${s(J.format(e.at))}</time>`:"",a=e.paths.length?`<div class="chips">${e.paths.map(We).join("")}</div>`:"",r=e.imageRefs.map(m=>t.images.get(m)).filter(m=>!!m).map(m=>`<img class="pasted zoomable" src="${s(m)}" alt="attached image" loading="lazy" />`).join(""),n=e.question?`<div class="prompt-body">${at(e.question,t.marks)}</div>`:"",l=String(e.n).padStart(2,"0");return`
  <section class="round" id="r${e.n}">
    <div class="round-head"><span class="round-num">${l}</span><span class="round-rule"></span>${o}</div>
    <div class="prompt">
      <div class="speaker">Prompt</div>
      ${n}
      ${a}
      ${r?`<div class="imgs">${r}</div>`:""}
    </div>
    <div class="response">
      <div class="speaker accent">${s(t.agentLabel)}</div>
      ${ot(e,t)}
    </div>
  </section>`}const W=`
*{box-sizing:border-box}
:root,:root[data-theme=light]{
  --paper:#faf9f6;--ink:#20201d;--ink-2:#47443f;--ink-3:#6d6960;--faint:#9c968b;
  --rule:#e7e3da;--rule-2:#f0ede6;--panel:#f3f0ea;--code-bg:#f4f1ea;--elev:#fffefb;
  --accent:#3f4c72;--link:#3f4c72;--err:#a3402f;--ok:#2f6b45;--shadow:0 1px 2px rgba(20,18,14,.05),0 12px 32px -18px rgba(20,18,14,.28);
  --hl-comment:#8a8577;--hl-key:#a3402f;--hl-str:#3f6b52;--hl-title:#5a4b8a;--hl-num:#3f4c72;--hl-meta:#9a5a1e;
}
:root[data-theme=dark]{
  --paper:#1a1917;--ink:#eceae3;--ink-2:#c2beb5;--ink-3:#938e84;--faint:#6f6a60;
  --rule:#2d2b26;--rule-2:#242320;--panel:#211f1c;--code-bg:#201e1b;--elev:#222019;
  --accent:#9aa6ce;--link:#a7b2d6;--err:#e79184;--ok:#8ecfa4;--shadow:0 1px 2px rgba(0,0,0,.3),0 16px 40px -20px rgba(0,0,0,.6);
  --hl-comment:#8b867a;--hl-key:#e79184;--hl-str:#9fce9c;--hl-title:#c8b6f2;--hl-num:#9aa6ce;--hl-meta:#e0a56a;
}
:root{--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,"Songti SC",ui-serif,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --mono:"SF Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;color-scheme:light dark}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink-2);font-family:var(--sans);
  font-size:15.5px;line-height:1.75;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
::selection{background:color-mix(in oklab,var(--accent) 24%,transparent)}
a{color:var(--link)}
/* Reading-progress bar (fills with scroll) + fixed accent hairline under it */
.progress{position:fixed;top:0;left:0;height:3px;width:0;background:var(--accent);z-index:70;transition:width .08s linear}
/* Sticky chrome: appears once the masthead scrolls away */
.chrome{position:fixed;top:0;left:0;right:0;z-index:60;display:flex;align-items:center;gap:12px;
  padding:9px clamp(16px,4vw,40px);background:color-mix(in oklab,var(--paper) 86%,transparent);
  backdrop-filter:saturate(1.4) blur(10px);-webkit-backdrop-filter:saturate(1.4) blur(10px);
  border-bottom:1px solid var(--rule);transform:translateY(-102%);transition:transform .22s ease;opacity:0}
.chrome.show{transform:none;opacity:1}
.chrome .ch-title{flex:1;min-width:0;font-family:var(--serif);font-size:15px;font-weight:600;color:var(--ink);
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rail{width:min(1000px,92vw);margin:0 auto;padding:0 clamp(24px,4vw,60px)}
@media (min-width:1600px){.rail{width:min(1120px,82vw)}}
.topbar{height:3px;background:var(--accent);opacity:.85}
/* Buttons (shared: chrome + controls) */
.btn{font-family:var(--mono);font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3);
  background:transparent;border:1px solid var(--rule);border-radius:999px;padding:6px 13px;cursor:pointer;transition:.15s;
  display:inline-flex;align-items:center;gap:6px;white-space:nowrap;line-height:1}
.btn:hover{color:var(--ink);border-color:var(--faint);background:var(--panel)}
.btn svg{width:13px;height:13px}
/* Masthead */
.masthead{padding:60px 0 30px;margin-bottom:8px;border-bottom:1px solid var(--rule)}
.eyebrow{font-family:var(--mono);font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:var(--accent);margin-bottom:20px}
.doc-title{font-family:var(--serif);font-weight:600;font-size:clamp(27px,4vw,40px);line-height:1.14;letter-spacing:-.015em;color:var(--ink);margin:0 0 26px;text-wrap:balance}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:18px 28px;margin:0}
.meta div{margin:0}
.meta dt{font-family:var(--mono);font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--faint);margin-bottom:4px}
.meta dd{margin:0;font-size:14px;color:var(--ink);font-variant-numeric:tabular-nums}
.controls{margin-top:26px;display:flex;gap:10px;flex-wrap:wrap}
/* Contents */
.contents{padding:26px 0 8px;border-bottom:1px solid var(--rule)}
.contents .eyebrow{color:var(--faint);margin-bottom:16px}
.contents ol{list-style:none;margin:0;padding:0}
.contents li{margin:0}
.contents a{display:flex;gap:16px;align-items:baseline;padding:7px 10px;margin:0 -10px;text-decoration:none;color:var(--ink-2);
  border-top:1px solid var(--rule-2);border-radius:6px;transition:background .12s,color .12s}
.contents li:first-child a{border-top:0}
.contents a:hover{color:var(--accent);background:var(--panel)}
.contents a.active{color:var(--accent);background:color-mix(in oklab,var(--accent) 9%,transparent)}
.contents a.active .c-num{color:var(--accent)}
.c-num{font-family:var(--mono);font-size:11px;color:var(--faint);flex-shrink:0;width:22px;font-variant-numeric:tabular-nums}
.c-q{flex:1;font-size:14px;line-height:1.5;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
/* Rounds */
main{padding-top:8px}
.round{padding:44px 0;border-bottom:1px solid var(--rule);scroll-margin-top:60px}
.round:last-of-type{border-bottom:0}
.round-head{display:flex;align-items:center;gap:16px;margin-bottom:22px}
.round-num{font-family:var(--serif);font-size:30px;font-weight:500;color:var(--faint);line-height:1;font-variant-numeric:tabular-nums}
.round-rule{flex:1;height:1px;background:var(--rule)}
.round-head time{font-family:var(--mono);font-size:11px;color:var(--faint);letter-spacing:.03em}
.speaker{font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-3);margin-bottom:12px}
.speaker.accent{color:var(--accent)}
.prompt{margin-bottom:30px}
.prompt-body{font-family:var(--serif);font-size:20px;line-height:1.5;color:var(--ink);white-space:pre-wrap;word-break:break-word;
  padding-left:20px;border-left:2px solid var(--accent)}
/* A marked token in the lede (see renderMarkedPrompt). ONE treatment for all four kinds: the
   app tells them apart with icons, and a printed page has none to spend — what a reader needs
   here is only "this names something outside the sentence". Sized in em so it tracks the serif
   lede it sits in, and tinted off --accent so it holds in both themes. */
.tok{font-family:var(--mono);font-size:.62em;white-space:nowrap;padding:.16em .45em;border-radius:5px;
  vertical-align:.09em;background:color-mix(in oklab,var(--accent) 12%,transparent);color:var(--accent)}
.chips{margin:14px 0 0 22px;display:flex;flex-wrap:wrap;gap:8px}
.chip{font-family:var(--mono);font-size:11px;color:var(--ink-3);background:var(--panel);border:1px solid var(--rule);border-radius:5px;padding:3px 9px}
.imgs{margin:14px 0 0 22px;display:flex;flex-wrap:wrap;gap:10px}
.imgs img.pasted{max-width:min(100%,380px);max-height:340px;border-radius:6px;border:1px solid var(--rule)}
img.zoomable{cursor:zoom-in}
/* Disclosures */
.fold{margin:14px 0}
.fold>summary{cursor:pointer;list-style:none;display:flex;align-items:baseline;gap:12px;padding:7px 0;
  border-top:1px solid var(--rule-2);border-bottom:1px solid var(--rule-2)}
.fold[open]>summary{border-bottom-color:transparent}
.fold>summary::-webkit-details-marker{display:none}
.fold>summary::before{content:"+";font-family:var(--mono);font-size:13px;color:var(--faint);flex-shrink:0;width:12px;line-height:1.4}
.fold[open]>summary::before{content:"–"}
.fd-kind{font-family:var(--mono);font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-3);flex-shrink:0;line-height:1.7}
.fold.thinking>summary .fd-kind{color:var(--accent)}
.fd-preview{flex:1;min-width:0;font-family:var(--mono);font-size:11.5px;color:var(--faint);
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.7}
.fd-count{flex-shrink:0;font-family:var(--mono);font-size:10.5px;color:var(--faint)}
.dstat{font-family:var(--mono);font-size:10.5px;font-variant-numeric:tabular-nums;white-space:nowrap}
.dadd{color:var(--ok)}.ddel{color:var(--err)}
.fd-body{margin:2px 0 6px;padding:10px 0 6px 16px;border-left:1px solid var(--rule)}
.thinking-body{white-space:pre-wrap;word-break:break-word;color:var(--ink-3);font-size:13.5px;line-height:1.7;font-style:italic}
.call{padding:8px 0}
.call+.call{border-top:1px dashed var(--rule-2)}
.call-sum{font-family:var(--mono);font-size:12px;color:var(--ink-2);margin-bottom:5px;word-break:break-word}
.failed-tag{color:var(--err);font-size:10px;text-transform:uppercase;letter-spacing:.1em;margin-left:6px}
.io{white-space:pre-wrap;word-break:break-word;font-family:var(--mono);font-size:11.5px;line-height:1.6;
  background:var(--code-bg);border:1px solid var(--rule-2);border-radius:6px;padding:8px 11px;margin:4px 0;max-height:440px;overflow:auto}
.io.in{color:var(--ink-3)}.io.out{color:var(--ink-2)}
.subtool{font-family:var(--mono);font-size:11.5px;line-height:1.7;color:var(--ink-3);padding-left:12px;position:relative}
.subtool::before{content:"·";position:absolute;left:0;color:var(--faint)}
.subpart+.subpart{margin-top:10px}
.sublabel{display:block;font-family:var(--mono);font-size:9.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--faint);margin-bottom:3px}
.submeta{margin-top:8px;font-family:var(--mono);font-size:10.5px;color:var(--faint);letter-spacing:.02em}
.failed{color:var(--err);font-size:14px;margin:10px 0;padding-left:14px;border-left:2px solid var(--err)}
.empty{color:var(--faint);font-style:italic}
/* Exhibits (delivered artifacts) */
.exhibit{margin:20px 0;border:1px solid var(--rule);border-radius:10px;overflow:hidden;background:var(--elev);box-shadow:var(--shadow)}
.exhibit>figcaption{display:flex;align-items:baseline;gap:10px;padding:9px 14px;background:var(--panel);border-bottom:1px solid var(--rule)}
.ex-label{font-family:var(--mono);font-size:9.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--faint);flex-shrink:0}
.ex-name{font-family:var(--mono);font-size:12px;color:var(--ink);font-weight:600;word-break:break-all}
.ex-cap{color:var(--ink-3);font-size:12.5px}
.ex-sp{flex:1}
.ex-open{font-family:var(--mono);font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3);text-decoration:none;
  border:1px solid var(--rule);border-radius:999px;padding:3px 9px;flex-shrink:0;transition:.15s}
.ex-open:hover{color:var(--accent);border-color:var(--accent)}
.ex-body{padding:16px}
.exhibit.ex-image>.ex-body,.exhibit.ex-video>.ex-body{padding:0;background:#0c0c0e}
.ex-img{max-width:100%;display:block;margin:0 auto}
.ex-media{width:100%;max-height:70vh;display:block;background:#000}
.ex-audio{width:100%}
.ex-pdf{width:100%;height:min(78vh,820px);border:0;display:block;background:var(--paper)}
.ex-file{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink);padding:6px 4px}
.ex-file-ic{font-size:22px;color:var(--faint)}
.ex-file-name{flex:1;font-family:var(--mono);font-size:13px;word-break:break-all}
.ex-file-hint{font-family:var(--mono);font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3);border:1px solid var(--rule);border-radius:999px;padding:4px 11px}
.ex-file:hover .ex-file-hint{color:var(--accent);border-color:var(--accent)}
.ex-note{font-family:var(--mono);font-size:11.5px;color:var(--faint)}
.ex-body>.md>:first-child,.ex-body>.code{margin-top:0}
.ex-body>.md>:last-child{margin-bottom:0}
.table-wrap{overflow-x:auto;border:1px solid var(--rule);border-radius:8px}
table.data{border-collapse:collapse;width:100%;font-size:12.5px;font-family:var(--mono)}
table.data th,table.data td{border-bottom:1px solid var(--rule-2);border-right:1px solid var(--rule-2);padding:6px 10px;text-align:left;white-space:nowrap}
table.data th{background:var(--panel);color:var(--ink);position:sticky;top:0;font-weight:600}
table.data tr:hover td{background:color-mix(in oklab,var(--accent) 6%,transparent)}
/* Prose */
.md{color:var(--ink-2);font-size:15.5px;line-height:1.78}
.md>:first-child{margin-top:0}.md>:last-child{margin-bottom:0}
.md+.md{margin-top:.75em}
.md h1,.md h2,.md h3,.md h4{font-family:var(--serif);color:var(--ink);font-weight:600;line-height:1.25;letter-spacing:-.01em}
.md h1{font-size:24px;margin:1.4em 0 .5em}.md h2{font-size:20px;margin:1.4em 0 .5em}
.md h3{font-size:17px;margin:1.3em 0 .4em}.md h4{font-size:15px;margin:1.2em 0 .4em}
.md p{margin:.75em 0}
.md ul,.md ol{margin:.75em 0;padding-left:1.5em}
.md li{margin:.3em 0}
.md a{color:var(--link);text-decoration:none;border-bottom:1px solid color-mix(in oklab,var(--link) 35%,transparent)}
.md a:hover{border-bottom-color:var(--link)}
.md blockquote{margin:1em 0;padding:.3em 0 .3em 1.1em;border-left:2px solid var(--rule);color:var(--ink-3);font-style:italic}
.md hr{border:0;border-top:1px solid var(--rule);margin:1.8em 0}
.md code.inline{font-family:var(--mono);font-size:.86em;background:var(--code-bg);border:1px solid var(--rule);border-radius:4px;padding:1px 5px}
.md pre,pre.code{position:relative;background:var(--code-bg);border:1px solid var(--rule);border-radius:8px;padding:14px 16px;overflow-x:auto;margin:1.1em 0}
.md pre code,pre.code code{font-family:var(--mono);font-size:12.5px;line-height:1.65;background:none;border:0;padding:0}
.md table{border-collapse:collapse;width:100%;margin:1.1em 0;font-size:13.5px;display:block;overflow-x:auto}
.md th,.md td{border:1px solid var(--rule);padding:7px 12px;text-align:left}
.md th{background:var(--panel);font-weight:600;color:var(--ink)}
.md img{max-width:100%;border-radius:6px}
/* Copy-code button (injected by JS onto <pre> blocks) */
.copy-btn{position:absolute;top:7px;right:7px;font-family:var(--mono);font-size:9.5px;letter-spacing:.08em;text-transform:uppercase;
  color:var(--ink-3);background:var(--paper);border:1px solid var(--rule);border-radius:6px;padding:3px 8px;cursor:pointer;opacity:0;transition:.14s}
pre:hover .copy-btn{opacity:1}
.copy-btn:hover{color:var(--accent);border-color:var(--accent)}
.copy-btn.done{color:var(--hl-str);border-color:var(--hl-str)}
/* Lightbox (injected by JS) */
.lightbox{position:fixed;inset:0;z-index:90;display:flex;align-items:center;justify-content:center;padding:32px;
  background:rgba(8,8,10,.82);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);cursor:zoom-out;
  opacity:0;transition:opacity .16s}
.lightbox.show{opacity:1}
.lightbox img{max-width:100%;max-height:100%;border-radius:6px;box-shadow:0 24px 80px -12px rgba(0,0,0,.6)}
/* Brand bar (export-brand.tsx) */
${_e}
/* hljs — driven by the theme's --hl-* tokens (light + dark in one place) */
.hljs-comment,.hljs-quote{color:var(--hl-comment);font-style:italic}
.hljs-keyword,.hljs-selector-tag,.hljs-type,.hljs-tag{color:var(--hl-key)}
.hljs-string,.hljs-doctag,.hljs-regexp,.hljs-meta .hljs-string{color:var(--hl-str)}
.hljs-title,.hljs-section,.hljs-name,.hljs-selector-id,.hljs-selector-class{color:var(--hl-title)}
.hljs-literal,.hljs-number,.hljs-built_in,.hljs-attr,.hljs-attribute,.hljs-variable,.hljs-template-variable{color:var(--hl-num)}
.hljs-symbol,.hljs-bullet,.hljs-meta,.hljs-link{color:var(--hl-meta)}
.hljs-emphasis{font-style:italic}.hljs-strong{font-weight:600}
.hljs-addition{color:var(--hl-str);background:color-mix(in oklab,var(--hl-str) 12%,transparent)}
.hljs-deletion{color:var(--hl-key);background:color-mix(in oklab,var(--hl-key) 12%,transparent)}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
@media print{
  .chrome,.progress,.controls,.copy-btn{display:none}
  .round,.exhibit,.fold{break-inside:avoid}
  details.fold[open]>.fd-body{display:block}
  .ex-pdf{height:520px}
  body{font-size:11pt}
}
`,Q=`(function(){try{var k="agicode-export-theme";var s=localStorage.getItem(k);
document.documentElement.dataset.theme=s||(matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");}catch(e){document.documentElement.dataset.theme="light";}})();`,X=`(function(){
  var root=document.documentElement;
  // Theme toggle (persisted).
  function paintThemeBtns(){var d=root.dataset.theme==="dark";document.querySelectorAll("[data-theme-toggle]").forEach(function(b){b.setAttribute("aria-pressed",d);var l=b.querySelector(".tt-label");if(l)l.textContent=d?"Light":"Dark";});}
  document.addEventListener("click",function(e){
    var t=e.target.closest("[data-theme-toggle]");if(!t)return;
    var next=root.dataset.theme==="dark"?"light":"dark";root.dataset.theme=next;
    try{localStorage.setItem("agicode-export-theme",next);}catch(_){}paintThemeBtns();
  });
  paintThemeBtns();
  // Expand / collapse all disclosures.
  document.addEventListener("click",function(e){
    var a=e.target.closest("[data-fold-all]");if(!a)return;
    var open=a.getAttribute("data-fold-all")==="open";
    document.querySelectorAll("details.fold").forEach(function(d){d.open=open;});
  });
  // Image lightbox: click any .zoomable to enlarge; click / Esc to close.
  var box=null;
  function closeBox(){if(box){box.classList.remove("show");var b=box;setTimeout(function(){if(b&&b.parentNode)b.parentNode.removeChild(b);},180);box=null;}}
  document.addEventListener("click",function(e){
    var img=e.target.closest("img.zoomable");if(!img)return;
    closeBox();box=document.createElement("div");box.className="lightbox";
    var big=document.createElement("img");big.src=img.currentSrc||img.src;big.alt=img.alt||"";
    box.appendChild(big);box.addEventListener("click",closeBox);document.body.appendChild(box);
    requestAnimationFrame(function(){if(box)box.classList.add("show");});
  });
  document.addEventListener("keydown",function(e){if(e.key==="Escape")closeBox();});
  // Copy buttons on code blocks.
  document.querySelectorAll("pre").forEach(function(pre){
    var code=pre.querySelector("code");if(!code)return;
    var b=document.createElement("button");b.className="copy-btn";b.type="button";b.textContent="Copy";
    b.addEventListener("click",function(){
      var txt=code.innerText;
      var ok=function(){b.textContent="Copied";b.classList.add("done");setTimeout(function(){b.textContent="Copy";b.classList.remove("done");},1400);};
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(ok,function(){});}
      else{try{var ta=document.createElement("textarea");ta.value=txt;document.body.appendChild(ta);ta.select();document.execCommand("copy");document.body.removeChild(ta);ok();}catch(_){}}
    });
    pre.appendChild(b);
  });
  // Reading-progress bar + sticky chrome reveal.
  var bar=document.querySelector(".progress"),chrome=document.querySelector(".chrome"),mast=document.querySelector(".masthead");
  function onScroll(){
    var h=document.documentElement,max=h.scrollHeight-h.clientHeight;
    if(bar)bar.style.width=(max>0?(h.scrollTop/max*100):0)+"%";
    if(chrome&&mast){var past=h.scrollTop>(mast.offsetTop+mast.offsetHeight-56);chrome.classList.toggle("show",past);}
  }
  window.addEventListener("scroll",onScroll,{passive:true});window.addEventListener("resize",onScroll);onScroll();
  // Scroll-spy: highlight the contents entry for the round in view.
  var links={};document.querySelectorAll(".contents a").forEach(function(a){var id=a.getAttribute("href").slice(1);links[id]=a;});
  if("IntersectionObserver" in window && Object.keys(links).length){
    var seen=new Map();
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(en){seen.set(en.target.id,en.intersectionRatio);});
      var best=null,bestR=0;seen.forEach(function(r,id){if(r>bestR){bestR=r;best=id;}});
      Object.keys(links).forEach(function(id){links[id].classList.toggle("active",id===best);});
    },{rootMargin:"-45% 0px -45% 0px",threshold:[0,.25,.5,1]});
    document.querySelectorAll("main .round").forEach(function(s){io.observe(s);});
  }
})();`,it='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',st=De([Q,X],[W]);function Tt(e){const t=(e.title||"Conversation").trim(),o=[["Assistant",e.agentLabel],...e.modelLabel?[["Model",e.modelLabel]]:[],["Rounds",String(e.turns.length)],["Exported",V.format(e.exportedAt)]].map(([f,c])=>`<div><dt>${s(f)}</dt><dd>${s(c)}</dd></div>`).join(""),a=e.turns.length>1?`<nav class="contents"><div class="eyebrow">Contents</div><ol>${e.turns.map(f=>`<li><a href="#r${f.n}"><span class="c-num">${String(f.n).padStart(2,"0")}</span><span class="c-q">${s(A(f.question)||"—")}</span></a></li>`).join("")}</ol></nav>`:"",r=e.turns.map(f=>rt(f,e)).join(`
`),n=`<button class="btn" data-theme-toggle type="button" aria-pressed="false">${it}<span class="tt-label">Dark</span></button>`,l=Ue(e),m=[`<meta name="robots" content="${He}" />`,l?`<meta name="description" content="${s(l)}" />`:"",`<meta property="og:title" content="${s(t)}" />`,l?`<meta property="og:description" content="${s(l)}" />`:"",'<meta property="og:site_name" content="AgiCode" />','<meta property="og:type" content="article" />',`<meta name="agicode:agent" content="${s(e.agentLabel)}" />`,...e.modelLabel?[`<meta name="agicode:model" content="${s(e.modelLabel)}" />`]:[],`<meta name="agicode:rounds" content="${e.turns.length}" />`,`<meta name="agicode:exported-at" content="${new Date(e.exportedAt).toISOString()}" />`].filter(Boolean).join(`
`);return`<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8" />
${st}
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="generator" content="AgiCode" />
<title>${s(t)}</title>
${m}
<style>${W}</style>
<script>${Q}<\/script>
</head>
<body>
<div class="progress"></div>
<div class="chrome"><span class="ch-title">${s(t)}</span>${n}<button class="btn" data-fold-all="open" type="button">Expand</button><button class="btn" data-fold-all="closed" type="button">Collapse</button></div>
<div class="topbar"></div>
<div class="page"><div class="rail">
${Ie}
<header class="masthead">
<div class="eyebrow">Conversation Transcript</div>
<h1 class="doc-title">${s(t)}</h1>
<dl class="meta">${o}</dl>
<div class="controls">${n}<button class="btn" data-fold-all="open" type="button">Expand all</button><button class="btn" data-fold-all="closed" type="button">Collapse all</button></div>
</header>
${a}
<main>${r}</main>
${O(e.locale)}
</div></div>
<script>${X}<\/script>
</body>
</html>`}function lt(e){let t=0,o=0;for(const a of e)a==="`"?(o++,o>t&&(t=o)):o=0;return"`".repeat(Math.max(3,t+1))}function $(e,t=""){const o=lt(e);return`${o}${t}
${e}
${o}`}function R(e,t){const o=t.artifacts.get(G(e)),a=e.fileName||e.path||"artifact",r=e.caption?U(e.caption,t.locale):"";if(!o)return`- \`${a}\`${r}`;if(o.kind==="image"&&o.assetPath)return`![${e.caption||a}](${o.assetPath})`;if(o.assetPath)return`- [${a}](${o.assetPath})${r}`;if(o.text!=null){const n=o.kind==="markdown"?"markdown":o.kind==="csv"?"csv":o.lang||"";return`**${a}**${r}

${$(o.text,n)}`}return`- \`${a}\`${r}${o.note?` (${o.note})`:""}`}function dt(e,t){const o=e.rounds.flatMap(a=>ct(a,t));return e.failed&&e.error&&o.push(`> ⚠ ${e.error}`),o.join(`

`)||"_No response._"}function ct(e,t){const o=e.text??"",a=e.reasoning??"",r=new Map((e.toolCalls??[]).map(i=>[i.id,i])),n=new Map((e.subAgents??[]).map(i=>[i.id,i])),l=q(e.subAgents??[]),{byCall:m,trailing:f}=D(e),c=[];for(const i of F(e))if(i.kind==="text"){const p=o.slice(i.from,i.to).trim();p&&c.push(p)}else if(i.kind==="thinking"){const p=a.slice(i.from,i.to).trim();p&&c.push(`> **Thinking**
>
${p.split(`
`).map(d=>`> ${d}`).join(`
`)}`)}else if(i.kind==="agents")for(const p of i.ids){const d=n.get(p);if(!d)continue;const u=[`#### Sub-agent — ${d.description||d.kind||"sub-agent"}`];d.prompt&&u.push(`_Prompt:_

${$(d.prompt)}`),d.tools.length&&u.push(d.tools.map(g=>`- ${g.summary||g.name}`).join(`
`)),d.report&&u.push(`_Report:_

${$(d.report)}`);const b=[d.model,d.durationMs?`${Math.round(d.durationMs/1e3)}s`:"",d.totalTokens?`${d.totalTokens} tok`:""].filter(Boolean);b.length&&u.push(`_${b.join(" | ")}_`),c.push(u.join(`

`))}else if(i.kind==="tools"){for(const p of i.ids){const d=r.get(p);if(!d||l.has(d.id))continue;const u=t.toolDetails.get(p),b=u?.input??d.input??null,g=u?.result??d.result??null,k=[`#### Tool — ${d.summary||d.name}${d.status==="failed"?" (failed)":""}`];b&&k.push(`_Input:_

${$(b)}`),g&&k.push(`_Result:_

${$(g)}`),c.push(k.join(`

`))}for(const p of i.ids)for(const d of m.get(p)??[])c.push(R(d,t))}for(const i of f)c.push(R(i,t));return c}function Et(e){const t=[`# ${(e.title||"Conversation").trim()}`,""],o=[`- **Assistant:** ${e.agentLabel}`];e.modelLabel&&o.push(`- **Model:** ${e.modelLabel}`),o.push(`- **Rounds:** ${e.turns.length}`,`- **Exported:** ${V.format(e.exportedAt)}`);const a=[t.join(`
`),o.join(`
`)];for(const r of e.turns){const n=r.at?U(J.format(r.at),e.locale):"";a.push("---",`## ${String(r.n).padStart(2,"0")}${n}`);const l=["### Prompt"];r.question&&l.push(r.question),r.paths.length&&l.push(r.paths.map(m=>`- ${m.kind==="dir"?"📁":"📄"} \`${m.name}\``).join(`
`));for(const m of r.imageRefs){const f=e.images.get(m);f&&l.push(`![attached image](${f})`)}a.push(l.join(`

`)),a.push([`### ${e.agentLabel}`,dt(r,e)].join(`

`))}return`${a.join(`

`)}
`}export{G as artifactKey,jt as classifyExportAsset,zt as collectExportTurns,$t as isReferencedKind,Tt as renderConversationHtml,Et as renderConversationMarkdown,St as shortTitle,Mt as slugifyTitle,Ct as uniqueAssetName};
