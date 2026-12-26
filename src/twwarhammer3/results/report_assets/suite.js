// The coordination suite's page, on top of the replay viewer. Runs between replay.js and
// report.js in the one script. It reads data.suite and draws: who controls what in each method,
// who won, every method overlapped on one map and one clock, and one method's full replay.
function suitePage(data, api) {
  const $ = (id) => document.getElementById(id);
  const suite = data.suite,
    page = suite.page;
  // One colour system for the whole page: colour is the controller. Orange stays the enemy's.
  const HUES = {
    all: "#ee8fc4",
    front: "#4aa3e8",
    ranged: "#6cc04a",
    mobile: "#ae83ee",
    scripts: "#95a3ab",
  };
  const SPEED = 12; // battle seconds per second of playback
  const MARGIN_M = 40;
  const NARROW = 760; // report.css's phone width: the maps are taller there
  const order = page.order.filter((arm) => suite.arms[arm]?.completed);
  const rows = data.benchmark_plans.flatMap((plan) => plan.rows);
  const keyOf = new Map(rows.map((row) => [row.output, row.battle_key]));
  const method = (arm) => page.methods[arm];
  const pictures = suite.scenarios;
  const battleOf = new Map(
    Object.values(suite.pictures).flatMap((picture) =>
      picture.battles.map((battle) => [
        keyOf.get(battle.output),
        { ...battle, title: picture.title },
      ]),
    ),
  );
  const battleIn = (name, arm) =>
    suite.pictures[name].battles.find((battle) => battle.arm === arm) || null;
  let scene = null, // the selected battle's decoded recordings, by method
    current = null,
    pair = [], // the methods on the overlap: [solid, outlined]
    time = 0,
    end = 1,
    playing = false,
    last = null,
    moved = false, // whether the reader has played or dragged the clock on this battle
    separate = false,
    ownerFocus = null,
    project = null;

  // The viewer and its run line name the method, not the model every method shares.
  for (const row of rows) {
    const battle = data.battles[row.battle_key];
    if (battle)
      battle.commander = {
        ...battle.commander,
        name: method(row.arm)?.name || row.arm,
        detail: method(row.arm)?.note || "",
        short: "",
      };
  }

  // Who holds a unit in one method: one colour, three colours, or grey for scripts alone.
  const memberHue = (m, member) =>
    !m.models.length ? HUES.scripts : m.models.includes("all") ? HUES.all : HUES[member];
  const memberName = (m, member) =>
    !m.models.length
      ? "Scripts"
      : m.models.includes("all")
        ? m.scripts
          ? "One model, through scripts"
          : "One model"
        : `${page.controllers[member]} ${m.rules ? "rules" : "model"}`;
  // Stable across the overlay, separate maps and Watch. Read the recorded owner, never
  // infer it from a unit's glyph or which wing it occupies (redesign guide: unit identity).
  const OWNER_PREFIX = {
    single: "M",
    tips: "M+",
    commander: "C",
    team: "T",
    gap: "R",
    skills: "S",
    concentrate: "Co",
    rush: "Ch",
    hold: "H",
  };
  const membersOf = (arm) =>
    method(arm).models.includes("all") || !method(arm).models.length ? ["all"] : method(arm).models;
  const ownerOf = (battle, id) =>
    membersOf(battle.arm).includes("all") ? "all" : battle.owners[id];
  function ownerLabel(arm, member) {
    const members = membersOf(arm),
      index = members.indexOf(member);
    return {
      tag: index < 0 ? "?" : OWNER_PREFIX[arm] + (members.length > 1 ? index + 1 : ""),
      name: index < 0 ? "Controller not recorded" : memberName(method(arm), member),
    };
  }
  const focused = (run, id) =>
    !ownerFocus ||
    (ownerFocus.arm === run.battle.arm && ownerFocus.member === ownerOf(run.battle, id));

  function ownerControls(arm) {
    const controls = el("span", null, "suite-owners");
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", `${method(arm).name} controllers`);
    for (const member of membersOf(arm)) {
      const owner = ownerLabel(arm, member),
        chip = button(
          "",
          () => {
            ownerFocus =
              ownerFocus?.arm === arm && ownerFocus.member === member ? null : { arm, member };
            draw();
          },
          "suite-owner",
        );
      chip.dataset.ownerArm = arm;
      chip.dataset.owner = member;
      chip.style.setProperty("--owner-hue", memberHue(method(arm), member));
      chip.setAttribute("aria-label", `${method(arm).name}: highlight ${owner.name}`);
      chip.append(el("b", owner.tag), document.createTextNode(owner.name));
      controls.append(chip);
    }
    return controls;
  }
  // Units carry the replay's signs (marker, replay.js); these stand for the three members' units.
  const KINDS = { front: "infantry", ranged: "missile", mobile: "cavalry" };
  // A sign at a place and size on a map; `solid` fills it.
  function placedMark(entry, side, hue, x, y, size, solid) {
    const mark = marker(entry, side, hue);
    mark.setAttribute("transform", `translate(${x} ${y}) scale(${size})`);
    if (solid) mark.classList.add("filled");
    return mark;
  }
  // The same sign in a line of text; without a kind, the empty frame.
  function swatch(kind, hue, solid = true, side = "friendly") {
    const icon = svg("svg", { viewBox: "-18 -14 36 28", class: "suite-swatch" }),
      mark = placedMark({ glyph: kind || "infantry" }, side, hue, 0, 0, 1, solid);
    if (!kind) mark.replaceChildren(mark.children[0]);
    icon.append(mark);
    return icon;
  }
  const tag = (kind, hue, text, solid, side) => {
    const item = el("span");
    item.append(swatch(kind, hue, solid, side), text);
    return item;
  };

  // Who controls what: the model or models above, the army's units below.
  function picture(arm) {
    const m = method(arm),
      W = 150,
      H = 58,
      units = { front: [18, 34, 50], ranged: [78, 94], mobile: [132] };
    const map = svg("svg", {
      viewBox: `0 0 ${W} ${H}`,
      class: "suite-who",
      role: "img",
      "aria-label": `${m.name}: ${m.note}`,
    });
    const whole = m.models.includes("all");
    const headX = (member) => (whole ? W / 2 : { front: 34, ranged: 86, mobile: 132 }[member]);
    if (m.scripts)
      map.append(
        svg("rect", { x: 10, y: 28, width: W - 20, height: 6, rx: 3, fill: HUES.scripts }),
      );
    for (const [member, xs] of Object.entries(units))
      for (const x of xs) {
        if (m.models.length && !m.scripts)
          map.append(
            svg("line", {
              x1: headX(member),
              y1: 14,
              x2: x,
              y2: 46,
              stroke: memberHue(m, member),
              "stroke-width": 1.5,
              "stroke-dasharray": m.rules ? "3 3" : null,
            }),
          );
        map.append(
          placedMark({ glyph: KINDS[member] }, "friendly", memberHue(m, member), x, 50, 0.52, true),
        );
      }
    if (m.scripts && m.models.length)
      map.append(
        svg("line", { x1: W / 2, y1: 14, x2: W / 2, y2: 30, stroke: HUES.all, "stroke-width": 2 }),
      );
    for (const member of whole ? ["front"] : m.models)
      map.append(
        m.rules
          ? svg("rect", {
              x: headX(member) - 7,
              y: 3,
              width: 14,
              height: 14,
              rx: 2,
              fill: memberHue(m, member),
            })
          : svg("circle", { cx: headX(member), cy: 10, r: 8, fill: memberHue(m, member) }),
      );
    return map;
  }

  function renderGrid() {
    const table = el("table", null, "suite-grid"),
      head = el("tr"),
      body = el("tbody");
    head.append(el("th"));
    for (const arm of order) {
      const cell = el("th");
      const swatch = el("b", method(arm).name);
      cell.append(swatch, picture(arm), el("small", method(arm).note));
      head.append(cell);
    }
    const thead = el("thead");
    thead.append(head);
    for (const name of pictures) {
      const line = el("tr");
      line.dataset.scenario = name;
      const title = el("th"),
        item = suite.pictures[name];
      title.scope = "row";
      // A scenario with no finished battle has nothing to open.
      title.append(
        item.battles.length ? button(item.title, () => choose(name), "suite-link") : item.title,
      );
      line.append(title);
      for (const arm of order) {
        const battle = battleIn(name, arm),
          cell = el("td");
        if (battle) {
          const won = battle.outcome === "won";
          cell.className = won ? "won" : "lost";
          const mark = button(won ? "Won" : "Lost", () => choose(name), "suite-cell");
          mark.title = `${clock(battle.battle_s * 1000)}, broke ${Math.round(battle.taken)}% of the enemy`;
          cell.append(mark);
        } else {
          const none = el("span", "–", "suite-none");
          none.title = rows.some((row) => row.scenario === name && row.arm === arm)
            ? "Cut off before it played"
            : "Not planned";
          cell.append(none);
        }
        line.append(cell);
      }
      body.append(line);
    }
    const foot = el("tfoot"),
      wins = el("tr"),
      cost = el("tr");
    wins.append(el("th", "Won"));
    cost.append(el("th", "A battle costs"));
    for (const arm of order) {
      const row = suite.arms[arm];
      const unresolved = row.unresolved == null ? "" : ` (${row.unresolved} unresolved)`;
      wins.append(el("td", `${row.wins} of ${row.completed}${unresolved}`));
      cost.append(el("td", money((row.usd || 0) + (row.authoring_usd || 0))));
    }
    foot.append(wins, cost);
    table.append(thead, body, foot);
    $("suite-grid").replaceChildren(
      el("p", "Scroll the table sideways for every method.", "suite-scroll"),
      table,
    );
  }

  const able = (u) =>
    u.men > 0 && !(u.state || []).some((s) => s === "routing" || s === "shattered");
  const placed = (u) => Number.isFinite(u.x) && Number.isFinite(u.z);
  // The last recording, not the rounded battle length: the end state must be reachable.
  const lastMoment = (run) => run.frames.at(-1).time_ms / 1000;
  const ending = (run) =>
    `${run.battle.outcome === "won" ? "Won" : "Lost"} ${clock(run.battle.battle_s * 1000)}`;
  const frameAt = (run, t) => {
    if (t * 1000 < run.frames[0].time_ms) return null;
    let low = 0,
      high = run.frames.length - 1;
    while (low < high) {
      const mid = Math.ceil((low + high) / 2);
      if (run.frames[mid].time_ms / 1000 <= t) low = mid;
      else high = mid - 1;
    }
    return run.frames[low];
  };

  // The clock compares elapsed battle time, not equivalent tactical states. Preserve each
  // run's sample time, including missing beginnings and held endings (redesign guide §4).
  function sampleText(run) {
    const frame = frameAt(run, time);
    if (!frame) return `Recording starts ${clockTenths(run.frames[0].time_ms)}`;
    const at = clockTenths(frame.time_ms);
    return time > lastMoment(run) ? `Holding final sample ${at}` : `Recorded ${at}`;
  }

  async function load(name) {
    // Each arm's battle in the grid (battleIn: its first); later repeats of a scenario and arm
    // stay in the JSON (2026-11-08 audit). Owner, 2026-11-13: "First battle everywhere
    // (Recommended)".
    const battles = suite.pictures[name].battles;
    const runs = await Promise.all(
      battles
        .filter((battle, index) => battles.findIndex((b) => b.arm === battle.arm) === index)
        .map(async (battle) => {
          const payload = await api.decode(keyOf.get(battle.output));
          const frames = payload.frames.filter((frame) => frame.friendly.length);
          const roster = new Map(payload.roster.map((entry) => [entry.id, entry]));
          // Each unit's own path: an average over a kind would put a split army where nobody stood.
          const paths = new Map(frames[0].friendly.map((u) => [u.id, []]));
          frames.forEach((frame, index) => {
            if (index % 4) return;
            for (const u of frame.friendly)
              if (able(u) && placed(u))
                paths.get(u.id)?.push({ t: frame.time_ms / 1000, x: u.x, z: u.z });
          });
          const hue = (id) => memberHue(method(battle.arm), battle.owners[id]);
          const { terrain, hills } = payload;
          return { battle, frames, roster, paths, hue, terrain, hills: data.hills?.[hills] };
        }),
    );
    return Object.fromEntries(runs.map((run) => [run.battle.arm, run]));
  }

  // One frame for every map of a battle: where units stood while still fighting, so a rout's
  // run off the map does not shrink the fight. A phone's maps are taller, as they are narrow.
  const tallest = () => (window.innerWidth <= NARROW ? 900 : 480);
  function frameMaps() {
    const points = Object.values(scene).flatMap((run) =>
      run.frames
        .flatMap((frame) => [...frame.friendly, ...frame.enemy])
        .filter(able)
        .filter(placed),
    );
    const xs = points.map((u) => u.x),
      zs = points.map((u) => u.z),
      spanX = Math.max(...xs) - Math.min(...xs) + 2 * MARGIN_M,
      spanZ = Math.max(...zs) - Math.min(...zs) + 2 * MARGIN_M,
      W = 1000,
      top = tallest(),
      H = Math.min(top, Math.max(380, (W * spanZ) / spanX));
    const scale = Math.min(W / spanX, H / spanZ),
      midX = (Math.min(...xs) + Math.max(...xs)) / 2,
      midZ = (Math.min(...zs) + Math.max(...zs)) / 2;
    project = { W, H, x: (x) => W / 2 + (x - midX) * scale, y: (z) => H / 2 - (z - midZ) * scale };
    project.scale = scale;
    project.top = top;
    project.ground = Object.values(scene).find((run) => run.terrain) || {};
  }

  // A map's still ground, under the layer that draw() fills.
  function sheet(map, name) {
    const { W, H, ground } = project;
    map.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const layer = svg("g");
    map.replaceChildren(
      ...groundOf(ground.terrain, ground.hills, project, W, H, `suite-edge-${name}`),
      layer,
    );
    return layer;
  }

  // Screen pixels per map unit, so that marks keep their size on any screen; 0 while hidden.
  const pixelsOf = (layer) => layer.ownerSVGElement.getBoundingClientRect().width / project.W;
  const markSize = (layer) => 0.8 / (pixelsOf(layer) || 1);
  const smallSize = (layer) => 0.45 / (pixelsOf(layer) || 1);

  function drawArmy(layer, run, size, solid, labels = null) {
    const frame = frameAt(run, time);
    if (!frame) return;
    for (const u of frame.enemy.filter((item) => placed(item) && item.men > 0)) {
      const x = project.x(u.x),
        y = project.y(u.z),
        mark = placedMark(run.roster.get(u.id) || {}, "enemy", TEAM.enemy, x, y, size, solid);
      mark.setAttribute("data-enemy", u.id);
      mark.setAttribute("opacity", able(u) ? 0.85 : 0.2);
      layer.append(mark);
      labels?.push({ layer, x, y, bright: false });
    }
    for (const u of frame.friendly.filter((item) => placed(item) && item.men > 0)) {
      const member = ownerOf(run.battle, u.id),
        owner = ownerLabel(run.battle.arm, member),
        bright = focused(run, u.id),
        entry = run.roster.get(u.id) || {},
        x = project.x(u.x),
        y = project.y(u.z),
        mark = placedMark(entry, "friendly", run.hue(u.id), x, y, size, solid);
      mark.setAttribute("data-unit", u.id);
      mark.setAttribute("data-owner", member || "unknown");
      mark.setAttribute("opacity", (able(u) ? 1 : 0.25) * (bright ? 1 : 0.12));
      const name = capital(entry.display || u.id);
      mark.append(
        svg("title", {}, `${method(run.battle.arm).name}, ${name}, ${owner.tag}: ${owner.name}`),
      );
      layer.append(mark);
      labels?.push({ layer, x, y, u, member, tag: owner.tag, bright, solid });
    }
  }

  // As in the full replay's placeLabels, reserve space around actual markers and place
  // short labels in free nearby space. A leader connects displaced tags; units never move.
  function placeOwnerTags(labels) {
    if (!labels.length) return;
    const pixels = pixelsOf(labels[0].layer);
    if (!pixels) return; // hidden comparison layout
    const radius = 11,
      taken = labels.map((l) => [
        l.x * pixels - radius,
        l.y * pixels - radius,
        l.x * pixels + radius,
        l.y * pixels + radius,
      ]),
      overlaps = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
    for (const l of labels) {
      if (!l.bright) continue;
      const x = l.x * pixels,
        y = l.y * pixels,
        width = l.tag.length * 7 + 4;
      let box = null;
      for (let ring = 1; ring <= 8 && !box; ring++) {
        const d = radius + 6 + (ring - 1) * 14;
        const offsets = [
          [0, -d - 7],
          [0, d + 7],
          [d + width / 2, 0],
          [-d - width / 2, 0],
          [d, -d],
          [-d, -d],
          [d, d],
          [-d, d],
        ];
        if (!l.solid) [offsets[0], offsets[1]] = [offsets[1], offsets[0]];
        for (const [dx, dy] of offsets) {
          const next = [x + dx - width / 2, y + dy - 7, x + dx + width / 2, y + dy + 7];
          if (
            next[0] < 1 ||
            next[1] < 1 ||
            next[2] > project.W * pixels - 1 ||
            next[3] > project.H * pixels - 1 ||
            taken.some((other) => overlaps(next, other))
          )
            continue;
          box = next;
          break;
        }
      }
      if (!box) continue; // dense maps still have the controller keys and focus selection
      taken.push(box);
      const tx = (box[0] + box[2]) / 2 / pixels,
        ty = (box[1] + box[3]) / 2 / pixels;
      l.layer.append(
        svg("line", {
          x1: l.x,
          y1: l.y,
          "data-owner-link": l.u.id,
          x2: tx,
          y2: ty,
          stroke: "#c0cbd0",
          "stroke-width": 0.7 / pixels,
          opacity: 0.55,
          "pointer-events": "none",
        }),
      );
      l.layer.append(
        svg(
          "text",
          {
            x: tx,
            y: ty + 4 / pixels,
            "font-size": 11 / pixels,
            class: "suite-owner-tag",
            "data-owner-unit": l.u.id,
            "data-owner": l.member || "unknown",
            opacity: able(l.u) ? 1 : 0.5,
          },
          l.tag,
        ),
      );
    }
  }

  function drawPaths(layer, run, solid) {
    for (const [id, path] of run.paths) {
      const seen = path.filter((p) => p.t <= time);
      if (seen.length > 1)
        layer.append(
          svg("polyline", {
            "data-unit": id,
            points: seen
              .map((p) => `${project.x(p.x).toFixed(1)},${project.y(p.z).toFixed(1)}`)
              .join(" "),
            fill: "none",
            stroke: run.hue(id),
            "stroke-width": 1.8,
            "vector-effect": "non-scaling-stroke",
            "stroke-dasharray": solid ? "none" : "6 5",
            opacity: focused(run, id) ? 0.6 : 0.07,
          }),
        );
    }
  }

  function draw() {
    if (!scene) return;
    for (const chip of document.querySelectorAll(".suite-owner"))
      chip.setAttribute(
        "aria-pressed",
        String(
          ownerFocus?.arm === chip.dataset.ownerArm && ownerFocus.member === chip.dataset.owner,
        ),
      );
    for (const tile of document.querySelectorAll(".suite-tile")) {
      const run = scene[tile.dataset.arm],
        frame = frameAt(run, time);
      const units = frame?.friendly || [],
        left = units.filter(able).reduce((sum, u) => sum + u.men, 0),
        all = units.reduce((sum, u) => sum + (u.men0 || 0), 0);
      const over = time >= lastMoment(run);
      tile.querySelector(".suite-bar").hidden = !frame;
      tile.querySelector(".suite-bar i").style.width = `${all ? (100 * left) / all : 0}%`;
      tile.querySelector("em").textContent = over ? ending(run) : "";
      // The line above the maps speaks for a map that shows its latest second.
      tile.querySelector(".suite-sample").textContent = !frame
        ? sampleText(run)
        : over
          ? `held at ${clockTenths(frame.time_ms)}`
          : "";
      tile.classList.toggle("won", over && run.battle.outcome === "won");
      const layer = tile.layer;
      layer.replaceChildren();
      drawArmy(layer, run, smallSize(layer), true);
    }
    const big = $("suite-big").layer;
    big.replaceChildren();
    const labels = [];
    for (const [index, arm] of [...pair].reverse().entries()) {
      const solid = index === pair.length - 1,
        group = svg("g", { "data-arm": arm });
      big.append(group);
      drawPaths(group, scene[arm], solid);
      drawArmy(group, scene[arm], markSize(big), solid, labels);
    }
    placeOwnerTags(labels);
    for (const item of document.querySelectorAll(".suite-pair [data-arm]")) {
      const run = scene[item.dataset.arm];
      item.querySelector("em").textContent = time >= lastMoment(run) ? ending(run) : "";
      item.querySelector(".suite-sample").textContent = sampleText(run);
    }
    for (const panel of $("suite-separated").children) {
      const run = scene[panel.dataset.arm];
      panel.querySelector(".suite-sample").textContent = sampleText(run);
      panel.querySelector("em").textContent = time >= lastMoment(run) ? ending(run) : "";
      panel.layer.replaceChildren();
      if (separate) {
        const labels = [];
        drawPaths(panel.layer, run, true);
        drawArmy(panel.layer, run, markSize(panel.layer), true, labels);
        placeOwnerTags(labels);
      }
    }
    $("suite-clock").textContent = clock(time * 1000);
    $("suite-time").value = time;
  }

  function tick(now) {
    if (!playing) return;
    if (last != null) time = Math.min(end, time + ((now - last) / 1000) * SPEED);
    last = now;
    draw();
    if (time >= end) return setPlaying(false);
    requestAnimationFrame(tick);
  }

  function setPlaying(on) {
    playing = on;
    last = null;
    $("suite-play").textContent = on ? "Pause" : "Play";
    if (on) {
      if (time >= end || !moved) time = 0;
      moved = true;
      requestAnimationFrame(tick);
    }
  }

  function showPair() {
    const box = $("suite-pair");
    box.replaceChildren();
    pair.forEach((arm, index) => {
      const item = tag(null, "#dfe7ea", method(arm).name, index === 0);
      item.dataset.arm = arm;
      item.classList.add("suite-pair-method");
      item.append(el("em"), el("small", null, "suite-sample"), ownerControls(arm));
      box.append(item);
    });
    box.append(
      el(
        "small",
        "Filled signs are one battle and outlined signs the other, each with its own enemy.",
      ),
    );
    for (const tile of document.querySelectorAll(".suite-tile"))
      tile
        .querySelector(".suite-pick")
        .setAttribute("aria-pressed", String(pair.includes(tile.dataset.arm)));
    // Like RoCo's display_utils.py, keep each execution with its own context; these two
    // panes share a projection and clock, not a world or an inferred counterfactual.
    const panels = pair.map((arm) => {
      const panel = el("section", null, "suite-panel"),
        map = svg("svg", {
          class: "suite-big",
          role: "img",
          "aria-label": `${method(arm).name}: its own army and visible enemies`,
        });
      panel.dataset.arm = arm;
      panel.append(
        el("h3", method(arm).name),
        el("em"),
        el("small", null, "suite-sample"),
        ownerControls(arm),
        map,
      );
      panel.layer = sheet(map, `panel-${arm}`);
      return panel;
    });
    $("suite-separated").replaceChildren(...panels);
    $("suite-separated").classList.toggle("one", pair.length === 1);
  }

  function setLayout(value) {
    separate = value === "separate";
    $("suite-separated").hidden = !separate;
    $("suite-big").toggleAttribute("hidden", separate);
    $("suite-pair").hidden = separate;
    for (const button of $("suite-layout").querySelectorAll("button"))
      button.setAttribute("aria-pressed", String(button.dataset.layout === value));
    if (scene) draw();
  }

  function togglePair(arm) {
    ownerFocus = null;
    if (pair.includes(arm)) {
      if (pair.length > 1) pair = pair.filter((item) => item !== arm);
    } else pair = [...pair, arm].slice(-2);
    showPair();
    draw();
  }

  function renderTiles() {
    const box = $("suite-tiles");
    box.replaceChildren();
    for (const arm of order) {
      if (!scene[arm]) continue;
      const tile = el("div", null, "suite-tile");
      tile.dataset.arm = arm;
      const pick = el("button", null, "suite-pick");
      pick.type = "button";
      const map = svg("svg", { class: "suite-small", role: "img" });
      map.setAttribute(
        "aria-label",
        `${method(arm).name}, latest recorded sample at the comparison time`,
      );
      tile.layer = sheet(map, arm);
      const bar = el("span", null, "suite-bar");
      bar.append(el("i"));
      pick.append(el("b", method(arm).name), el("em"), el("small", null, "suite-sample"), bar, map);
      pick.addEventListener("click", () => togglePair(arm));
      tile.append(
        pick,
        button("Watch the replay", () => watch(arm), "suite-watch"),
      );
      box.append(tile);
    }
  }

  // Whichever way a battle opens, its colours and names come from its own record.
  function paint(key) {
    const battle = battleOf.get(key);
    Viewer.setUnitHue(
      battle ? (id) => memberHue(method(battle.arm), battle.owners[id]) : null,
      battle ? (id) => ownerLabel(battle.arm, ownerOf(battle, id)) : null,
    );
    const legend = $("suite-legend");
    legend.replaceChildren();
    legend.dataset.output = battle?.output || "";
    if (!battle) return;
    const m = method(battle.arm),
      split = m.models.length && !m.models.includes("all");
    legend.append(el("b", `${battle.title}: ${m.name}`));
    for (const member of membersOf(battle.arm))
      legend.append(
        tag(
          split ? KINDS[member] : null,
          memberHue(m, member),
          `${ownerLabel(battle.arm, member).tag} · ${memberName(m, member)}`,
        ),
      );
    legend.append(button("Close", closeWatch, "suite-close"));
  }
  const reveal = () => document.body.classList.add("suite-watching");
  function watch(arm) {
    setPlaying(false);
    reveal();
    return api
      .open(keyOf.get(scene[arm].battle.output), false)
      .then(() => $("watch").scrollIntoView());
  }
  const closeWatch = () => document.body.classList.remove("suite-watching");

  function layoutMaps() {
    frameMaps();
    renderTiles();
    const big = $("suite-big");
    big.layer = sheet(big, "big");
    showPair();
    draw();
  }

  async function choose(name) {
    setPlaying(false);
    ownerFocus = null;
    closeWatch();
    $("suite-page").setAttribute("aria-busy", "true");
    current = name;
    const item = suite.pictures[name];
    for (const line of document.querySelectorAll(".suite-grid tbody tr"))
      line.classList.toggle("current", line.dataset.scenario === name);
    // A scenario without page notes has only its name (suite.scenario_pictures).
    $("suite-question").textContent = item.question ?? "This scenario has no page notes.";
    $("suite-why").textContent = item.why ?? "";
    $("suite-seen").textContent = page.current ? (item.seen ?? "") : "";
    const plan = $("suite-plan");
    plan.replaceChildren();
    if (item.plan.length) plan.append(el("b", "One possible tactic (designer’s suggestion):"));
    for (const part of item.plan) {
      const entry = el("span");
      for (const who of part.who) entry.append(swatch(KINDS[who], HUES[who]));
      entry.append(`${part.who.map((who) => page.controllers[who]).join(", ")}: ${part.job}`);
      plan.append(entry);
    }
    const loaded = await load(name);
    if (current !== name) return;
    scene = loaded;
    if (!Object.keys(scene).length) {
      // Its battles have not started or not finished: no maps from another scenario stay.
      scene = null;
      pair = [];
      $("suite-tiles").replaceChildren(el("p", "No battle has finished in this scenario yet."));
      $("suite-pair").replaceChildren();
      $("suite-separated").replaceChildren();
      $("suite-big").replaceChildren();
      $("suite-page").setAttribute("aria-busy", "false");
      return;
    }
    const lengths = Object.values(scene).map(lastMoment);
    end = Math.ceil(Math.max(...lengths));
    // Open where the battles have already diverged: the moment the first one ended.
    time = Math.ceil(Math.min(...lengths));
    moved = false;
    $("suite-time").max = end;
    // Start on the two most different results; any two can be picked.
    // JUDGEMENT?: Initial pair — Claude, 2026-11-04: show the extremes of enemy broken.
    // A fixed method pair would show a different first comparison; no ranking follows.
    const ranked = Object.values(scene).sort((a, b) => b.battle.taken - a.battle.taken);
    pair = [ranked[0], ranked.at(-1)]
      .map((run) => run.battle.arm)
      .filter((arm, index, all) => all.indexOf(arm) === index);
    layoutMaps();
    $("suite-page").setAttribute("aria-busy", "false");
  }

  function start() {
    document.body.classList.add("is-suite");
    $("page-title").textContent = page.title;
    $("page-dek").textContent = page.dek;
    $("suite-page").hidden = false;
    $("suite-more").hidden = false;
    $("suite-more-body").append($("benchmark-results"));
    const readings = page.readings;
    page.current = readings && readings.plans.join() === page.plans.join();
    if (page.current)
      $("suite-reading").replaceChildren(...readings.lines.map((line) => el("p", line)));
    renderGrid();
    $("suite-key").append(
      tag(null, HUES.all, "One model, whole army"),
      tag(KINDS.front, HUES.front, "Infantry model or rules"),
      tag(KINDS.ranged, HUES.ranged, "Guns model or rules"),
      tag(KINDS.mobile, HUES.mobile, "Knights model or rules"),
      tag(null, HUES.scripts, "Scripts"),
      tag(null, TEAM.enemy, "Enemy", true, "enemy"),
      "Faded: fleeing. Bar: men still fighting",
    );
    $("suite-play").addEventListener("click", () => setPlaying(!playing));
    $("suite-time").addEventListener("input", (event) => {
      setPlaying(false);
      moved = true;
      time = Number(event.target.value);
      draw();
    });
    for (const button of $("suite-layout").querySelectorAll("button"))
      button.addEventListener("click", () => setLayout(button.dataset.layout));
    window.addEventListener("resize", () => {
      if (scene) project.top === tallest() ? draw() : layoutMaps();
    });
    document.title = `${page.title} WH3 coordination suite`;
    // The first scenario with a finished battle; with none yet, the first says so.
    return choose(pictures.find((name) => suite.pictures[name].battles.length) || pictures[0]);
  }

  api.paint = paint;
  api.reveal = reveal;
  return { start };
}
