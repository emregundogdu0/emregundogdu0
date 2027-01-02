"use strict";
const { profile, github, competitions, achievements, icons, land } = window.ORBITAL;
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
};
const svg = (path, box = 24, extra = "") => `<svg viewBox="0 0 ${box} ${box}" aria-hidden="true"><path d="${path}" ${extra}/></svg>`;
const out = () => el("span", { className: "out", innerHTML: svg("M2 14L14 2M5 2h9v9", 16, 'fill="none" stroke="currentColor" stroke-width="2"') });
const rad = Math.PI / 180;
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const COLORS = ["#4a4a4a", "#ffffff", "#ffc38a", "#dd6a00", "#ff8f0f"];
const LEVELS = ["No activity", "Low", "Moderate", "High", "Peak"];
const levelOf = (n) => [0, 2, 5, 10].filter((limit) => n > limit).length;
const niceDate = (iso) => new Date(iso + "T00:00:00Z").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/* ------------------------------------------------ page text */
$("name").append(...profile.name.map((n) => el("span", { textContent: n })));
$("role").textContent = profile.role;
$("place").textContent = profile.place;
$("links").append(...profile.links.map((l) => el("a", { href: l.url }, l.label, out())));
const wins = competitions.filter((c) => c.rank === "1st").length;
const podiums = competitions.filter((c) => ["1st", "2nd", "3rd"].includes(c.rank)).length;
$("summary").append(...[[competitions.length, "Competitions"], [wins, "Wins"], [podiums, "Podiums"]].map(([n, t]) =>
  el("div", {}, el("dt", { textContent: t }), el("dd", { textContent: String(n).padStart(2, "0") }))));
const list = (points) => el("ul", {}, ...points.map((p) => el("li", { textContent: p })));
const bars = (rank) => {
  const on = { "1st": 4, "2nd": 3, "3rd": 3, "4th": 2 }[rank] || 1;
  const box = el("span", { className: "bars" }, ...[0, 1, 2, 3].map((i) => el("i", { className: i < on ? "on" : "" })));
  box.setAttribute("aria-hidden", "true");
  return box;
};
$("results-list").append(...competitions.map((c) => el("details", {},
  el("summary", {}, el("span", { textContent: c.title }), el("span", {}, bars(c.rank), c.rank)),
  el("div", { className: "log" }, el("b", { textContent: c.project }), el("span", { textContent: " · " + c.date }), list(c.description)))));
$("stack").append(...profile.stack.map((g) => el("div", {}, el("h3", { textContent: g.group }),
  el("ul", {}, ...g.items.map((i) => { const li = el("li", { innerHTML: svg(icons[i]) }); li.append(i); return li; })))));
$("legend").firstElementChild.after(...COLORS.map((c) => { const i = el("i"); i.style.background = c; return i; }));
$("total").textContent = github.contributions_365.toLocaleString("en-US");
$("updated").textContent = "Updated " + github.updated_at.slice(0, 16).replace("T", " ") + " UTC";
$("hint").textContent = matchMedia("(hover: none)").matches ? "Tap a square for its day. Swipe sideways to turn the orbits." : "Point at a square for its day. Drag to turn the orbits. Arrow keys step through the days.";
$("telemetry").alt = `${github.public_repositories} public repositories, ${github.stars} stars, ${github.pull_requests} public pull requests, ${github.streak} day streak`;
$("badges").alt = "GitHub achievements: " + achievements.map((a) => a.name + (a.tier > 1 ? ` tier ${a.tier}` : "")).join(", ");
$("badge-link").href = `https://github.com/${profile.login}?tab=achievements`;
$("orbit").setAttribute("aria-label", `${github.contributions_365} contributions in the last 365 days on four orbits around the Earth. Use the arrow keys to step through the days.`);

