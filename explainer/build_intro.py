"""Builds intro.html (32 s, silent, timed for the narration in intro-voiceover.md) from index.html's stylesheet."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent
src = (ROOT / "index.html").read_text()
head = src[: src.index("    </style>")]
head += '''
      /* ---------- intro-only ---------- */
      .imodel { position: absolute; left: 50%; top: 400px; transform: translate(-50%, -50%); width: 300px; padding: 30px;
        text-align: center; box-shadow: 0 0 0 1px rgba(94,106,210,.7), 0 0 80px rgba(94,106,210,.35); }
      .imodel .n { font-size: 40px; font-weight: 800; letter-spacing: -0.02em; }
      .imodel .s { font-family: "JetBrains Mono", monospace; font-size: 19px; color: var(--dim2); margin-top: 8px; }
      .iprod { position: absolute; left: 50%; top: 330px; transform: translateX(-50%); padding: 34px 56px; text-align: center;
        white-space: nowrap; box-shadow: 0 0 0 1px rgba(94,106,210,.7), 0 0 110px rgba(94,106,210,.45); }
      .iprod .a { font-size: 34px; font-weight: 700; color: var(--dim2); letter-spacing: -0.02em; }
      .iprod .b { font-size: 84px; font-weight: 900; letter-spacing: -0.045em; margin-top: 6px; }
      .iprod .b span { color: var(--teal); text-shadow: 0 0 40px rgba(38,255,224,.35); }
      .ichecks { position: absolute; left: 0; right: 0; top: 640px; display: flex; justify-content: center; gap: 22px; }
      .ichk { font-family: "JetBrains Mono", monospace; font-size: 22px; color: #08080B; background: var(--teal);
        padding: 8px 16px; border-radius: 8px; }
      .isteps { position: absolute; left: 0; right: 0; top: 300px; display: flex; justify-content: center; gap: 34px; }
      .isteps .box { width: 420px; }
      .icore { position: absolute; left: 50%; top: 440px; transform: translate(-50%, -50%); width: 520px; padding: 30px;
        text-align: center; box-shadow: 0 0 0 1px rgba(94,106,210,.7), 0 0 80px rgba(94,106,210,.35); }
      .icore .n { font-size: 36px; font-weight: 800; } .icore .s { font-family: "JetBrains Mono", monospace; font-size: 20px; color: var(--dim2); margin-top: 8px; }
      .watch { position: absolute; left: 0; right: 0; top: 270px; text-align: center; }
      .play { width: 170px; height: 170px; border-radius: 50%; margin: 0 auto; display: flex; align-items: center; justify-content: center;
        background: rgba(94,106,210,.18); box-shadow: 0 0 0 2px rgba(38,255,224,.7), 0 0 90px rgba(38,255,224,.3); }
      .play i { display: block; width: 0; height: 0; margin-left: 12px; border-style: solid; border-width: 34px 0 34px 56px;
        border-color: transparent transparent transparent var(--teal); }
      .watch .t { font-size: 76px; font-weight: 900; letter-spacing: -0.04em; margin-top: 48px; }
      .watch .t span { color: var(--teal); }
      .watch .u { font-family: "JetBrains Mono", monospace; font-size: 24px; color: var(--accent-text); margin-top: 22px; letter-spacing: .1em; }
    </style>
  </head>
'''
body = '''  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="32" data-width="1920" data-height="1080">

      <div id="bg" class="clip" data-start="0" data-duration="32" data-track-index="0">
        <div class="grid"></div>
        <div id="b1" class="blob" data-layout-allow-overflow></div><div id="b2" class="blob" data-layout-allow-overflow></div><div id="b3" class="blob" data-layout-allow-overflow></div>
      </div>

      <!-- signature (0–3) -->
      <div id="sig" class="clip" data-start="0" data-duration="3" data-track-index="3">
        <div id="sigbox" class="sigbox"><div class="sn">Ankur Srivastava</div><div class="st">Solution Architect @ByteDance</div></div>
      </div>

      <!-- A · PROBLEM (0–8) -->
      <div id="i1" class="clip" data-start="0" data-duration="8" data-track-index="1">
        <div class="kicker">00 · <b>THE PROBLEM</b></div>
        <div id="i1model" class="card imodel"><div class="n">Model</div><div class="s">the LLM itself</div></div>
        <div class="gchip gc" id="c1" style="left:330px; top:250px;"><i>✕</i>the loop</div>
        <div class="gchip gc" id="c2" style="left:1330px; top:250px;"><i>✕</i>the sandbox</div>
        <div class="gchip gc" id="c3" style="left:250px; top:520px;"><i>✕</i>storage</div>
        <div class="gchip gc" id="c4" style="left:1400px; top:520px;"><i>✕</i>retries</div>
        <div class="gchip gc" id="c5" style="left:850px; top:640px;"><i>✕</i>memory</div>
        <div id="i1line" class="line">An AI agent means building <em>everything around the model.</em></div>
      </div>

      <!-- B · MANAGED (8–12) -->
      <div id="i2" class="clip" data-start="8" data-duration="4" data-track-index="1">
        <div class="kicker">00 · <b>MANAGED</b></div>
        <div id="i2prod" class="card iprod"><div class="a">BytePlus ModelArk</div><div class="b">Managed <span>Agent</span></div></div>
        <div class="ichecks">
          <div class="ichk">✓ loop</div><div class="ichk">✓ sandbox</div><div class="ichk">✓ storage</div><div class="ichk">✓ retries</div><div class="ichk">✓ memory</div>
        </div>
        <div id="i2line" class="line">It runs all of that <em>for you.</em></div>
      </div>

      <!-- C · DEFINE → SESSION → HARNESS (12–16) -->
      <div id="i3" class="clip" data-start="12" data-duration="4" data-track-index="1">
        <div class="kicker">00 · <b>HOW IT RUNS</b></div>
        <div class="isteps">
          <div class="card box" id="st1"><div class="t">01 · YOU DEFINE</div><div class="n">An agent</div><div class="d">model · instructions · tools · skills</div></div>
          <div class="arrow ar">→</div>
          <div class="card box" id="st2"><div class="t">02 · YOU START</div><div class="n">A session</div><div class="d">one task · its own files</div></div>
          <div class="arrow ar">→</div>
          <div class="card box" id="st3"><div class="t">03 · IT EXECUTES</div><div class="n">The harness</div><div class="d">runs every step for you</div></div>
        </div>
        <div id="i3line" class="line">You define an agent, <em>start a session.</em></div>
      </div>

      <!-- D · HARNESS (16–27.5) -->
      <div id="i4" class="clip" data-start="16" data-duration="11.5" data-track-index="1">
        <div class="kicker">00 · <b>THE HARNESS</b></div>
        <div id="i4core" class="card icore"><div class="n">Managed Agent harness</div><div class="s">executes your session end to end</div></div>
        <div class="card mod" id="h1" style="left:110px; top:190px;"><div class="h"><i>🖥</i>Sandbox</div><div class="d">an isolated cloud computer</div></div>
        <div class="card mod" id="h2" style="left:110px; top:380px;"><div class="h"><i>🔧</i>Ready-made tools</div><div class="d">bash · files · web · media</div></div>
        <div class="card mod" id="h3" style="left:110px; top:570px;"><div class="h"><i>📡</i>Live events</div><div class="d">track every step as it happens</div></div>
        <div class="card mod" id="h4" style="left:1390px; top:190px;"><div class="h"><i>🛠</i>Custom tools</div><div class="d">your own APIs, your rules</div></div>
        <div class="card mod" id="h5" style="left:1390px; top:380px;"><div class="h"><i>🗜</i>Context compaction</div><div class="d">automatic, for long tasks</div></div>
        <div class="card mod" id="h6" style="left:1390px; top:570px;"><div class="h"><i>✋</i>Human approvals</div><div class="d">defined in your workflow</div></div>
        <div id="i4line" class="line">The harness runs it all <em>in a sandbox.</em></div>
      </div>

      <!-- E · WATCH (27.5–32) -->
      <div id="i5" class="clip" data-start="27.5" data-duration="4.5" data-track-index="1">
        <div class="watch" id="i5w">
          <div class="play" id="i5play"><i></i></div>
          <div class="t">See it <span>in action</span></div>
          <div class="u">BYTEPLUS MODELARK · MANAGED AGENTS</div>
        </div>
      </div>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      gsap.registerPlugin(TextPlugin);
      const tl = gsap.timeline({ paused: true });
      const IN = { opacity: 0, y: 24, scale: 0.97 };
      const TO = (d = 0.55) => ({ opacity: 1, y: 0, scale: 1, duration: d, ease: "power3.out" });
      const line = (id, at) => tl.fromTo(id, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, at);
      const glow = () => ({ boxShadow: "0 0 0 1px rgba(38,255,224,.55), 0 0 40px rgba(38,255,224,.18)", duration: 0.35, ease: "expo.out" });

      tl.to("#b1", { x: 300, y: 120, duration: 16, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
      tl.to("#b2", { x: -240, y: -100, duration: 16, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
      tl.to("#b3", { x: -200, y: 100, scale: 1.15, duration: 16, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);

      /* signature (0–3) */
      tl.fromTo("#sigbox", { opacity: 0, x: 24 }, { opacity: 1, x: 0, duration: 0.6, ease: "power3.out" }, 0.3);
      tl.to("#sigbox", { opacity: 0, duration: 0.4, ease: "power2.in" }, 2.55);

      /* A · PROBLEM (0–8): chips land as the narrator names them */
      line("#i1line", 0.5);
      tl.fromTo("#i1model", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.5)" }, 1.4);
      [3.4, 4.0, 4.7, 5.3, 6.1].forEach((t, i) =>
        tl.fromTo("#c" + (i + 1), { opacity: 0, y: -50 }, { opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.6)" }, t));
      tl.to("#i1model", { y: -6, duration: 2, ease: "sine.inOut", yoyo: true, repeat: 1 }, 3.5);
      tl.to(["#c1", "#c2", "#c3", "#c4", "#c5"], { left: 860, top: 380, opacity: 0, scale: 0.6, duration: 0.5, ease: "power3.in", stagger: 0.04 }, 7.3);
      tl.to(["#i1model", "#i1line"], { opacity: 0, duration: 0.35, ease: "power2.in" }, 7.6);

      /* B · MANAGED (8–12) */
      tl.fromTo("#i2prod", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.7, ease: "back.out(1.4)" }, 8.1);
      tl.fromTo("#i2 .ichk", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out", stagger: 0.18 }, 9.4);
      line("#i2line", 10.0);
      tl.to("#i2prod", { scale: 1.03, duration: 1.6, ease: "sine.inOut" }, 10.1);
      tl.to("#i2 > *", { opacity: 0, duration: 0.3, ease: "power2.in" }, 11.7);

      /* C · STEPS (12–16) */
      tl.fromTo("#st1", IN, TO(0.5), 12.2);
      tl.fromTo("#st2", IN, TO(0.5), 13.4);
      tl.fromTo("#st3", IN, TO(0.5), 14.8);
      tl.fromTo("#i3 .ar", { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.35, ease: "power3.out", stagger: 1.3 }, 13.1);
      tl.fromTo("#st1", { boxShadow: "0 0 0 1px rgba(255,255,255,.06)" }, glow(), 12.5);
      tl.fromTo("#st2", { boxShadow: "0 0 0 1px rgba(255,255,255,.06)" }, glow(), 13.7);
      tl.fromTo("#st3", { boxShadow: "0 0 0 1px rgba(255,255,255,.06)" }, glow(), 15.1);
      line("#i3line", 12.4);
      tl.to("#i3 > *", { opacity: 0, duration: 0.3, ease: "power2.in" }, 15.7);

      /* D · HARNESS (16–27.5): modules light up in the order they are spoken */
      tl.fromTo("#i4core", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.5)" }, 16.1);
      [17.4, 18.8, 20.4, 21.9, 23.4, 25.2].forEach((t, i) => {
        const m = "#h" + (i + 1);
        tl.fromTo(m, { opacity: 0, x: i < 3 ? -40 : 40 }, { opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }, t);
        tl.fromTo(m, { boxShadow: "0 0 0 1px rgba(255,255,255,.06)" }, glow(), t + 0.3);
        tl.to(m, { boxShadow: "0 0 0 1px rgba(255,255,255,.08), 0 1px 3px rgba(0,0,0,.4)", duration: 0.6, ease: "power2.out" }, t + 1.3);
      });
      line("#i4line", 16.8);
      tl.to("#i4core", { y: -8, duration: 2.5, ease: "sine.inOut", yoyo: true, repeat: 3 }, 17);
      tl.to("#i4 .mod", { boxShadow: "0 0 0 1px rgba(38,255,224,.45), 0 0 30px rgba(38,255,224,.14)", duration: 0.4, ease: "expo.out" }, 26.4);
      tl.to("#i4 > *", { opacity: 0, duration: 0.35, ease: "power2.in" }, 27.1);

      /* E · WATCH (27.5–32) then fade to the background so the main video's first scene follows seamlessly */
      tl.fromTo("#i5play", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.8)" }, 27.7);
      tl.fromTo("#i5w .t", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, 28.1);
      tl.fromTo("#i5w .u", { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out" }, 28.6);
      tl.to("#i5play", { scale: 1.08, duration: 0.6, ease: "sine.inOut", yoyo: true, repeat: 3 }, 29.2);
      tl.to("#i5w", { opacity: 0, scale: 0.98, duration: 0.5, ease: "power2.inOut" }, 31.4);

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
(ROOT / "intro.html").write_text(head + body)
print("wrote intro.html")
