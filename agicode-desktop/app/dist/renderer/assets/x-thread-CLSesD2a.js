const l=280;function f(c){let e=0;const o=c.replace(/https?:\/\/[^\s]+/g,()=>(e+=23,""));for(const n of o){const t=n.codePointAt(0);e+=t<=4351||t>=8192&&t<=8205||t>=8208&&t<=8223||t>=8242&&t<=8247?1:2}return e}const a=273;function p(c,e){if(f(c)<=e)return[c];const o=[];let n="";const t=i=>{if(f(n+i)<=e){n+=i;return}if(n&&o.push(n.trim()),n="",f(i)<=e){n=i;return}const s=i.split(/(?<=[，,、：:])/);if(s.length>1){s.forEach(t);return}let r="";for(const h of i)f(r+h)>e&&(o.push(r),r=""),r+=h;n=r};return c.split(/(?<=[。！？!?；;…])/).forEach(t),n.trim()&&o.push(n.trim()),o}function u(c,e=""){const o=a,n=[];let t=e?[{text:e,heading:!1}]:[];const i=()=>{const s=t.length>1&&t[t.length-1].heading?t.pop():null;t.length&&n.push(t.map(r=>r.text).join(`

`)),t=s?[s]:[]};for(const s of c)t.length&&f([...t,s].map(r=>r.text).join(`

`))>o&&i(),t.push(s);return t.length&&n.push(t.map(s=>s.text).join(`

`)),n.length>1?n.map((s,r)=>`${s}

${r+1}/${n.length}`):n}function g(c){const e=c.map(o=>o.trim()).filter(Boolean).flatMap(o=>p(o,a).map(n=>({text:n,heading:!1})));return u(e)}export{l as X,a,u as b,p,f as w,g as x};