const entry = (title, sub, when, points, url) => {
  const head = el("h3");
  if (url) { const a = el("a", { href: url }, title + " "); a.append(out()); head.append(a); } else head.textContent = title;
  return el("div", { className: "entry" }, head, el("p", { className: "when", textContent: [sub, when].filter(Boolean).join(" · ") }), ...(points ? [list(points)] : []));
};
const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
const when = (c) => { const [year, month] = c.date.split(" ").reverse(); return year * 12 + (month ? MONTHS.indexOf(month) + 1 : 6.5); };
const monthYear = (day) => `${MONTHS[day.slice(5, 7) - 1]} ${day.slice(0, 4)}`;
const repos = github.repositories.filter((r) => r.name !== github.login).sort((a, b) => b.created.localeCompare(a.created)).slice(0, 12);
const BODIES = [
  { id: "earth", label: "AWARDS", title: "Honors & Awards", peek: `${competitions.length} honors and awards`, at: [438, 156, 63], phone: [92, 306, 42],
    body: () => [...competitions].sort((a, b) => when(b) - when(a)).map((c) => entry(c.project, `${c.event} · ${c.place}`, c.date, c.description)) },
  { id: "mars", label: "PROJECTS", title: "Projects", peek: `${profile.projects.length} products, ${repos.length} public repositories`, at: [601, 236, 60], phone: [268, 346, 40],
    body: () => [...profile.projects.map((p) => entry(p.title, p.tags, "", [p.text], p.url)),
      el("p", { className: "tag", textContent: "PUBLIC REPOSITORIES" }),
      ...repos.map((r) => entry(r.name, r.language, monthYear(r.created), null, `https://github.com/${profile.login}/${r.name}`))] },
  { id: "saturn", label: "ACHIEVEMENTS", title: "Achievements", peek: `${competitions.length} competitions, ${wins} wins, ${podiums} podiums`, at: [798, 152, 57], phone: [112, 458, 35],
    body: () => [...competitions.map((c) => entry(`${c.rank} · ${c.title}`, "", c.date)),
      el("p", { className: "tag", textContent: "EARNED ON GITHUB" }), ...achievements.map((a) => entry(a.name, a.tier > 1 ? `Tier ${a.tier}` : "Earned", ""))] },
  { id: "neptune", label: "TECH STACK", title: "Tech stack", peek: profile.stack.map((g) => g.group).join(", "), at: [996, 230, 58], phone: [280, 488, 37],
    body: () => profile.stack.map((g) => el("div", { className: "entry" }, el("h3", { textContent: g.group }), el("p", { textContent: g.items.join(", ") }))) },
];

/* ------------------------------------------------ clock: one pause button for everything */
let paused = calm.matches, time = 0, before = 0;
const showPause = () => {
  $("pause").setAttribute("aria-pressed", paused);
  $("pause").querySelector(".word").textContent = paused ? "Play" : "Pause";
};
$("pause").onclick = () => { paused = !paused; showPause(); wake(); };
calm.addEventListener("change", () => { paused = calm.matches; showPause(); wake(); });
showPause();

/* ------------------------------------------------ header scene */
const hero = $("hero"), sky = $("sky"), skyPen = sky.getContext("2d");
const camera = { x: 0, y: 0, zoom: 1, near: 0 }, aim = { x: 0, y: 0, zoom: 1, near: 0 }; // near: 0 = overview, 1 = at a planet
const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
let view = { w: 1, h: 1, s: 1, dx: 0, dy: 0, phone: false, dpr: 1 }, focus = null, path = [];
let seed = 7;
const random = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const stars = Array.from({ length: Math.min(260 + github.stars * 4, 700) }, () => ({ x: random(), y: random(), r: 0.5 + random() * 0.9, a: 0.25 + random() * 0.7, t: random() * 7, d: 0.3 + random() }));

const place = (b) => { // position before the camera
  const [x, y, r] = view.phone ? b.phone : b.at;
  return [x * view.s + view.dx, y * view.s + view.dy, r * view.s];
};
const look = ([x, y, r]) => [(x - view.w / 2 - camera.x) * camera.zoom + view.w / 2, (y - view.h / 2 - camera.y) * camera.zoom + view.h / 2, r * camera.zoom];
const drift = (r) => [mouse.x * r * 0.07, mouse.y * r * 0.05];

