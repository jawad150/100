// Builds index.html (the shareable pack) and pack.md from pack.mjs. Run: node build.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as P from "./pack.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

// ---------------------------------------------------------------- storyboard drawings (90 x 160)
const C = { skin: "#e3b492", hair: "#5b3a26", grn: "#1f4d3a", gold: "#f0bd2f", red: "#c5332c", jean: "#2f3e55", brass: "#a68a4f", teal: "#174a5c", walnut: "#a97f58", stone: "#d9cfbd" };
const crown = (x, y, w, tilt = -8, fill = C.gold) =>
  `<path transform="rotate(${tilt} ${x} ${y})" d="M${x - w / 2} ${y + w * 0.12}V${y - w * 0.22}l${w * 0.167} ${w * 0.14}l${w * 0.167} -${w * 0.24}l${w * 0.167} ${w * 0.24}l${w * 0.167} -${w * 0.24}l${w * 0.167} ${w * 0.24}l${w * 0.165} -${w * 0.14}V${y + w * 0.12}z" fill="${fill}"/>`;
const room = (n) => {
  const k = n
    ? { wall: "#e4dbca", side: "#d8cdb9", far: "#ddd2bf", floor: "#c9bda8", ceil: "#efe9dd", door: C.teal, win: "#d5e2e6" }
    : { wall: "#d3bfa3", side: "#c6b092", far: "#cdb898", floor: "#8f8d86", ceil: "#ddd3c0", door: "#ece7dc", win: "#c3d2da" };
  const tiles = n ? "" : `<g stroke="#b59f80" stroke-width=".5">${[44, 58, 72, 86].map((y) => `<path d="M22 ${y}H68"/>`).join("")}${[70, 78].map((x) => `<path d="M${x} ${n ? 0 : 30 - (x - 68) * 1.3}V${105 + (x - 68) * 2}"/>`).join("")}</g>`;
  return `<rect width="90" height="160" fill="${k.wall}"/><path d="M0 0H90L68 28H22z" fill="${k.ceil}"/><path d="M0 0L22 28V104L0 152z" fill="${k.side}"/><path d="M90 0L68 28V104L90 152z" fill="${k.side}"/><rect x="22" y="28" width="46" height="76" fill="${k.far}"/><path d="M22 104H68L90 152V160H0V152z" fill="${k.floor}"/>${tiles}
  <rect x="34" y="42" width="22" height="62" fill="${k.door}"/><g fill="none" stroke="${n ? "#2a6378" : "#cfc7b6"}" stroke-width=".8"><rect x="36.5" y="46" width="7.5" height="22"/><rect x="46" y="46" width="7.5" height="22"/><rect x="36.5" y="74" width="7.5" height="25"/><rect x="46" y="74" width="7.5" height="25"/></g><circle cx="53.5" cy="72" r="1.3" fill="${n ? C.brass : "#8d8a80"}"/>
  <path d="M3 24L17 38V66L3 62z" fill="${k.win}"/><path d="M3 24L17 38V66L3 62z" fill="none" stroke="#fff" stroke-width="1"/>
  ${n
    ? `<ellipse cx="80" cy="55" rx="5.5" ry="12.5" fill="#fff6dc"/><ellipse cx="80" cy="55" rx="4.3" ry="10.8" fill="#dfe7e6"/><path d="M72 84L90 92V112L72 100z" fill="${C.walnut}"/><ellipse cx="80" cy="83" rx="6" ry="3" fill="${C.stone}"/><path d="M80 74h-4v3" stroke="${C.brass}" stroke-width="1.6" fill="none"/>`
    : `<path d="M74 42L87 34V72L74 70z" fill="#b9c4c6"/><path d="M73 42Q81 46 88 33" stroke="${C.red}" stroke-width="2.4" fill="none"/><path d="M71 82L90 88V96L74 91z" fill="#f2efe8"/><rect x="77" y="92" width="5" height="26" fill="#e6e2d8"/><path d="M79 80v-3h-4" stroke="#8b8f90" stroke-width="1.6" fill="none"/>`}`;
};
const bathOld = `<path d="M0 116L20 94L31 96L15 126V160H0z" fill="#f1eee6"/><path d="M0 122L18 99" stroke="#6b665b" stroke-width="1" stroke-dasharray="2 1.5"/>`;
const bathNew = `<path d="M-6 128Q-2 104 20 92Q31 94 33 99Q34 120 24 146Q8 158 -6 156z" fill="#fbfaf6"/><path d="M-6 126Q4 104 21 94Q30 96 31 100Q22 108 14 128Q4 136 -6 134z" fill="#d8d5cc"/><path d="M34 150V112q0-7-6-7" stroke="${C.brass}" stroke-width="2.2" fill="none"/>`;
const scenes = {
  s1: `${room(false)}${bathOld}<path d="M37 78Q45 71 53 78L55 104H35z" fill="${C.grn}"/><path d="M36 103H54L52 128H46L45 112L44 128H38z" fill="${C.jean}"/><ellipse cx="41" cy="130" rx="4.5" ry="2.2" fill="${C.red}"/><ellipse cx="49.5" cy="130" rx="4.5" ry="2.2" fill="${C.red}"/><path d="M38 66Q38 54 45 54Q53 54 52 68L50 74H40z" fill="${C.hair}"/><ellipse cx="45" cy="66" rx="5.2" ry="6.6" fill="${C.skin}"/><circle cx="43" cy="65" r=".9" fill="#222"/><circle cx="47" cy="65" r=".9" fill="#222"/><path d="M43.4 69.4h3" stroke="#8a4a3a" stroke-width=".8"/>${crown(45, 57, 13)}`,
  s2: `<rect width="90" height="160" fill="#cdb898"/><g stroke="#b59f80" stroke-width=".8">${[26, 58, 90, 122].map((y) => `<path d="M0 ${y}H90"/>`).join("")}${[34, 62].map((x) => `<path d="M${x} 0V160"/>`).join("")}</g><rect width="20" height="160" fill="#ece7dc"/><rect x="4" y="18" width="10" height="50" fill="none" stroke="#cfc7b6"/><circle cx="16.5" cy="84" r="2.2" fill="#8d8a80"/><path d="M28 160Q28 108 54 104Q84 108 86 160z" fill="${C.grn}"/><path d="M34 76Q30 40 56 38Q80 40 76 84L70 104H44z" fill="${C.hair}"/><ellipse cx="53" cy="74" rx="16" ry="21" fill="${C.skin}"/><path d="M38 86q-4-10 4-12" fill="#e9bd9d"/><circle cx="43" cy="70" r="2" fill="#222"/><circle cx="56" cy="70" r="2" fill="#222"/><path d="M39 65h7M53 65h7" stroke="${C.hair}" stroke-width="1.4"/>${crown(54, 50, 38, -10)}<path d="M30 97L50 92L56 104L34 110z" fill="#fff"/><ellipse cx="43" cy="93" rx="10" ry="5" fill="#c98f45"/><path d="M34 90a4 4 0 0 0 7-3z" fill="${C.skin}"/><path d="M22 128Q30 104 48 104L52 112Q38 116 34 136z" fill="#e3b492"/>`,
  s3: `<rect width="90" height="160" fill="#cdb898"/><g stroke="#b39d7d" stroke-width="1"><path d="M0 34H90M0 82H90M30 0V96M66 0V96"/></g><path d="M66 34L78 50L72 60L84 82" stroke="#5e5344" stroke-width="1.3" fill="none"/><path d="M68 46L88 58L85 63L65 51z" fill="#d9c46a" opacity=".85"/><path d="M0 112Q45 92 90 112V160H0z" fill="#efece4"/><path d="M0 111Q45 91 90 111" stroke="#4d493f" stroke-width="2.4" stroke-dasharray="5 3 2 4" fill="none"/><path d="M38 102V72Q38 58 52 58H60Q66 58 66 66V70H57V67H50Q48 67 48 72V102z" fill="#a9adae"/><path d="M41 100V72Q41 61 52 61" stroke="#dfe3e3" stroke-width="2" fill="none"/><rect x="33" y="97" width="20" height="8" rx="2" fill="#dcdcd4"/><circle cx="43" cy="55" r="4.5" fill="#8f9394"/><circle cx="43" cy="54" r="1.8" fill="${C.red}"/><path d="M61.5 74q4 7 0 9q-4-2 0-9z" fill="#7fb0c4"/><path d="M14 160Q4 142 18 134T18 108M40 160Q30 146 42 136T42 118M70 160Q60 144 74 134T72 112" stroke="#fff" stroke-width="7" stroke-linecap="round" fill="none" opacity=".75"/>`,
  s4: `<rect width="90" height="160" fill="#cdb898"/><rect x="6" y="22" width="78" height="112" fill="#dfe6e6"/><path d="M52 134V96Q60 84 72 88Q84 92 84 104V134z" fill="#9fb4a6" opacity=".6"/><rect x="0" y="0" width="54" height="160" fill="#e4dbca"/><clipPath id="cw"><rect width="54" height="160"/></clipPath><g clip-path="url(#cw)"><circle cx="45" cy="78" r="35" fill="#fff3cf"/><circle cx="45" cy="78" r="31" fill="#cfd9d8"/><path d="M14 86L34 80V98L16 104z" fill="#fbfaf6"/><path d="M24 110Q34 92 50 94V110z" fill="${C.grn}"/><path d="M36 74Q36 56 52 56V96H38z" fill="${C.hair}"/><ellipse cx="50" cy="76" rx="11" ry="14" fill="${C.skin}"/><circle cx="45" cy="74" r="1.4" fill="#222"/>${crown(50, 60, 26, -6)}</g><path d="M50 22Q64 8 84 20" stroke="${C.red}" stroke-width="4" fill="none"/><path d="M90 146L66 118Q54 112 50 100L44 64Q43 58 47 58T52 63L56 82L54 48Q54 42 58 42T62 48L65 80L66 50Q67 44 71 45T74 51L73 84L77 64Q79 59 83 61T84 68L82 100L90 112z" fill="${C.skin}" stroke="#c48f6c" stroke-width="1"/><path d="M90 160V126L76 116L64 130L78 160z" fill="${C.grn}"/>`,
  s5: `<rect width="90" height="160" fill="${C.walnut}"/><g stroke="#8d6845" stroke-width="1.6">${Array.from({ length: 16 }, (_, i) => `<path d="M${i * 6 + 2} 0V160"/>`).join("")}</g><path d="M0 128L24 138L18 160H0z" fill="${C.teal}"/><circle cx="46" cy="83" r="35" fill="#6d5036" opacity=".45"/><circle cx="45" cy="78" r="35" fill="${C.stone}"/><circle cx="45" cy="78" r="30" fill="#c5d3d3"/><g fill="none" stroke="#fff"><circle cx="45" cy="78" r="21" stroke-width="1.6"/><circle cx="45" cy="78" r="12" stroke-width="1.2" opacity=".8"/></g><circle cx="45" cy="78" r="3" fill="#eef5f5"/><path d="M39 0H51V52Q51 56 45 56T39 52z" fill="${C.brass}"/><path d="M42 0V50" stroke="#cdb57d" stroke-width="2"/><path d="M20 58Q30 52 28 66" stroke="#b9ab92" stroke-width="1" fill="none"/>`,
  s6: `${room(true)}${bathNew}<rect width="90" height="160" fill="#fff" opacity=".28"/><rect x="17" y="42" width="56" height="106" rx="7" fill="#15181a"/><svg x="20" y="47" width="50" height="96" viewBox="0 0 90 160" preserveAspectRatio="xMidYMid slice">${room(true)}${bathNew}</svg><path d="M0 160V126Q10 112 20 112Q27 113 24 122L18 134Q22 146 18 160z" fill="${C.skin}"/><path d="M90 160V126Q80 112 70 112Q63 113 66 122L72 134Q68 146 72 160z" fill="${C.skin}"/><path d="M0 160V142L14 160zM90 160V142L76 160z" fill="${C.grn}"/>`,
  s7: `${room(true)}<path d="M-6 128Q-2 104 20 92Q31 94 33 99Q34 120 24 146Q8 158 -6 156z" fill="#fbfaf6"/><path d="M-6 126Q4 104 21 94Q30 96 31 100Q22 108 14 128Q4 136 -6 134z" fill="#cfcbc1"/><path d="M12 104Q22 98 28 104L22 124L4 132z" fill="${C.grn}"/><path d="M15 99Q15 86 23 86T30 99z" fill="${C.hair}"/><ellipse cx="22.5" cy="96" rx="5.4" ry="6.4" fill="${C.skin}"/><path d="M19.5 97h2.4M24 97h2.2" stroke="#6b3d2c" stroke-width=".9"/>${crown(22.5, 91, 14, 16)}<ellipse cx="27" cy="107" rx="4" ry="2.4" fill="#c98f45"/><path d="M24 110l7-2l1 5l-7 1z" fill="#fff"/><path d="M-6 156Q8 158 24 146L25 141Q10 146 -6 142z" fill="#fbfaf6"/><path d="M2 146Q-2 126 5 122T14 128L13 146z" fill="${C.red}"/><path d="M12 146Q9 124 16 121T25 128L22 145z" fill="#a92922"/><path d="M61 66q3 4 0 8M64 63q5 7 0 14" stroke="#14211d" stroke-width="1.1" fill="none"/>`,
  s8: `<rect width="90" height="160" fill="#e6dac3"/><path d="M0 128H90V160H0z" fill="#c3b196"/><rect x="21" y="16" width="46" height="112" fill="#f4eee1"/><rect x="24" y="19" width="40" height="109" fill="${C.teal}"/><g fill="none" stroke="#2a6378" stroke-width="1.2"><rect x="28" y="25" width="14" height="36"/><rect x="46" y="25" width="14" height="36"/><rect x="28" y="72" width="14" height="46"/><rect x="46" y="72" width="14" height="46"/></g><circle cx="29.5" cy="67" r="1.8" fill="${C.brass}"/><path d="M0 92H20M3 92V128M9 92V128M15 92V128" stroke="#8a5f3c" stroke-width="2.4"/><path d="M0 90Q10 99 20 90" stroke="#3f6b4a" stroke-width="4" fill="none"/><path d="M74 76Q82 68 90 74V130H72z" fill="#26375a"/><ellipse cx="83" cy="62" rx="6.4" ry="8" fill="#6f4a34"/>${crown(83, 53, 16, 6, "#7b4a99")}<path d="M54 84Q62 76 71 84L73 118H53z" fill="#c69a35"/><path d="M55 118H72L70 142H65L64 124L61 142H56z" fill="#77777a"/><path d="M56 86L45 78L48 73L60 80z" fill="#c69a35"/><circle cx="45.5" cy="74.5" r="3" fill="#efc4ab"/><ellipse cx="62" cy="71" rx="6" ry="7.6" fill="#efc4ab"/>${crown(62, 62.5, 15, -6, "#3f8f5c")}<path d="M7 122Q14 112 22 122L25 142H5z" fill="${C.red}"/><path d="M8 142L14 128L24 142z" fill="#5d86b8"/><ellipse cx="14" cy="111" rx="6" ry="6.6" fill="#a87652"/>${crown(14, 105, 17, 0, "#4a86c5")}<path d="M28 150Q30 140 46 141T62 150Q64 155 56 155H32Q26 154 28 150z" fill="#b99468"/><circle cx="30" cy="149" r="5" fill="#b99468"/><path d="M27 145l-2 5l4-1z" fill="#80603f"/><circle cx="26" cy="151" r="1.2" fill="#222"/>`,
};
const frame = (id) => `<svg viewBox="0 0 90 160" role="img" aria-label="Storyboard drawing">${scenes[id]}</svg>`;

