// What the pages do in the browser. The mistake of the middleman exercise is in this file, on purpose: look for "answer.login".
const $ = (q, at = document) => at.querySelector(q), $$ = (q, at = document) => [...at.querySelectorAll(q)];
const slug = document.body.dataset.slug || "", make = (tag, more = {}) => Object.assign(document.createElement(tag), more);
const post = async (to, data) => (await fetch(to, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })).json();

async function check(answer) {  // hand in an answer
  const box = $("[data-reply]"), got = await post("/check", { n: slug, answer });
  box.hidden = got.right; box.textContent = got.say;
  if (got.right) win(got.won);
}
function win(html) {
  $("#won").innerHTML = html;
  $(`.dots a[href="/${slug}"]`)?.classList.add("done");
  $("#won").scrollIntoView({ block: "center", behavior: "smooth" });
}
$("#answer-form")?.addEventListener("submit", e => { e.preventDefault(); check(e.target.answer.value); });

// SQL injection: the clerk's question changes while you type
const name = $("#name");
if (name) {
  const after = $("#after"), whole = after.textContent;
  const glue = () => {
    const text = name.value.replace(/[‘’]/g, "'").replace(/[—–]/g, "--"); $("#glued").textContent = text;
    after.className = text.includes("--") ? "off" : ""; after.textContent = whole;  // -- hides the rest
  };
  name.addEventListener("input", glue); glue();
}

// the Base64 box
const plain = $("#plain"), coded = $("#coded");
if (plain) {
  plain.oninput = () => coded.value = btoa(String.fromCharCode(...new TextEncoder().encode(plain.value)));
  coded.oninput = () => { try { plain.value = new TextDecoder().decode(Uint8Array.from(atob(coded.value.trim().split("/").pop()), c => c.charCodeAt(0))); } catch { plain.value = "(that is not Base64)"; } };
}