function curve() {
  const p = BODIES.map(place);
  const a = [2 * p[0][0] - p[1][0], p[1][1]], z = view.phone ? [view.w + 40, p[3][1] - 90] : [p[3][0] + (p[1][0] - p[0][0]), p[2][1]];
  const all = [a, ...p, z, [z[0] + 60, z[1]]], points = [];
  for (let i = 1; i < all.length - 2; i++) for (let s = 0; s < 30; s++) {
    const t = s / 30, [q, b, c, d] = all.slice(i - 1, i + 3);
    points.push([0, 1].map((k) => 0.5 * (2 * b[k] + (c[k] - q[k]) * t + (2 * q[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - q[k] - 3 * c[k] + d[k]) * t ** 3)));
  }
  return points;
}

const buttons = BODIES.map((b, i) => {
  const button = el("button", { type: "button", className: "body" + (i % 2 ? " low" : ""), innerHTML: '<svg aria-hidden="true"><path fill="none" stroke="#fff" stroke-width="1.3"/><circle r="4" fill="#fff"/></svg>' },
    el("span", { className: "name", innerHTML: `<b>0${i + 1}</b> ${b.label}` }), el("span", { className: "peek", textContent: b.peek }));
  button.onclick = () => enter(b);
  return button;
});
$("bodies").append(...buttons);

function layout() {
  const box = hero.getBoundingClientRect();
  view.w = box.width; view.h = box.height; view.dpr = Math.min(devicePixelRatio || 1, 2);
  view.phone = innerWidth <= 700;
  view.s = view.phone ? Math.min(view.w / 375, 1.5) : Math.min(view.w / 1086, view.h / 385);
  view.dx = view.phone ? (view.w - 375 * view.s) / 2 : view.w - 1086 * view.s;
  view.dy = view.phone ? 0 : focus ? 0 : (view.h - 385 * view.s) / 2;
  for (const c of [sky, $("planets")]) { c.width = Math.round(view.w * view.dpr); c.height = Math.round(view.h * view.dpr); }
  path = curve();
  BODIES.forEach((b, i) => {
    const [x, y, r] = place(b), low = i % 2, button = buttons[i], name = button.querySelector(".name");
    Object.assign(button.style, { left: x - r + "px", top: y - r + "px", width: 2 * r + "px", height: 2 * r + "px" });
    const rise = view.phone ? 20 : 30 * view.s;
    let left = Math.min(x - r * 0.35 + 14, view.w - name.offsetWidth - 8);
    const dot = left - 14, dy = Math.sqrt(Math.max((r * 0.97) ** 2 - (dot - x) ** 2, 0)) * (low ? 1 : -1), rule = low ? r + rise : -r - rise;
    name.style.left = left - x + r + "px";
    name.style[low ? "top" : "bottom"] = `calc(100% + ${rise}px)`;
    button.querySelector("path").setAttribute("d", `M${dot - x + r} ${dy + r}L${left - x + r} ${rule + r}`);
    button.querySelector("circle").setAttribute("cx", dot - x + r);
    button.querySelector("circle").setAttribute("cy", dy + r);
  });
  target();
}

function target() {
  if (!focus) Object.assign(aim, { x: 0, y: 0, zoom: 1, near: 0 });
  else {
    const [x, y, r] = place(focus), zoom = (view.phone ? 96 : Math.min(view.h * 0.31, view.w * 0.17)) / r / (focus.id === "saturn" ? 1.35 : 1);
    const px = view.phone ? view.w / 2 : view.w * 0.23, py = view.phone ? 140 : Math.min(view.h, 600) / 2;
    Object.assign(aim, { zoom, near: 1, x: x - view.w / 2 - (px - view.w / 2) / zoom, y: y - view.h / 2 - (py - view.h / 2) / zoom });
  }
  if (calm.matches) Object.assign(camera, aim);
  wake();
}

function enter(body, quiet) {
  focus = star = body;
  $("panel-tag").innerHTML = `<b>0${BODIES.indexOf(body) + 1}</b> ${body.id.toUpperCase()}`;
  $("panel-title").textContent = body.title;
  $("panel-body").replaceChildren(...body.body());
  hero.classList.add("focus");
  $("panel").hidden = false;
  $("panel").scrollTop = 0;
  layout();
  if (!quiet) $("panel").focus({ preventScroll: true });
}
function leave() {
  const last = focus;
  if (!last) return;
  focus = null;
  hero.classList.remove("focus");
  $("panel").hidden = true;
  layout();
  buttons[BODIES.indexOf(last)].focus({ preventScroll: true });
}
$("back").onclick = leave;
addEventListener("keydown", (e) => e.key === "Escape" && leave());
hero.addEventListener("pointermove", (e) => {
  if (calm.matches || paused || e.pointerType === "touch") return;
  const box = hero.getBoundingClientRect();
  mouse.tx = ((e.clientX - box.left) / box.width - 0.5) * -2;
  mouse.ty = ((e.clientY - box.top) / box.height - 0.5) * -2;
});
hero.addEventListener("pointerleave", () => { mouse.tx = mouse.ty = 0; });

/* planets: one shader that traces a sphere, and for Saturn a ring */
const gl = $("planets").getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false });
let star = BODIES[0]; // the planet in focus, or the last one
let program, where = {}, textures = {}, loaded = {};
const LOOK = { // side tilt, tilt to the viewer, seconds per turn, glow
  earth: [23, 14, 60, [0.25, 0.52, 1]], mars: [20, 8, 64, [0.75, 0.36, 0.18]], saturn: [18, 16, 48, [0.45, 0.32, 0.18]], neptune: [24, 8, 56, [0.25, 0.48, 1]],
};
const SHADER = `precision highp float;
uniform vec2 c;uniform float r,px,turn,kind,lit,show;uniform mat3 m;uniform vec3 glow;uniform sampler2D t;uniform vec2 size;
const vec3 L=vec3(-.5215,.4212,.7422);
float band(float d){float g=.55+.28*sin(d*71.)+.17*sin(d*163.+1.);g*=smoothstep(1.24,1.3,d)*(1.-smoothstep(1.9,1.95,d));g*=1.-.93*smoothstep(1.645,1.66,d)*(1.-smoothstep(1.715,1.73,d));return g*(d<1.42?.45:.95);}
void main(){
 vec2 p=(gl_FragCoord.xy-c)/r;float d=length(p),e=1.5*px/r;vec4 o=vec4(0.);
 float z=sqrt(max(1.-d*d,0.));
 if(d<1.+e){
  vec2 q=d>1.?p/d:p;vec3 n=vec3(q,z),s=m*n;
  float lon=atan(s.x,s.z)/6.2831853+turn,lat=asin(clamp(s.y,-1.,1.))/3.1415927;
  vec3 a=texture2D(t,vec2(fract(lon+.5),.5-lat)).rgb;a=pow(a,vec3(1.25));
  float l=dot(n,L),day=smoothstep(-.12,.95,l)*1.3+.035,k=pow(1.-z,3.);
  if(kind<.5){float w=clamp((a.b-a.r)*5.,0.,1.);a+=w*.25*pow(max(dot(n,normalize(L+vec3(0.,0.,1.))),0.),60.);day*=mix(.55,1.,lit);}
  if(kind>1.5&&kind<2.5){vec3 u=m*n,v=m*L;float h=-u.y/v.y;if(h>0.)day*=1.-.6*band(length((u+v*h).xz));}
  a=a*day*(1.-.35*k)+glow*k*smoothstep(-.25,.7,l)*(kind<.5||kind>2.5?1.15:.35);
  float f=1.-smoothstep(1.-e,1.+e,d);o=vec4(pow(clamp(a,0.,1.),vec3(1./1.45))*f,f);
 }
 if(d>.97&&(kind<.5||kind>2.5)){float g=pow(max(1.-(d-1.)/.17,0.),2.4)*.5*smoothstep(-1.,.7,dot(p/d,L.xy));o.rgb+=(1.-o.a)*glow*g;o.a+=(1.-o.a)*g*.5;}
 if(kind>1.5&&kind<2.5){
  vec3 N=vec3(m[0].y,m[1].y,m[2].y);float h=-(N.x*p.x+N.y*p.y)/N.z;vec3 w=vec3(p,h);float R=length(w);
  float b=band(R);vec3 col=vec3(.92,.80,.62)*b;
  float toward=dot(w,L);if(toward<0.&&length(w-L*toward)<1.)col*=.22;
  float seen=(h>z||d>1.)?1.:0.;float al=clamp(b*.95,0.,1.)*seen;
  float seg=atan((m*w).x,(m*w).z)/6.2831853+.5+turn*1.3;float slots=12.,id=floor(fract(seg)*slots);
  float arc=smoothstep(1.985-2.*e,1.985,R)*(1.-smoothstep(2.03,2.03+2.*e,R))*step(fract(fract(seg)*slots),.74)*seen;
  vec3 ac=id<lit?vec3(1.,.475,0.):vec3(.42);
  o.rgb=o.rgb*(1.-al)+col*seen;o.a=o.a+(1.-o.a)*al;o.rgb=mix(o.rgb,ac,arc);o.a=max(o.a,arc);
 }
 gl_FragColor=o*show;}`;