// ---------------------------------------------------------------- html helpers
let n = 0;
const prompt = (title, text, meta = "") => {
  const id = `p${++n}`;
  return `<article class="prompt"><header><div><h4>${esc(title)}</h4>${meta ? `<p>${esc(meta)}</p>` : ""}</div><button type="button" class="copy" data-for="${id}">Copy</button></header><pre id="${id}">${esc(text)}</pre></article>`;
};
const table = (heads, rows) =>
  `<table class="stack"><thead><tr>${heads.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
const block = (g) => `<section class="group"><h3>${esc(g.name)}</h3><p class="lead">${esc(g.note)}</p><div class="prompts">${g.prompts.map((p) => prompt(p.title, p.text, p.meta)).join("")}</div></section>`;

const nav = [["confirm", "Confirm first"], ["idea", "The idea"], ["script", "Script"], ["people", "People"], ["places", "Places"], ["props", "Props"], ["shots", "Shots"], ["onepass", "One prompt"], ["edit", "Edit"], ["real", "Keeping it real"], ["launch", "Ad copy"]];

const html = `<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hide somewhere better</title>
<meta name="claude:search" content="Production pack for a 30 second vertical Christmas Day ad for Bespoke Bathroom UK. Holds the storyboard, voiceover script, character sheet, location and prop prompts, Seedance 2.6 video prompts, edit notes and ad copy, each with a copy button. Also called a shot list, prompt pack or ad treatment.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;500;600;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0e1a17);--ink:light-dark(#15211d,#eef1ec);--soft:light-dark(#4d5a55,#a9b6b0);--line:light-dark(#dfe3dd,#2a3a35);--panel:light-dark(#f4f6f2,#16251f);--gold:light-dark(#f3c43c,#e3b236);--gink:#15211d;--red:light-dark(#b3261e,#ff8a7f);--teal:light-dark(#174a5c,#8cc4d6);--btn:light-dark(#174a5c,#8cc4d6);--btnink:light-dark(#fff,#0e1a17)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:72px;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.in{max-width:1240px;margin:auto;padding-inline:max(4vw,16px)}
h1,h2,h3{font-family:"Cormorant Garamond",Georgia,serif;font-weight:700;line-height:1.05;margin:0;text-wrap:balance}
h1{font-size:clamp(40px,6vw,68px)}h2{font-size:clamp(32px,4vw,44px)}h3{font-size:27px}h4{margin:0;font-size:16px;line-height:1.3}
p{margin:0 0 12px;max-width:68ch}a{color:var(--teal);text-underline-offset:3px}
.top{background:var(--gold);color:var(--gink);padding-block:clamp(24px,4vw,48px) 28px}
.top p{font-size:18px;margin:12px 0 24px}
.board{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;padding-bottom:10px}
.board a{flex:1 0 128px;scroll-snap-align:start;color:inherit;text-decoration:none;font-size:14px;line-height:1.35}
.board svg{display:block;width:100%;border-radius:8px;box-shadow:0 6px 16px #0003;margin-bottom:8px}
.board b{display:block}.board a:hover b{text-decoration:underline}
nav{position:static;border-bottom:1px solid var(--line);background:var(--bg)}
@media(min-width:900px){nav{position:sticky;top:0;z-index:5}}
nav .in{display:flex;gap:20px;overflow-x:auto}nav a{flex:none;padding:14px 0;color:var(--ink);text-decoration:none;font-weight:500;font-size:15px}nav a:hover{color:var(--teal);text-decoration:underline}
main>section{padding-block:clamp(32px,5vw,60px);border-bottom:1px solid var(--line)}
main h2+p,.lead{color:var(--soft);margin-top:8px}
.confirm{background:var(--panel)}.confirm ol{margin:16px 0 0;padding-left:22px;max-width:76ch}.confirm li{margin-bottom:12px}.confirm b{color:var(--red)}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:20px;margin:20px 0 32px}.steps div{border-top:3px solid var(--gold);padding-top:10px}.steps p{margin:4px 0 0;color:var(--soft);font-size:15px}
table{width:100%;border-collapse:collapse;margin:20px 0;font-size:15px}th{text-align:left;font-weight:600;color:var(--soft);padding:8px 14px 8px 0;border-bottom:2px solid var(--ink)}td{padding:12px 14px 12px 0;border-bottom:1px solid var(--line);vertical-align:top}
.script td:nth-child(2){font-family:"Cormorant Garamond",Georgia,serif;font-size:24px;line-height:1.15;font-weight:700}.script td:first-child{white-space:nowrap;font-variant-numeric:tabular-nums}
.group{margin-top:40px}.prompts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:18px;margin-top:16px;align-items:start}
.prompt{background:var(--panel);border-radius:12px;padding:16px 18px}
.prompt header{display:flex;gap:14px;justify-content:space-between;align-items:flex-start;margin-bottom:10px}.prompt header p{margin:2px 0 0;font-size:14px;color:var(--soft)}
pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font:14.5px/1.55 Inter,system-ui,sans-serif}
.clamp{max-height:235px;overflow:hidden;-webkit-mask-image:linear-gradient(#000 70%,transparent);mask-image:linear-gradient(#000 70%,transparent)}
button{font:600 14px Inter,system-ui,sans-serif;border:0;border-radius:8px;min-height:44px;padding:0 18px;cursor:pointer;flex:none}
.copy{background:var(--btn);color:var(--btnink)}.more{background:none;color:var(--teal);padding:0;text-decoration:underline;text-underline-offset:3px}
button:focus-visible,a:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.shot{display:grid;grid-template-columns:170px minmax(0,1fr);gap:28px;padding-top:36px;margin-top:36px;border-top:1px solid var(--line)}.shot>svg{width:100%;border-radius:10px;position:sticky;top:76px}.shot .prompts{grid-template-columns:1fr}
.shot dl{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 14px;margin:12px 0 0;font-size:15px}dt{font-weight:600}dd{margin:0;color:var(--soft)}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:32px;margin-top:24px}ul{margin:12px 0;padding-left:20px;max-width:68ch}li{margin-bottom:8px}
@media(max-width:700px){.shot{grid-template-columns:minmax(0,1fr)}.shot>svg{position:static;width:130px}}
@media(max-width:600px){table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;font:500 13px/1.6 Inter,sans-serif;color:var(--soft)}.stack td:empty{display:none}.board a{flex-basis:118px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style></head><body>
<header class="top"><div class="in"><h1>Hide somewhere better</h1>
<p>A 30 second vertical ad for Christmas Day. On the one day the house is full, the bathroom has the only door that locks, and plenty of us hide in there with our phones. So the ad catches people doing exactly that.</p>
<div class="board">${P.board.map((b) => `<a href="#${b.id}">${frame(b.id)}<b>${esc(b.name)}</b>${esc(b.t)}<br>${esc(b.vo)}</a>`).join("")}</div></div></header>
<nav aria-label="Sections"><div class="in">${nav.map(([h, l]) => `<a href="#${h}">${l}</a>`).join("")}</div></nav>
<main>
<section id="confirm" class="confirm"><div class="in"><h2>Confirm these before anything goes live</h2><ol>
<li><b>Add the end date.</b> The offer is 50% off products and fitting. The small print and the ad copy each have one gap left for the date it ends.</li>
<li><b>Have your normal prices ready, fitting included.</b> The ASA only accepts a "50% off" claim against a genuine, usual selling price. Product prices are on your site. Fitting is quoted per job, so keep a dated list of your usual fitting rates to show the half price is real. <a href="https://www.asa.org.uk/advice-online/promotional-savings-claims.html">ASA guidance on savings claims</a></li>
<li><b>Submit tonight.</b> Ad review usually takes up to a day, so a Christmas Day launch means uploading on Christmas Eve. If you miss it, hook D keeps the same film working until New Year.</li>
<li><b>Label it as AI.</b> Switch on the AI-generated content label when you upload. TikTok requires it for realistic AI footage.</li>
</ol></div></section>

<section id="idea"><div class="in"><h2>Why this idea</h2>
<div class="steps"><div><h4>The truth in it</h4><p>On Christmas Day the bathroom is the only room where nobody needs you.</p></div><div><h4>The feeling</h4><p>Relief, with a bit of mischief. She is getting away with something.</p></div><div><h4>The picture people remember</h4><p>A woman in a paper crown, fully dressed in an empty bath, eating a mince pie in peace.</p></div><div><h4>What we threw out</h4><p>Santa in the bathroom, a bow on a bath, a happy family at a big reveal. Everyone else has those.</p></div></div>
<h3>What the research says, and what we did with it</h3>
${table(["What we found", "What it changed", "Source"], P.research.map((r) => [esc(r.find), esc(r.use), `<a href="${esc(r.url)}">${esc(r.src)}</a>`]))}
</div></section>

<section id="script"><div class="in"><h2>Voiceover script</h2><p>55 words, so there is room to breathe. The voice is a friend talking through the door, not an announcer.</p>
<div class="script">${table(["Seconds", "Line", "How to say it"], P.vo.map((v) => [esc(v.t), esc(v.line), esc(v.how)]))}</div>
<div class="prompts">${prompt("Script only, ready to record", P.voClean, "Paste into ElevenLabs or send to a voice artist")}${prompt("Voice description", P.voiceDesign, "For ElevenLabs voice design, or a casting note")}</div>
<div style="margin-top:40px"><div><h3>Four hooks to test</h3>${table(["Hook", "Opening line", "Picture"], P.hooks.map((h) => [`${esc(h.name)}<br>${esc(h.when)}`, esc(h.line), esc(h.pic)]))}</div></div>
</div></section>

<section id="people"><div class="in"><h2>Character sheets</h2><p>Make these first. Use Nano Banana Pro on Magnific or Higgsfield at 1K. Pick one result per person and use only that one from then on. Everyone here is invented, so don't present them as real customers.</p>${P.people.map(block).join("")}</div></section>
<section id="places"><div class="in"><h2>Locations</h2><p>One room, twice. The door, the window and the camera never move, which is what makes the transitions work.</p>${P.places.map(block).join("")}</div></section>

<section id="props"><div class="in"><h2>Props and real products</h2><p>Download these six photos from your own site and attach them when you make the new bathroom. They stop the AI inventing taps, and they mean the ad shows things people can buy from you.</p>
${table(["In the room", "Product", "Links"], P.products.map((p) => [esc(p.name), esc(p.item), `<a href="${esc(p.img)}">Photo to attach</a> &nbsp; <a href="${esc(p.page)}">Product page</a>`]))}
<div class="prompts">${P.props.map((p) => prompt(p.title, p.text, p.meta)).join("")}</div></div></section>

<section id="shots"><div class="in"><h2>Shot by shot</h2><p>Best quality route: make the start frame as a still, check it, then animate it in Seedance 2.6. Seedance won't take a start frame and reference images together, so the still carries the face, the room and the light, and the video prompt only describes movement and sound.</p>
<div class="steps"><div><h4>Draft</h4><p>Seedance 2.6 Flash, 720p, two tries per shot.</p></div><div><h4>Final</h4><p>Seedance 2.6, 720p, only for shots whose still and movement you already like.</p></div><div><h4>Upscale</h4><p>To 1080p once, after the edit is locked.</p></div></div>
${P.shots.map((s) => `<article class="shot" id="${s.id}">${frame(s.id)}<div><h3>${esc(s.name)}</h3><dl><dt>Length</dt><dd>${esc(s.cut)}</dd><dt>Job</dt><dd>${esc(s.why)}</dd><dt>Way out</dt><dd>${esc(s.out)}</dd></dl><div class="prompts">${s.prompts.map((p) => prompt(p.title, p.text, p.meta)).join("")}</div></div></article>`).join("")}
</div></section>

<section id="onepass"><div class="in"><h2>The whole ad in one prompt</h2><p>Quicker, and good for a first look at the timing. The voiceover is written in, so it comes out as a finished film apart from the end card. You get less control over the wipe and the match cuts than you do shot by shot. ${esc(P.onePass.map)}</p><div class="prompts" style="grid-template-columns:1fr">${prompt("30 second multi-shot", P.onePass.text, P.onePass.meta)}</div></div></section>

<section id="edit"><div class="in"><h2>Edit</h2><h3 style="margin-top:20px">Every join, and how to make it</h3>
${table(["At", "Join", "How"], P.joins.map((j) => [esc(j.at), esc(j.type), esc(j.how)]))}
<div class="two"><div><h3>Words on screen</h3>${table(["Seconds", "Text", "Note"], P.supers.map((s) => [esc(s.t), esc(s.text), esc(s.note)]))}<p>Keep all text out of the top 14% and bottom 35% of the frame, where the app's own buttons sit.</p></div>
<div><h3>Sound</h3><ul>${P.sound.map((s) => `<li>${esc(s)}</li>`).join("")}</ul><h3 style="margin-top:24px">Shorter versions</h3><ul>${P.cutdowns.map((c) => `<li><b>${esc(c.name)}:</b> ${esc(c.how)}</li>`).join("")}</ul></div></div>
<div class="prompts">${prompt("Music prompt", P.musicPrompt, "ElevenLabs Music or Magnific")}${prompt("Small print for the end card", P.smallPrint, "Add the end date first")}</div></div></section>

<section id="real"><div class="in"><h2>Keeping it looking like real footage</h2><p>The surest trick is to use some. Film shot 3 (the drip, the mould, the hot tap) on a phone in a real tired bathroom. Two real close-ups make viewers trust everything around them.</p>
${table(["If you see this", "Do this"], P.fixes.map((f) => [esc(f.see), esc(f.fix)]))}</div></section>

<section id="launch"><div class="in"><h2>Ad copy and lead form</h2><p>Send clicks to the design studio page or an instant form. Button: Get offer.</p><div class="prompts">${P.adcopy.map((a) => prompt(a.title, a.text)).join("")}</div></div></section>
</main>
<script>{
for(const t of document.querySelectorAll('.stack'))for(const r of t.tBodies[0].rows)[...r.cells].forEach((c,i)=>c.dataset.l=t.tHead.rows[0].cells[i].textContent);
for(const p of document.querySelectorAll('.prompt pre'))if(p.scrollHeight>300){p.classList.add('clamp');const b=document.createElement('button');b.type='button';b.className='more';b.textContent='Show all';b.onclick=()=>{const c=p.classList.toggle('clamp');b.textContent=c?'Show all':'Show less'};p.after(b)}
document.addEventListener('click',async e=>{const b=e.target.closest('.copy');if(!b)return;const p=document.getElementById(b.dataset.for);try{await navigator.clipboard.writeText(p.textContent);b.textContent='Copied'}catch{p.classList.remove('clamp');getSelection().selectAllChildren(p);b.textContent='Selected, now copy'}setTimeout(()=>b.textContent='Copy',2200)});
}</script></body></html>`;
fs.writeFileSync(path.join(here, "index.html"), html);

// ---------------------------------------------------------------- markdown
const fence = (t) => "```text\n" + t + "\n```\n";
const mdt = (h, r) => `| ${h.join(" | ")} |\n|${h.map(() => "---").join("|")}|\n${r.map((x) => `| ${x.join(" | ")} |`).join("\n")}\n`;
const mdp = (ps, d = "###") => ps.map((p) => `${d} ${p.title}\n${p.meta ? `_${p.meta}_\n` : ""}\n${fence(p.text)}`).join("\n");
const md = `# Hide somewhere better
30 second vertical ad for Bespoke Bathroom UK, Christmas Day 2026. The designed version with copy buttons is index.html.

## Confirm first
1. The offer is 50% off products and fitting. Add the end date to the small print and ad copy.
2. Keep dated proof of normal product prices and usual fitting rates (ASA savings claims guidance).
3. Submit on Christmas Eve, and switch on the AI-generated label.

## Storyboard
${mdt(["Seconds", "Shot", "Voice"], P.board.map((b) => [b.t, b.name, b.vo]))}
## Research
${mdt(["Found", "Changed", "Source"], P.research.map((r) => [r.find, r.use, `[${r.src}](${r.url})`]))}
## Voiceover
${mdt(["Seconds", "Line", "Delivery"], P.vo.map((v) => [v.t, v.line, v.how]))}
### Voice description
${fence(P.voiceDesign)}
### Hooks to test
${mdt(["Hook", "When", "Line", "Picture"], P.hooks.map((h) => [h.name, h.when, h.line, h.pic]))}
## Character sheets
${P.people.map((g) => `### ${g.name}\n${g.note}\n\n${mdp(g.prompts, "####")}`).join("\n")}
## Locations
${P.places.map((g) => `### ${g.name}\n${g.note}\n\n${mdp(g.prompts, "####")}`).join("\n")}
## Props and products
${mdt(["In the room", "Product", "Photo"], P.products.map((p) => [p.name, `[${p.item}](${p.page})`, p.img]))}
${mdp(P.props)}
## Shots
${P.shots.map((s) => `### ${s.name}\n- Length: ${s.cut}\n- Job: ${s.why}\n- Way out: ${s.out}\n\n${mdp(s.prompts, "####")}`).join("\n")}
## One-pass prompt
_${P.onePass.meta}. ${P.onePass.map}_

${fence(P.onePass.text)}
## Edit
${mdt(["At", "Join", "How"], P.joins.map((j) => [j.at, j.type, j.how]))}
${mdt(["Seconds", "On screen", "Note"], P.supers.map((s) => [s.t, s.text, s.note]))}
${P.sound.map((s) => `- ${s}`).join("\n")}

### Music prompt
${fence(P.musicPrompt)}
### Small print
${fence(P.smallPrint)}
### Shorter versions
${P.cutdowns.map((c) => `- ${c.name}: ${c.how}`).join("\n")}

## Keeping it real
${mdt(["If you see", "Do"], P.fixes.map((f) => [f.see, f.fix]))}
## Ad copy
${mdp(P.adcopy)}`;
fs.writeFileSync(path.join(here, "pack.md"), md);
// ---------------------------------------------------------------- prompts only
const one = (p, name) => `### ${name ?? p.title}\n${p.meta.replace(/^Nano Banana Pro, /, "")}\n\n${fence(p.text)}`;
const first = (g) => g.name.split(",")[0];
const skip = /expressions/i;
const only = `# Hide somewhere better: prompts

Make every image in Nano Banana Pro, in this order. Then attach them to the Seedance prompt at the end.

## Character sheets

${P.people.flatMap((g) => g.prompts.filter((p) => !skip.test(p.title)).map((p) => one(p, g.prompts.length > 1 && !/^(Pip|Biscuit)/.test(p.title) ? `${first(g)}: ${p.title.toLowerCase()}` : /^(Pip|Biscuit)/.test(p.title) ? p.title.replace(",", ":") : `${first(g)}: character sheet`))).join("\n")}
## Locations

${P.places.map((g) => one(g.prompts[0], g.name.split(",")[0]) + (/^New/.test(g.name) ? `\nPhotos to attach:\n\n1. Your finished old bathroom image\n${["Freestanding bath", "Vanity unit", "Stone basin", "Basin mixer", "Bath mixer", "Mirror"].map((n, i) => `${i + 2}. [${n}](${P.products.find((p) => p.name === n).img})`).join("\n")}\n` : "")).join("\n")}
## Props

${P.props.map((p) => one(p)).join("\n")}
## The 30 second ad: Seedance 2.6

30s, 9:16, 720p, sound on, references only (no start frame)

Attach in this order:

${["Claire: face portrait", "Claire: character sheet", "Old bathroom", "New bathroom", "Landing", "Mark", "Roy", "Pip", "Biscuit", "Paper crown", "Mince pie in a napkin", "Phone showing the 3D design", `[Stone basin photo](${P.products.find((p) => p.name === "Stone basin").img})`, `[Mirror photo](${P.products.find((p) => p.name === "Mirror").img})`].map((x, i) => `${i + 1}. ${x}`).join("\n")}

${fence(P.onePass.text)}`;
fs.writeFileSync(path.join(here, "prompts.md"), only.replace(/\n{3,}/g, "\n\n").replace(/\[(Mirror(?: photo)?)\]\(mirror-reference\.jpg\)/g, "$1: mirror-reference.jpg (comes with this file)"));
const bad = [...(html + md + only).matchAll(/\u2014| \u2013 /g)].length;
console.log(`built: ${n} prompts, html ${(html.length / 1024).toFixed(0)} KB, dash problems ${bad}`);