// the middleman: he holds every message until you send it on
const between = $("#between");
if (between) {
  const message = $("#message"), say = text => { $("#answer").hidden = false; $("#answer").textContent = text; };
  const hold = (title, text) => new Promise(done => {
    between.hidden = false; $("#which").textContent = title; message.value = text; between.scrollIntoView({ block: "nearest", behavior: "smooth" });
    $("#send").onclick = () => done(message.value); $("#drop").onclick = () => done(null);
  });
  const body = text => text.replace(/\r/g, "").split(/\n\s*\n/).slice(1).join("\n\n").replace(/[“”]/g, '"');
  $("#door").addEventListener("submit", async e => {
    e.preventDefault(); $("#answer").hidden = true;
    const { username, password } = e.target, head = `Host: ${location.host}\nContent-Type: application/json`;
    const request = await hold("holds your request", `POST /api/login HTTP/1.1\n${head}\n\n${JSON.stringify({ username: username.value, password: password.value })}`);
    if (request === null) { between.hidden = true; return say("The message never arrived."); }
    const reply = await (await fetch("/api/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: body(request) })).text();
    const changed = await hold("holds the website’s answer", `HTTP/1.1 200 OK\nServer: CastleDoom/7.4\nContent-Type: application/json\n\n${reply}`);
    between.hidden = true;
    if (changed === null) return say("The page is still waiting for an answer.");
    let answer;
    try { answer = JSON.parse(body(changed)); } catch { return say("The page can’t read this answer. Is a quote mark or a bracket missing?"); }
    if (answer.login === true) location.href = "/middleman/inside";  // the mistake: the browser decides, and the page behind the door never asks
    else say(answer.message || "The website said no.");
  });
}

// which one is it?
$("#which-form")?.addEventListener("submit", e => { e.preventDefault(); check(["A", "B", "C", "D"].map(k => $(`[name=${k}]:checked`)?.value || "-").join("")); });

// the cipher wheel: the outer ring is the message, the inner ring what it becomes
const dial = $("#dial");
if (dial) {
  const abc = "abcdefghijklmnopqrstuvwxyz", secret = $("#secret").textContent, wheel = $("#wheel");
  const ring = (r, size, colour) => [...abc].map((c, i) => { const a = i / 26 * 2 * Math.PI; return `<text x="${(r * Math.sin(a)).toFixed(1)}" y="${(-r * Math.cos(a)).toFixed(1)}" transform="rotate(${(i / 26 * 360).toFixed(1)} ${(r * Math.sin(a)).toFixed(1)} ${(-r * Math.cos(a)).toFixed(1)})" font-size="${size}" fill="${colour}" text-anchor="middle" dominant-baseline="central">${c}</text>`; }).join("");
  wheel.innerHTML = `<circle r="107" fill="#1b2117" stroke="#7a8058" stroke-width="2"/><g font-family="ui-monospace,monospace">${ring(94, 15, "#d9b354")}</g><g id="inner" style="transition:transform .35s cubic-bezier(.16,.84,.3,1)" font-family="ui-monospace,monospace"><circle r="80" fill="#0d1f13" stroke="#5cc878" stroke-width="2"/>${ring(67, 14, "#cfdd55")}<circle r="50" fill="none" stroke="#5cc87866"/></g><path d="M-9 -108h18v44h-18z" fill="none" stroke="#ebe7d3" stroke-width="1.6"/><circle r="6" fill="#7a8058"/>`;
  const turn = () => {
    const n = +dial.value; $("#turn").textContent = n; $("#inner").style.transform = `rotate(${n * 360 / 26}deg)`;
    $("#opened").textContent = secret.replace(/[a-z]/g, c => abc[(abc.indexOf(c) + 26 - n) % 26]);
  };
  // the message was moved forward, so a turn of n moves it back by n: the inner ring shows, under each letter, the one before it
  const inner = $("#inner"); inner.style.transformOrigin = "0 0";
  dial.oninput = turn; $("#less").onclick = () => { dial.value = (+dial.value + 25) % 26; turn(); }; $("#more").onclick = () => { dial.value = (+dial.value + 1) % 26; turn(); };
  $("#read").onclick = () => check($("#opened").textContent); turn();
}

// guess and compare
const word = $("#word");
if (word) {
  let last = 0;
  word.oninput = async () => {
    const n = ++last, { md5 } = await (await fetch("/api/md5?word=" + encodeURIComponent(word.value))).json();
    if (n !== last) return;
    const his = $("#his").textContent, same = md5 === his; $("#yours").textContent = md5; $("#yours").classList.toggle("same", same); $("#his").classList.toggle("same", same);
    if (same) check(word.value);
  };
  $("#hasher").onsubmit = e => e.preventDefault();
}

// the Linux window
const cmd = $("#cmd");
if (cmd) {
  const screen = $("#screen"), old = []; let at = 0;
  const print = (text, cls = "") => { screen.append(make("p", { textContent: text, className: cls })); screen.scrollTop = screen.scrollHeight; };
  $("#prompt").addEventListener("submit", async e => {
    e.preventDefault(); const line = cmd.value; cmd.value = ""; if (!line.trim()) return;
    old.push(line); at = old.length; if (line.trim() === "clear") return screen.replaceChildren();
    print("$ " + line, "in"); const { out, picture } = await post("/api/run", { line });
    if (out) print(out.replace(/\n$/, ""));
    if (picture) { const img = make("img", { src: picture, alt: "The picture" }); img.onload = () => screen.scrollTop = screen.scrollHeight; screen.append(img); }
    const flag = out.length < 700 && out.match(/PRACTICE\{\w+\}/); if (flag) $("#answer-form").answer.value = flag[0];  // found it: no need to type it again
  });
  cmd.addEventListener("keydown", e => {
    if (e.key === "ArrowUp" || e.key === "ArrowDown") { e.preventDefault(); at = Math.max(0, Math.min(old.length, at + (e.key === "ArrowUp" ? -1 : 1))); cmd.value = old[at] || ""; }
    if (e.key === "Tab") { const last = cmd.value.split(/[\s|]+/).pop(), hit = last && ["brain.bin", "portrait-of-doom.png", "relic.jpg"].find(f => f.startsWith(last)); if (hit) { e.preventDefault(); cmd.value = cmd.value.slice(0, -last.length) + hit; } }
  });
  $("#term").addEventListener("click", () => { if (!String(getSelection())) cmd.focus({ preventScroll: true }); });
}

// the small internet, in its own little browser
const net = $("#net");
if (net) {
  const show = () => { try { $("#at").textContent = net.contentDocument.body.dataset.at || ""; } catch { /* still loading */ } };
  net.addEventListener("load", show); show();
  $("#back").onclick = () => { if (net.contentDocument.body.dataset.at !== "doomscry.lv") net.contentWindow.history.back(); };
}

// the QR code on the projector
const qr = $("#qr");
if (qr && window.qrcode) { const q = qrcode(0, "M"); q.addData(qr.dataset.text); q.make(); qr.innerHTML = q.createSvgTag({ cellSize: 8, margin: 0, scalable: true }); }

// the teacher's clock and buttons
const begin = $("#start");
if (begin) {
  const plans = $$(".plan[data-to]").filter(p => p.dataset.to); let now = null;
  const tick = () => {
    const from = +localStorage.hour || 0, min = from ? Math.floor((Date.now() - from) / 60000) : -1; begin.textContent = from ? "Start again" : "Start the hour";
    $("#minute").textContent = from ? `Minute ${min}` : "Not started"; const here = plans.find(p => min >= +p.dataset.from && min < +p.dataset.to);
    $("#should").textContent = from ? here ? `now: ${$("h3", here).textContent}, until ${here.dataset.to}` : "The plan is over. Well done." : "";
    if (here !== now) { now?.classList.remove("now"); here?.classList.add("now"); now = here; }
  };
  begin.onclick = () => { if (!localStorage.hour || confirm("Start the clock again at 0?")) { localStorage.hour = Date.now(); tick(); } };
  $$("[data-show]").forEach(b => b.onclick = async () => { const { shown } = await post("/teacher", { show: b.dataset.show }); b.setAttribute("aria-pressed", shown); b.textContent = shown ? "Hide the steps again" : "Show the steps to everybody"; });
  tick(); setInterval(tick, 5000);
}

// on a phone the answer of the room stands below the letter: go there
if (!$(".won") && innerWidth < 861 && $(".room :is(.said:not([hidden]),.cry,.scroll,.chat,.mail)")) $(".room").scrollIntoView();

// every few seconds: how many solved it, and did the teacher show the steps?
const news = async () => {
  if (document.hidden) return;
  try {
    const got = await (await fetch("/state?n=" + (slug || (qr ? "join" : "")))).json(), steps = $("#steps"), count = $("#count");
    $$("#here").forEach(b => b.textContent = got.here);
    if (count) { count.hidden = !got.solved; count.textContent = got.solved === 1 ? "One person has solved this." : `${got.solved} people have solved this.`; }
    if (steps && steps.dataset.was !== got.steps) { steps.dataset.was = got.steps; steps.innerHTML = got.steps; steps.hidden = !got.steps; }
    for (const [n, k] of Object.entries(got.all || {})) { const b = $(`[data-solved="${n}"]`); if (b) b.textContent = k; }
  } catch { /* the website is away for a moment */ }
};
news(); setInterval(news, 4000 + Math.random() * 1500);