function startPlanets() {
  if (!gl) return;
  const make = (type, code) => { const s = gl.createShader(type); gl.shaderSource(s, code); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  program = gl.createProgram();
  gl.attachShader(program, make(gl.VERTEX_SHADER, "attribute vec2 v;uniform vec2 c,size;uniform float r;void main(){gl_Position=vec4((c+v*r*2.25)/size*2.-1.,0.,1.);}"));
  gl.attachShader(program, make(gl.FRAGMENT_SHADER, SHADER));
  gl.linkProgram(program); gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(program, 0, "v"); gl.linkProgram(program); gl.useProgram(program);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  for (const u of ["c", "r", "px", "turn", "kind", "lit", "show", "m", "glow", "t", "size"]) where[u] = gl.getUniformLocation(program, u);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const smooth = gl.getExtension("EXT_texture_filter_anisotropic");
  for (const b of BODIES) if (!loaded[b.id]) loaded[b.id] = Object.assign(new Image(), { onload: () => upload(b.id), src: window.TEXTURES[b.id] }); else upload(b.id);
  function upload(id) {
    textures[id] = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, textures[id]);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, loaded[id]);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    if (smooth) gl.texParameteri(gl.TEXTURE_2D, smooth.TEXTURE_MAX_ANISOTROPY_EXT, 4);
    wake();
  }
}
try { startPlanets(); } catch (error) { console.warn("Planets need WebGL:", error.message); program = null; }
$("planets").addEventListener("webglcontextlost", (e) => { e.preventDefault(); textures = {}; });
$("planets").addEventListener("webglcontextrestored", () => startPlanets());

