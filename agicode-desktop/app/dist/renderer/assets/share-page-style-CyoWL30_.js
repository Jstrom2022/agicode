const e=`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z'/%3E%3Cpath d='M14 2v5h6'/%3E%3C/svg%3E")`,a=`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M2 12h20M12 2a15 15 0 0 1 4 10 15 15 0 0 1-4 10 15 15 0 0 1-4-10 15 15 0 0 1 4-10z'/%3E%3C/svg%3E")`,i=`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M7 17 17 7M8 7h9v9'/%3E%3C/svg%3E")`,r=`.lock{max-width:360px;margin:18vh auto 0;padding:0 24px;text-align:center}.lock h1{font-size:22px;margin-bottom:8px}.lock p{color:var(--fg2);font-size:14px;line-height:22px;text-wrap:balance}
.lock~footer{text-align:center;margin-top:28px}
.lock input{width:100%;font:inherit;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);margin:12px 0}
.lock button{width:100%;font:inherit;padding:10px;border:0;border-radius:8px;background:var(--accent);color:#fff;cursor:pointer}.lock .err{color:#e5484d;min-height:20px}`,o=`
:root{--mk-file:${e};--mk-web:${a};--mk-out:${i}}
:root{color-scheme:light dark;--fg:#1f2329;--fg2:#4b5058;--fg3:#8f959e;--cap:#646a73;--bg:#fff;--line:#dee0e3;--wash:#f5f6f7;--head:#f2f3f5;--accent:#1456f0;--bar:#bbbfc4}
@media (prefers-color-scheme:dark){:root{--fg:#ebebeb;--fg2:#c4c4c4;--fg3:#8a8a8a;--cap:#a6a6a6;--bg:#1b1b1b;--line:#3d3d3d;--wash:#262626;--head:#292929;--accent:#4c88ff;--bar:#5f5f5f}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;background:var(--bg);color:var(--fg);font:16px/26px -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:820px;margin:0 auto;padding:48px 32px 32px;overflow-wrap:break-word}
h1,h2,h3,h4,h5,h6{font-weight:600;line-height:1.4;margin:22px 0 8px;scroll-margin-top:72px}
h1{font-size:26px;margin-top:26px}h2{font-size:22px}h3{font-size:20px;margin-top:20px}h4{font-size:18px;margin-top:18px}h5,h6{font-size:16px;margin-top:16px}
main>h1:first-child{font-size:34px;line-height:1.45;margin:0 0 22px}
p,ul,ol,blockquote{margin:8px 0}ul,ol{padding-left:24px}li{margin:6px 0}li>p{margin:0}li>ul,li>ol{margin:6px 0 0}li::marker{color:var(--accent)}
li.task-list-item{list-style:none;position:relative}li.task-list-item>input{position:absolute;left:-22px;top:6px;margin:0;accent-color:var(--accent)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
ins,u{text-decoration:underline;text-underline-offset:2px}
[align=center i]{text-align:center}[align=right i]{text-align:right}[align=left i]{text-align:left}[align=justify i]{text-align:justify}
blockquote{position:relative;padding-left:12px;color:var(--cap)}blockquote::before{content:"";position:absolute;left:0;top:3px;bottom:3px;width:2px;border-radius:1px;background:var(--bar)}
hr{height:1px;border:0;background:var(--line);margin:20px 0}
code{font:.875em/1.6 Menlo,Monaco,Consolas,ui-monospace,monospace;background:var(--wash);border-radius:4px;padding:1px 4px;margin:0 2px}pre{background:var(--wash);border-radius:8px;padding:16px 20px;overflow:auto;margin:16px 0}pre code{background:none;padding:0;margin:0;font-size:14px;line-height:22px}
math{font-size:1.1em}math[display=block]{margin:12px 0;overflow-x:auto;overflow-y:hidden}
img,video{max-width:100%;border-radius:6px}.inl{max-height:360px;border-radius:4px}td .inl{display:block;width:100%;max-width:320px;height:auto;object-fit:contain;object-position:left top;margin:2px 0}figure{margin:16px 0}figure>img,figure>video{display:block}figcaption{color:var(--fg3);font-size:13px;line-height:20px;margin-top:6px}audio{width:100%}
iframe.pdf{width:100%;height:640px;border:1px solid var(--line);border-radius:8px}
.tbl{overflow:auto;margin:16px 0;-webkit-overflow-scrolling:touch}table{border-collapse:collapse;width:100%;font-size:14px;line-height:23px}th,td{border:1px solid var(--line);padding:8px;text-align:left;vertical-align:top;min-width:48px}th{background:var(--head);font-weight:500}
.cols{display:grid;gap:24px;margin:16px 0;align-items:start}.col{min-width:0}.col>:first-child{margin-top:0}.col>:last-child{margin-bottom:0}.col>p:has(>a.file:only-child){margin:0}
.meta{color:var(--fg3);font-size:13px}.ref{color:var(--fg);border-bottom:1px solid var(--line)}.missing{color:var(--fg3)}
a.file{display:flex;align-items:center;gap:10px;max-width:100%;border:1px solid var(--line);border-radius:8px;padding:12px 14px;color:var(--fg);text-decoration:none;font-weight:500;line-height:22px}a.file:hover{background:var(--wash);text-decoration:none}
a.file::before,a.file.is-web::after,.doc-card::before{content:"";flex-shrink:0;width:20px;height:20px;background:var(--fg3);-webkit-mask:var(--mk-file) center/contain no-repeat;mask:var(--mk-file) center/contain no-repeat}
a.file.is-web::before{background:var(--accent);-webkit-mask-image:var(--mk-web);mask-image:var(--mk-web)}
a.file.is-web::after{width:16px;height:16px;margin-left:auto;-webkit-mask-image:var(--mk-out);mask-image:var(--mk-out)}
.doc-card{display:flex;flex-direction:column;gap:2px;margin:12px 0;border:1px solid var(--line);border-radius:8px;padding:12px 14px 12px 44px;position:relative}
.doc-card::before{position:absolute;left:14px;top:13px;background:var(--accent)}
.doc-card-t{font-weight:500;line-height:22px}.doc-card-s{color:var(--fg3);font-size:13px;line-height:20px}
footer{max-width:820px;margin:0 auto;padding:16px 32px 48px;color:var(--fg3);font-size:12px;line-height:18px}
@media (max-width:640px){main{padding:28px 20px 24px}main>h1:first-child{font-size:28px;margin-bottom:16px}.cols{grid-template-columns:minmax(0,1fr)!important;gap:8px}footer{padding:12px 20px 40px}}
${r}
`,t=`
:root{color-scheme:light dark;--fg:#1f2329;--fg2:#4b5058;--fg3:#8f959e;--cap:#646a73;--bg:#fff;--line:#dee0e3;--wash:#f5f6f7;--head:#f2f3f5;--accent:#1456f0;--bar:#bbbfc4}
@media (prefers-color-scheme:dark){:root{--fg:#ebebeb;--fg2:#c4c4c4;--fg3:#8a8a8a;--cap:#a6a6a6;--bg:#1b1b1b;--line:#3d3d3d;--wash:#262626;--head:#292929;--accent:#4c88ff;--bar:#5f5f5f}}
body{margin:0;font:16px/26px -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI","Helvetica Neue",Arial,sans-serif}
.lock h1{font-weight:600;line-height:1.4;margin:0 0 8px}.lock p{margin:0}
${r}
`,n=`
:root{--mk-file:${e};--mk-web:${a};--mk-out:${i}}
html,body{background:var(--mx-panel,var(--surface-0,var(--bg)))}body{margin:0;color:var(--th-fg,var(--fg))}
.sd-share-bar{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:8px;height:52px;padding:0 12px 0 20px;background:var(--mx-panel,var(--surface-0,var(--bg)));border-bottom:1px solid transparent;transition:border-color .2s}
.sd-share-bar.is-scrolled{border-bottom-color:var(--edge-subtle,var(--line))}
.sd-share-bar-title{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-size:14px;font-weight:500;line-height:20px;color:var(--th-fg,var(--fg));opacity:0;transition:opacity .2s}.sd-share-bar.show-title .sd-share-bar-title{opacity:1}
.sd-share-bar-acts{display:flex;flex-shrink:0;align-items:center;gap:4px}
.sd-share-bar [data-rd].is-on,html[data-comments-open] .sd-share-bar [data-rd=comments]{background:var(--layer-hover,var(--wash));color:var(--th-fg,var(--fg))}
.sd-share-btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:32px;min-width:32px;padding:0 8px;border:0;border-radius:8px;background:none;color:var(--fg2);font:inherit;font-size:13px;cursor:pointer}.sd-share-btn:hover{background:var(--wash);color:var(--fg)}.sd-share-btn svg{width:16px;height:16px;flex-shrink:0}
.sd-share-main{box-sizing:border-box;max-width:900px;margin:0 auto;padding:40px 40px 32px}.sd-share-main .doc-prose{padding-bottom:0}.sd-share-main.is-table{max-width:1180px}.sd-share-main.is-table .sd-doc-head{max-width:none;margin:0;padding:0 12px 10px}
body>footer{max-width:900px;margin:0 auto;padding:8px 40px 48px;color:var(--th-fg-5,var(--fg3));font-size:12px;line-height:18px}
.sd-share-file{display:flex;align-items:center;gap:10px;max-width:100%;box-sizing:border-box;border:1px solid var(--edge-subtle,var(--line));border-radius:8px;padding:12px 14px;color:var(--th-fg,var(--fg));font-size:14px;font-weight:500;line-height:22px;text-decoration:none}.sd-share-file:hover{background:var(--layer-hover,var(--wash))}
.sd-share-file::before{content:"";flex-shrink:0;width:20px;height:20px;background:var(--th-fg-4,var(--fg3));-webkit-mask:var(--mk-file) center/contain no-repeat;mask:var(--mk-file) center/contain no-repeat}
.sd-share-file.is-web::before{background:var(--th-primary,var(--accent));-webkit-mask-image:var(--mk-web);mask-image:var(--mk-web)}
.sd-share-file.is-web::after{content:"";flex-shrink:0;width:16px;height:16px;margin-left:auto;background:var(--th-fg-4,var(--fg3));-webkit-mask:var(--mk-out) center/contain no-repeat;mask:var(--mk-out) center/contain no-repeat}
.sd-share-file-name{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sd-share-pdf{display:block;width:100%;min-height:320px;border:0;border-radius:8px;background:var(--surface-1,var(--wash))}.sd-share-audio{display:block;width:100%}.sd-share-missing{color:var(--th-fg-4,var(--fg3));font-size:13px}
.sd-outline[hidden],.sd-outline [hidden]{display:none!important}.sd-outline.is-dock{position:fixed;top:76px;z-index:10;max-height:calc(100vh - 100px)}.sd-outline.is-float{position:fixed;z-index:30;max-height:min(60vh,480px)}
html.rd-presenting,html.rd-presenting body{overflow:hidden}html.rd-presenting .sd-outline,html.rd-presenting agicode-comments{display:none!important}
@media (max-width:640px){.sd-share-bar{padding:0 8px 0 16px}.sd-share-main{padding:24px 20px}body>footer{padding:8px 20px 40px}.sd-share-bar [data-rd] .sd-share-label{display:none}.sd-share-bar-acts [data-rd]{gap:0;min-width:32px;padding:0 6px;font-size:0}}
a.sd-share-btn{text-decoration:none}a.sd-share-btn:hover{text-decoration:none}
.sd-file-note{margin:-12px 0 20px;color:var(--th-fg-4,var(--fg3));font-size:13px;line-height:20px}
.sd-deck{display:flex;flex-direction:column;gap:20px;margin:8px 0 24px}.sd-slide{margin:0}.sd-slide>div{border:1px solid var(--edge-subtle,var(--line));border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.sd-slide>figcaption{margin-top:6px;text-align:center;color:var(--th-fg-4,var(--fg3));font-size:12px;line-height:18px}
.sd-present.is-slides .sd-deck{margin:0}.sd-present.is-slides .sd-slide{width:min(85vw,calc((100vh - 170px) * var(--ar,1.7778)));margin:0 auto}.sd-present.is-slides .sd-slide>figcaption{display:none}
.sd-sheet-pick{position:absolute;opacity:0;pointer-events:none}.sd-sheet-pane{display:none}label.sd-sheet-tab{display:block;line-height:26px;cursor:pointer}.sd-sheet{margin:8px 0 24px}.sd-sheet-table{width:auto}.sd-sheet-table th,.sd-sheet-table td{min-width:0;border-top:0;border-left:0;vertical-align:middle}.sd-sheet-table th{background:none}
.sd-source code{white-space:pre-wrap;word-break:break-word}.sd-file-doc img{max-width:100%;height:auto}.sd-file-doc.is-pages{overflow-x:auto;border-radius:10px;background:var(--surface-1,var(--wash))}.sd-file-doc.is-pages img{height:initial}
@media print{.sd-share-bar,.sd-outline,agicode-comments{display:none!important}}
`;export{t as L,n as R,o as S};