const turned = (side, front) => { // picture -> planet axes, column by column
  const a = side * rad, b = front * rad, [c, s, C, S] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b)];
  return new Float32Array([c, -s * C, s * S, s, c * C, -c * S, 0, S, C]);
};
const START = { earth: -95, mars: -75, saturn: 0, neptune: -40 };
function sun() { // how much daylight there is at home right now, 0..1
  const now = new Date(), hour = now.getUTCHours() + now.getUTCMinutes() / 60 + profile.home_longitude / 15;
  return (Math.cos(((hour - 12) / 12) * Math.PI) + 1) / 2;
}
function drawPlanets() {
  if (!gl || !program || gl.isContextLost()) return;
  gl.viewport(0, 0, sky.width, sky.height);
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform2f(where.size, sky.width, sky.height);
  BODIES.forEach((b, i) => {
    if (!textures[b.id]) return;
    const show = b === star ? 1 : 1 - camera.near;
    if (show < 0.01) return;
    gl.uniform1f(where.show, show);
    let [x, y, r] = look(place(b));
    const [mx, my] = drift(r);
    x += mx; y += my;
    if (x + r * 2.3 < 0 || x - r * 2.3 > view.w || y + r * 2.3 < 0 || y - r * 2.3 > view.h) return;
    const [side, front, seconds, glow] = LOOK[b.id];
    gl.bindTexture(gl.TEXTURE_2D, textures[b.id]);
    gl.uniform2f(where.c, x * view.dpr, (view.h - y) * view.dpr);
    gl.uniform1f(where.r, r * view.dpr); gl.uniform1f(where.px, 1);
    gl.uniform1f(where.turn, (START[b.id] / 360 - time / seconds) % 1);
    gl.uniform1f(where.kind, i); gl.uniform1f(where.lit, i === 2 ? competitions.length : sun());
    gl.uniformMatrix3fv(where.m, false, turned(side, front));
    gl.uniform3fv(where.glow, glow);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  });
}

const fresh = github.repositories.filter((r) => new Date(github.updated_at) - new Date(r.created) < 90 * 864e5).length;
function drawSky() {
  const g = skyPen;
  g.setTransform(view.dpr, 0, 0, view.dpr, 0, 0);
  g.clearRect(0, 0, view.w, view.h);
  g.fillStyle = "#fff";
  const zoom = 1 + (camera.zoom - 1) * 0.06;
  for (const s of stars) {
    const x = (((s.x * view.w - view.w / 2 - camera.x * 0.15 * s.d) * zoom + view.w / 2 + mouse.x * 5 * s.d) % view.w + view.w) % view.w;
    const y = (((s.y * view.h - view.h / 2 - camera.y * 0.15 * s.d) * zoom + view.h / 2 + mouse.y * 4 * s.d) % view.h + view.h) % view.h;
    g.globalAlpha = s.a * (s.t < 2.6 ? 0.55 + 0.45 * Math.sin(time * 1.1 + s.t * 9) : 1);
    g.beginPath(); g.arc(x, y, s.r * 0.75, 0, 7); g.fill();
  }
  g.globalAlpha = 1;
  const line = path.map(([x, y]) => look([x, y, 0]));
  g.globalAlpha = 1 - camera.near;
  g.strokeStyle = "rgba(255,255,255,.75)"; g.lineWidth = 1.1;
  g.beginPath(); line.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
  const trip = (time % 42) / 24; // the spacecraft flies for 24 s, then rests
  if (trip < 1 && !focus) {
    const at = trip * (line.length - 2), i = Math.floor(at), f = at - i, [a, b] = [line[i], line[i + 1]];
    g.save();
    g.translate(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); g.rotate(Math.atan2(b[1] - a[1], b[0] - a[0]));
    g.fillStyle = "#fff"; g.beginPath(); g.moveTo(9, 0); g.lineTo(-3, -3.5); g.lineTo(-1, 0); g.lineTo(-3, 3.5); g.fill();
    g.strokeStyle = "#ff7900"; g.lineWidth = 1.7; g.beginPath(); g.moveTo(-3, 0); g.lineTo(-13, 0); g.stroke();
    g.globalAlpha = 0.4; g.beginPath(); g.moveTo(-13, 0); g.lineTo(-26, 0); g.stroke();
    g.restore();
  }
  // satellites of Neptune: three, plus one for every new repository
  g.globalAlpha = star === BODIES[3] ? 1 : 1 - camera.near;
  const [nx, ny, nr] = look(place(BODIES[3])), [mx, my] = drift(nr);
  g.save(); g.translate(nx + mx, ny + my); g.rotate(-24 * rad);
  for (let i = 0; i < Math.min(3 + fresh, 6); i++) {
    const R = nr * (1.2 + i * 0.055), q = 0.22 + 0.05 * (i % 3), a = time * (0.42 - i * 0.05) + i * 2.1, size = Math.max(nr * 0.07, 2.4);
    g.strokeStyle = "rgba(255,255,255,.28)"; g.lineWidth = 0.7; g.beginPath(); g.ellipse(0, 0, R, R * q, 0, 0, 7); g.stroke();
    moons[i] = { x: Math.cos(a) * R, y: Math.sin(a) * R * q, size, hot: i >= 3, front: Math.sin(a) > 0 };
    g.fillStyle = i >= 3 ? "#ff7900" : "#fff"; g.fillRect(moons[i].x - size / 2, moons[i].y - size / 2, size, size);
  }
  g.restore();
  g.globalAlpha = 1;
}
const moons = [];

/* ------------------------------------------------ contribution orbit, same geometry as scripts/generate_orbit.py */
const orbit = $("orbit"), pen = orbit.getContext("2d"), tip = $("tip");
const PLANES = [[1.66, 15, 96], [2.12, 11, -74], [2.6, 13, 64], [3.06, 8, -116]], CAMERA = 9.5;
let scene = { w: 1, h: 1, r: 1, cx: 0, cy: 0 }, yaw = 0, spin = 0, chosen = -1, cells = [], drag = null, orbitSeen = true, heroSeen = true;
const turn3 = ([x, y, z], pitch, roll) => {
  let c = Math.cos(pitch), s = Math.sin(pitch);
  [y, z] = [y * c - z * s, y * s + z * c];
  c = Math.cos(roll); s = Math.sin(roll);
  return [x * c - y * s, x * s + y * c, z];
};
function onOrbit([radius, tilt, node], angle) {
  const x = radius * Math.cos(angle), z = radius * Math.sin(angle), a = node * rad, t = tilt * rad;
  const u = x * Math.cos(a) + z * Math.sin(a), w = -x * Math.sin(a) + z * Math.cos(a), y = -w * Math.sin(t), v = w * Math.cos(t);
  let X = u * Math.cos(a) - v * Math.sin(a), Z = u * Math.sin(a) + v * Math.cos(a);
  [X, Z] = [X * Math.cos(yaw) + Z * Math.sin(yaw), -X * Math.sin(yaw) + Z * Math.cos(yaw)];
  const p = turn3([X, y, Z], 12 * rad, -5 * rad), k = CAMERA / (CAMERA - p[2]);
  return [scene.cx + p[0] * k * scene.r, scene.cy - p[1] * k * scene.r, p[2], k];
}
// days get a fixed angle on their orbit, evenly spaced as seen from the front
const days = (() => {
  const old = scene; scene = { cx: 0, cy: 0, r: 1 };
  const lengths = PLANES.map((plane) => {
    const way = [0]; let last = onOrbit(plane, Math.PI);
    for (let i = 1; i <= 1440; i++) { const p = onOrbit(plane, Math.PI + (2 * Math.PI * i) / 1440); way.push(way[i - 1] + Math.hypot(p[0] - last[0], p[1] - last[1])); last = p; }
    return way;
  });
  scene = old;
  const sum = lengths.reduce((a, l) => a + l[1440], 0), out = [];
  let from = 0, done = 0;
  PLANES.forEach((plane, o) => {
    done += lengths[o][1440];
    const to = Math.round((github.days.length * done) / sum), count = to - from;
    for (let i = 0, j = 0; i < count; i++) {
      while (lengths[o][j + 1] < (lengths[o][1440] * i) / count) j++;
      out.push({ ...github.days[from + i], plane, angle: Math.PI + (2 * Math.PI * j) / 1440, orbit: o + 1, room: sum / github.days.length });
    }
    from = to;
  });
  return out;
})();
const sizeOf = (n) => (n ? Math.min(0.5 + 0.075 * Math.log2(n), 0.88) : 0.36);

function layoutOrbit() {
  const box = orbit.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
  orbit.width = Math.round(box.width * dpr); orbit.height = Math.round(box.height * dpr);
  scene = { w: box.width, h: box.height, dpr, r: Math.min(box.width / 7.1, box.height / 2.75), cx: box.width / 2, cy: box.height * 0.5 };
}
const globePoint = (lon, lat) => {
  const a = (lon + spin) * rad + yaw, b = lat * rad, [x, y, z] = turn3([Math.cos(b) * Math.sin(a), Math.sin(b), Math.cos(b) * Math.cos(a)], 20 * rad, -14 * rad);
  return [x, y, z];
};
function drawGlobe(g) {
  const { cx, cy, r } = scene;
  const body = g.createRadialGradient(cx + r * 0.3, cy - r * 0.5, 0, cx, cy, r * 1.3);
  body.addColorStop(0, "rgba(27,27,27,.88)"); body.addColorStop(1, "rgba(5,5,5,.88)");
  g.fillStyle = body; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill();
  g.beginPath();
  for (const ring of land) {
    ring.forEach(([lon, lat], i) => {
      let [x, y, z] = globePoint(lon, lat);
      if (z < 0) { const k = Math.hypot(x, y) || 1; x /= k; y /= k; }
      i ? g.lineTo(cx + x * r, cy - y * r) : g.moveTo(cx + x * r, cy - y * r);
    });
    g.closePath();
  }
  const soil = g.createRadialGradient(cx + r * 0.35, cy - r * 0.6, 0, cx + r * 0.35, cy - r * 0.6, r * 1.6);
  soil.addColorStop(0, "#9c9c9c"); soil.addColorStop(0.45, "#565656"); soil.addColorStop(1, "#1f1f1f");
  g.fillStyle = soil; g.fill(); g.strokeStyle = "rgba(240,240,240,.45)"; g.lineWidth = 0.7; g.stroke();
  g.beginPath();
  const wire = (from, to, step, at) => { let on = false; for (let v = from; v <= to; v += step) { const [x, y, z] = globePoint(...at(v)); if (z < 0) on = false; else { on ? g.lineTo(cx + x * r, cy - y * r) : g.moveTo(cx + x * r, cy - y * r); on = true; } } };
  for (let lon = 0; lon < 360; lon += 15) wire(-90, 90, 6, (v) => [lon, v]);
  for (let lat = -75; lat < 90; lat += 15) wire(0, 360, 6, (v) => [v, lat]);
  g.strokeStyle = "rgba(255,255,255,.42)"; g.lineWidth = 0.75; g.stroke();
  g.strokeStyle = "rgba(255,255,255,.9)"; g.lineWidth = 1.3; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke();
}
function drawOrbit() {
  const g = pen, small = scene.w < 600;
  g.setTransform(scene.dpr, 0, 0, scene.dpr, 0, 0);
  g.clearRect(0, 0, scene.w, scene.h);
  g.fillStyle = "#fff";
  for (const s of stars) { g.globalAlpha = s.a * 0.7; g.fillRect(s.x * scene.w, s.y * scene.h, s.r, s.r); }
  g.globalAlpha = 1;
  cells = days.map((d, i) => { const [x, y, z, k] = onOrbit(d.plane, d.angle); return { i, x, y, z, s: d.room * scene.r * sizeOf(d.count) * Math.min(0.45 + 0.55 * k, 1.12), c: d.count }; });
  const rings = (front) => {
    g.lineWidth = 0.7; g.strokeStyle = `rgba(255,255,255,${front ? 0.3 : 0.16})`; g.beginPath();
    for (const plane of PLANES) for (let i = 0, on = false; i <= 180; i++) { const [x, y, z] = onOrbit(plane, (2 * Math.PI * i) / 180); if (z > 0 !== front) on = false; else { on ? g.lineTo(x, y) : g.moveTo(x, y); on = true; } }
    g.stroke();
  };
  const squares = (front) => {
    for (const c of cells.filter((c) => c.z > 0 === front).sort((a, b) => a.z - b.z)) {
      g.globalAlpha = front ? 1 : Math.max(0.5, 1 + c.z * 0.2);
      if (c.i === days.length - 1 && !paused) g.globalAlpha *= 0.65 + 0.35 * Math.sin(time * 3.5);
      g.fillStyle = COLORS[levelOf(c.c)]; g.fillRect(c.x - c.s / 2, c.y - c.s / 2, c.s, c.s);
    }
    g.globalAlpha = 1;
  };
  // satellite; its trail grows with the streak
  const plane = PLANES[1], at = (-time * 2 * Math.PI) / 48, trail = Math.min(3 + github.streak, 40), k0 = small ? 0.62 : 1.15;
  const craft = (front) => {
    for (let i = trail; i > 0; i--) { const [x, y, z] = onOrbit(plane, at + 0.072 + i * 0.045); if (z > 0 !== front) continue; g.globalAlpha = 0.95 * (1 - i / (trail + 1)); g.fillStyle = "#ff7900"; g.fillRect(x - 1.5, y - 1.5, 3, 3); }
    g.globalAlpha = 1;
    const [x, y, z] = onOrbit(plane, at);
    if (z > 0 !== front) return;
    g.save(); g.translate(x, y); g.scale(k0, k0); g.rotate(24 * rad); g.strokeStyle = "#fff"; g.lineWidth = 1; g.fillStyle = "#111";
    g.beginPath(); g.moveTo(-7, 0); g.lineTo(7, 0); g.stroke();
    for (const side of [-1, 1]) for (let i = 0; i < 4; i++) { const px = side > 0 ? 7 + i * 4.6 : -11 - i * 4.6; g.fillRect(px, -3.6, 4, 7.2); g.strokeRect(px, -3.6, 4, 7.2); }
    g.fillStyle = "#fff"; g.fillRect(-4, -5.5, 8, 11); g.fillStyle = "#ff7900"; g.fillRect(-2, -3, 4, 3); g.restore();
  };
  rings(false); squares(false); craft(false); drawGlobe(g); rings(true); squares(true); craft(true);
  if (chosen >= 0) {
    const c = cells[chosen], s = Math.max(c.s, 9) + 8;
    g.strokeStyle = "#ff7900"; g.lineWidth = 2; g.strokeRect(c.x - s / 2, c.y - s / 2, s, s);
    tip.style.left = Math.max(4, Math.min(c.x + 16, scene.w - tip.offsetWidth - 4)) + "px";
    tip.style.top = (c.y - tip.offsetHeight - 16 > 0 ? c.y - tip.offsetHeight - 16 : c.y + 18) + "px";
  }
}
function choose(i, speak) {
  if (i === chosen) return;
  chosen = i;
  tip.hidden = i < 0;
  orbit.classList.toggle("hit", i >= 0);
  if (i >= 0) {
    const d = days[i], words = d.count === 1 ? "1 contribution" : `${d.count ? d.count.toLocaleString("en-US") : "No"} contributions`;
    tip.replaceChildren(el("b", { textContent: niceDate(d.date) }), words, el("br"), el("span", { textContent: `Activity: ${LEVELS[levelOf(d.count)]}` }));
    if (speak) $("spoken").textContent = `${niceDate(d.date)}: ${words}. Activity: ${LEVELS[levelOf(d.count)]}`;
  }
  wake();
}
function nearest(e) {
  const box = orbit.getBoundingClientRect(), x = e.clientX - box.left, y = e.clientY - box.top, reach = e.pointerType === "touch" ? 22 : 12;
  let best = -1, score = reach;
  for (const c of cells) {
    if (c.z < 0 && Math.hypot(c.x - scene.cx, c.y - scene.cy) < scene.r) continue; // hidden by the Earth
    const d = Math.max(Math.hypot(c.x - x, c.y - y) - c.s / 2, 0) + (c.z < 0 ? 2 : 0);
    if (d < score) { score = d; best = c.i; }
  }
  return best;
}
orbit.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, yaw, moved: false }; if (e.pointerType !== "touch") orbit.setPointerCapture(e.pointerId); });
orbit.addEventListener("pointermove", (e) => {
  if (!drag) return e.pointerType !== "touch" && choose(nearest(e));
  const way = e.clientX - drag.x;
  if (Math.abs(way) > 5) drag.moved = true;
  if (drag.moved) { orbit.classList.add("drag"); yaw = drag.yaw + way / scene.r / 1.6; choose(-1); wake(); }
});
const drop = (e) => { if (drag && !drag.moved && e.type === "pointerup") choose(nearest(e)); drag = null; orbit.classList.remove("drag"); };
orbit.addEventListener("pointerup", drop); orbit.addEventListener("pointercancel", drop);
orbit.addEventListener("pointerleave", (e) => e.pointerType !== "touch" && !drag && choose(-1));
orbit.addEventListener("blur", () => choose(-1));
orbit.addEventListener("keydown", (e) => {
  const step = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 7, ArrowUp: -7 }[e.key];
  const end = { Home: 0, End: days.length - 1 }[e.key];
  if (step === undefined && end === undefined) return;
  e.preventDefault();
  choose(end ?? (chosen < 0 ? days.length - 1 : Math.max(0, Math.min(days.length - 1, chosen + step))), true);
});

/* ------------------------------------------------ loop: runs only while something moves and is visible */
let ticking = false;
function wake() { if (!ticking) { ticking = true; before = 0; requestAnimationFrame(frame); } }
function frame(now) {
  const step = before ? Math.min((now - before) / 1000, 0.1) : 0.016;
  before = now;
  if (!paused) { time += step; if (!drag) spin = (time * 4) % 360; }
  const ease = calm.matches ? 1 : 1 - Math.exp(-step * 4.2);
  let moving = false;
  for (const k of ["x", "y", "zoom", "near"]) { const d = aim[k] - camera[k]; camera[k] += d * ease; if (Math.abs(d) > 0.002) moving = true; else camera[k] = aim[k]; }
  mouse.x += (mouse.tx - mouse.x) * ease * 0.6; mouse.y += (mouse.ty - mouse.y) * ease * 0.6;
  if (heroSeen) {
    drawSky(); drawPlanets();
    buttons.forEach((b, i) => { const [x, y] = drift(place(BODIES[i])[2]); b.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px)`; });
  }
  if (orbitSeen) drawOrbit();
  ticking = (!paused || moving) && (heroSeen || orbitSeen) && !document.hidden;
  if (ticking) requestAnimationFrame(frame);
}
document.addEventListener("visibilitychange", wake);
new IntersectionObserver((list) => { for (const e of list) e.target === hero ? (heroSeen = e.isIntersecting) : (orbitSeen = e.isIntersecting); wake(); }).observe(hero);
const watch = new IntersectionObserver(([e]) => { orbitSeen = e.isIntersecting; wake(); });
watch.observe(orbit);
new ResizeObserver(() => { layout(); }).observe(hero);
new ResizeObserver(() => { layoutOrbit(); drawOrbit(); wake(); }).observe(orbit);
document.fonts?.ready.then(layout);
layout(); layoutOrbit(); wake();
const first = BODIES.find((b) => "#" + b.id === location.hash);
if (first) enter(first, true);
