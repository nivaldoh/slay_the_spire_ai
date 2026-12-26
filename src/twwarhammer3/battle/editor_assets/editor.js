/* The battle editor's page. One plain object, `battle`, holds what is being edited; every change
   goes through `change`, which keeps undo steps, redraws and asks the server to check. Places are
   battle metres (x east, z north) and bearings are degrees clockwise from north, as the game and
   every scenario file use them; the map draws north up, so a screen y is -z. */
"use strict";

const SIDES = ["player", "enemy"];
const GROUPS = { player: "friendly", enemy: "enemy" };
const SIDE_NAMES = { player: "Your army", enemy: "Enemy army" };
const HANDLED = new Set(["name", "family", "tests", "brief", "status", "split", "scenario_version",
  "battle_type", "attacker", "map", "expect", "player", "enemy", "deployment",
  "behaviour_defaults", "siege_equipment", "siege_assault"]);
// Settings that name units by their place in one army's list, so they fit only that list.
const BOUND = { reserve: ["enemy", "held-back units"],
  communication: ["player", "captains' groups"] };
const PIECES = { battering_ram: "Rams", siege_tower_15m: "Siege towers" };
// Domination and survival need reinforcing armies, which the editor cannot make.
const TYPE_NAMES = { classic: "Land battle", conquest: "Conquest", ambush: "Ambush",
  river_crossing_battle: "Chokepoint", underground_intercept: "Underground",
  unfortified_settlement: "Minor settlement", siege: "Siege" };

const $ = (id) => document.getElementById(id);
let lobby; // what the game offers, from /api/start
let battle; // what is being edited
let ground = null; // the chosen map's edge, hills and bad ground
let chosen = new Set(); // selected unit ids
let found = []; // problems from the last check
let view = { x: 0, z: 0, wide: 1150 }; // map centre and width in metres
let past = [];
let future = [];
let nextId = 1;
let trayFor = null;

/* Small helpers */

function make(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (key === "class") node.className = value;
    else if (value === true) node.setAttribute(key, "");
    else if (value !== false && value != null) node.setAttribute(key, value);
  }
  node.append(...children.flat().filter((child) => child != null));
  return node;
}

function draw(tag, attributes = {}, ...children) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  node.append(...children.filter((child) => child != null));
  return node;
}

/** Replace what a node holds, skipping absent children. */
function fill(node, ...children) {
  node.replaceChildren(...children.flat(2).filter((child) => child != null));
}

const count = (value) => value.toLocaleString("en-GB");
const round = (value) => Math.round(value * 10) / 10;
const turn = (degrees) => round(((degrees % 360) + 360) % 360) % 360;
const clone = (value) => JSON.parse(JSON.stringify(value));

async function ask(path, body) {
  const reply = await fetch(path, body && {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const data = await reply.json();
  if (!reply.ok) throw Object.assign(new Error(data.error), data);
  return data;
}

let toastTimer;
function say(text) {
  $("toast").textContent = text;
  $("toast").hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => ($("toast").hidden = true), 5200);
}

/* The battle being edited, and the scenario it stands for */

function emptyBattle() {
  const map = "battle_preset_qb_wh2_dlc17_taurox_rune_tortured_axes";
  return {
    name: "", family: "", tests: "", brief: "", type: "classic", attacker: "player", map,
    expect: clone(lobby.expect), stances: true, siege: {}, storm: false, extra: {}, lost: [],
    armies: {
      player: emptyArmy("wh_main_sc_emp_empire", "wh_main_emp_empire"),
      enemy: emptyArmy("wh_main_sc_grn_greenskins", "wh_main_grn_greenskins"),
    },
  };
}

function emptyArmy(race, faction) {
  return { race, faction, placed: true, units: [], extra: {} };
}

function fromScenario({ scenario, name, editable }) {
  const opened = {
    name: editable ? name : "", source: name, family: scenario.family || "",
    tests: scenario.tests || "", brief: scenario.brief || "",
    type: scenario.battle_type || "classic", map: scenario.map, expect: clone(scenario.expect),
    attacker: scenario.attacker || (scenario.expect.player_defends ? "enemy" : "player"),
    stances: scenario.behaviour_defaults === true,
    siege: Object.fromEntries(Object.entries(scenario.siege_equipment || {})
      .map(([key, number]) => [key.slice(4), number])), // "emp_battering_ram"
    storm: scenario.siege_assault === true,
    extra: Object.fromEntries(Object.entries(scenario).filter(([key]) => !HANDLED.has(key))),
    lost: [],
    armies: {},
  };
  for (const side of SIDES) {
    const army = scenario[side];
    const places = clone((scenario.deployment || {})[GROUPS[side]] || []);
    const taken = new Set();
    const units = (army.units || []).map((card, index) => {
      const mount = (army.mounts || {})[index] || null;
      const slot = places.findIndex((place, at) =>
        !taken.has(at) && place.type === (mount || card));
      taken.add(slot);
      const { x, z, bearing, width } = places[slot] || {};
      return { id: nextId++, card, mount, rank: (army.experience || {})[index] || 0,
        slot: slot < 0 ? null : slot, place: slot < 0 ? null : { x, z, bearing, width } };
    });
    const { subculture, faction, units: _, mounts, experience, ...extra } = army;
    opened.armies[side] = { race: subculture, faction, placed: places.length > 0, units, extra };
  }
  return opened;
}

function toScenario() {
  const scenario = { ...battle.extra };
  for (const key of ["family", "tests", "brief"]) if (battle[key]) scenario[key] = battle[key];
  scenario.battle_type = battle.type;
  scenario.attacker = battle.attacker;
  scenario.map = battle.map;
  scenario.expect = { ...battle.expect, battle_type: lobby.engine_types[battle.type],
    player_defends: battle.attacker === "enemy" };
  if (battle.stances) scenario.behaviour_defaults = true;
  if (battle.type === "siege") {
    // Always written: without it the lobby keeps whatever the last siege there had.
    const race = lobby.siege[battle.armies[battle.attacker].race];
    scenario.siege_equipment = Object.fromEntries(Object.keys(PIECES)
      .filter((piece) => race && battle.siege[piece])
      .map((piece) => [`${race}_${piece}`, battle.siege[piece]]));
    scenario.private_record = true; // the check of that equipment reads it
    if (battle.storm && battle.attacker === "player") scenario.siege_assault = true;
  }
  const deployment = {};
  for (const side of SIDES) {
    const army = battle.armies[side];
    const units = inOrder(side);
    const { lord, ...extra } = army.extra;
    const declared = { subculture: army.race, faction: army.faction, ...extra,
      units: units.map((unit) => unit.card) };
    if (units.length && !isLord(side, units[0])) declared.lord = false;
    else if (lord === true) declared.lord = true;
    const mounts = {};
    const experience = {};
    units.forEach((unit, index) => {
      if (unit.mount) mounts[index] = unit.mount;
      if (unit.rank) experience[index] = unit.rank;
    });
    if (Object.keys(mounts).length) declared.mounts = mounts;
    if (Object.keys(experience).length) declared.experience = experience;
    scenario[side] = declared;
    if (army.placed && units.length) {
      // Keep an opened battle's own order: a reserve profile names these rows by number.
      deployment[GROUPS[side]] = inRows(side).map((unit) => ({ type: unit.mount || unit.card,
        x: round(unit.place.x), z: round(unit.place.z), bearing: turn(unit.place.bearing),
        width: round(unit.place.width) }));
    }
  }
  if (Object.keys(deployment).length) scenario.deployment = deployment;
  return scenario;
}

const roster = (side) => {
  const army = battle.armies[side];
  return lobby.rosters[army.extra.recruitment_faction || army.faction] || {};
};
const isLord = (side, unit) => Boolean((roster(side)[unit.card] || {}).lord);
const inOrder = (side) =>
  [...battle.armies[side].units].sort((a, b) => isLord(side, b) - isLord(side, a));
/** Units in the order of an opened battle's placed rows, new ones last. */
const inRows = (side) =>
  inOrder(side).sort((a, b) => (a.slot ?? 1e6) - (b.slot ?? 1e6));
const facts = (unit) => lobby.units[unit.mount || unit.card] || {
  name: unit.card, cost: 0, men: 1, spacing: [0, 0], ranks: 1, range: 0, speed: 0, caste: "" };
const cost = (side) => battle.armies[side].units.reduce((sum, unit) => sum + facts(unit).cost, 0);
const scaleNow = () => battle.expect.unit_scale;
const depth = (unit) => unitDepth(facts(unit), scaleNow(), unit.place.width);

function everyUnit() {
  return SIDES.flatMap((side) => battle.armies[side].units.map((unit) => ({ side, unit })));
}
const picked = () => everyUnit().filter(({ unit }) => chosen.has(unit.id));

/* Changes, undo and checks */

function change(edit, { step = true } = {}) {
  if (step) {
    past.push(JSON.stringify(battle));
    if (past.length > 200) past.shift();
    future = [];
  }
  const before = SIDES.map(rowsOf);
  edit();
  for (const [key, [side, what]] of Object.entries(BOUND)) {
    if (battle.extra[key] && rowsOf(side) !== before[SIDES.indexOf(side)]) {
      delete battle.extra[key];
      if (key === "reserve") delete battle.extra.reserve_information;
      battle.lost.push(what);
    }
  }
  refresh();
}

/** What a setting bound to an army's placed rows depends on: which unit stands in each. */
function rowsOf(side) {
  const { placed } = battle.armies[side];
  return placed ? inRows(side).map((unit) => unit.mount || unit.card).join() : "";
}

function travel(from, to) {
  if (!from.length) return;
  to.push(JSON.stringify(battle));
  const { map, name, family, tests, brief } = battle;
  // Undo is for the battle on the map. Its name and texts belong to the save.
  battle = { ...JSON.parse(from.pop()), name, family, tests, brief };
  if (battle.map !== map) loadMap();
  refresh();
}

/** Redraw panels and give the focus back to the control that had it, by its data-key. */
function redraw(...draws) {
  const key = document.activeElement?.dataset?.key;
  for (const one of draws) one();
  if (!key || document.activeElement?.dataset?.key === key) return;
  const again = document.querySelector(`[data-key="${key}"]`);
  again?.focus({ preventScroll: true });
  if (again?.type === "number") again.select();
}

let checking;
let checkNumber = 0;
function refresh() {
  redraw(drawArmies, drawMap, drawUnit, drawBar);
  clearTimeout(checking);
  checking = setTimeout(async () => {
    const number = ++checkNumber;
    try {
      const reply = await ask("/api/check", { scenario: toScenario() });
      if (number !== checkNumber) return;
      found = reply.problems;
    } catch (error) {
      found = [{ level: "error", text: `The check could not run: ${error.message}` }];
    }
    redraw(drawProblems, drawArmies, drawMap);
  }, 250);
}

function start(next, note) {
  battle = next;
  chosen = new Set();
  past = [];
  future = [];
  closeTray();
  loadMap().then(fit);
  refresh();
  if (note) say(note);
}

/** The unit a problem names: armies are numbered with the lord first, places in file order. */
function problemUnit(problem) {
  if (!problem.side || problem.unit == null) return null;
  const placed = /stands|overlaps/.test(problem.text);
  return (placed ? inRows : inOrder)(problem.side)[problem.unit];
}

/* Top bar and settings */

function drawBar() {
  $("title").textContent = battle.name
    || (battle.source ? `Copy of ${battle.source}` : "New battle");
  const e = battle.expect;
  $("settings").textContent = [
    battle.attacker === "player" ? "You attack" : "You defend",
    e.time_limit_s ? `${e.time_limit_s / 60} minutes` : "No timer",
    e.funds_amount ? `${count(e.funds_amount)} funds` : null,
    `${lobby.difficulties[e.difficulty] || e.difficulty} AI`,
  ].filter(Boolean).join(", ");
  $("undo").disabled = !past.length;
  $("redo").disabled = !future.length;
  $("pick").textContent = (lobby.maps[battle.map] || {}).name || "Choose a map";
}

function options(values, current) {
  return values.map(([value, label]) =>
    make("option", { value, selected: String(value) === String(current) }, label));
}

function openSettings() {
  const e = battle.expect;
  const form = $("options-form");
  const field = (label, control) => [make("span", {}, label), control];
  const number = (name, value, step, min) =>
    make("input", { type: "number", name, value, step, min });
  const carried = [...Object.keys(battle.extra),
    ...SIDES.flatMap((side) => Object.keys(battle.armies[side].extra)
      .filter((key) => key !== "lord"))];
  fill(form,
    make("h2", {}, "Battle settings"),
    make("div", { class: "form" },
      field("Who attacks", make("select", { name: "attacker" },
        options([["player", "You"], ["enemy", "The enemy"]], battle.attacker))),
      field("Time limit", make("select", { name: "time_limit_s" },
        options([...(e.time_limit_s ? [] : [["", "No timer"]]),
          ...lobby.timers.map((s) => [s, `${s / 60} minutes`])], e.time_limit_s ?? ""))),
      field("Funds for each army", number("funds_amount", e.funds_amount, 500, 500)),
      field("AI difficulty", make("select", { name: "difficulty" },
        options(Object.entries(lobby.difficulties), e.difficulty))),
      field("AI stat modifier", number("ai_stats_modifier", e.ai_stats_modifier, 0.05, 0.05)),
      field("Unit size", make("select", { name: "unit_scale" },
        options([[0.25, "Small"], [0.5, "Normal"], [0.75, "Large"], [1, "Ultra"]],
          e.unit_scale))),
      make("label", { class: "wide" },
        make("input", { type: "checkbox", name: "realism", checked: e.realism }),
        "Battle realism mode"),
      make("label", { class: "wide" },
        make("input", { type: "checkbox", name: "stances", checked: battle.stances }),
        "Start with fire at will on, skirmish and guard off, and check both armies' stances"),
      battle.type === "siege" ? siegeFields(field, number) : null,
      carried.length ? make("p", { class: "wide" },
        `This battle also carries ${carried.join(", ")}. The editor keeps them as they are; `
        + "change them in the scenario file.") : null),
    make("div", { class: "ends" }, cancel("options"),
      make("button", { value: "ok", class: "main" }, "Apply settings")));
  $("options").returnValue = "";
  $("options").showModal();
}

/** Closes a dialog without its answer. Not a submit button: Enter presses the first of those. */
const cancel = (dialog) =>
  make("button", { type: "button", onclick: () => $(dialog).close("") }, "Cancel");

function siegeFields(field, number) {
  const race = lobby.siege[battle.armies[battle.attacker].race];
  return [
    ...Object.entries(PIECES).flatMap(([piece, title]) => {
      const box = number(piece, battle.siege[piece] || 0, 1, 0);
      box.max = lobby.siege_caps[`${race}_${piece}`] || 0;
      box.disabled = !race;
      return field(`${title} the attacker brings`, box);
    }),
    make("label", { class: "wide" },
      make("input", { type: "checkbox", name: "storm", checked: battle.storm }),
      "If you attack: your side can order attacks on gates, walls and towers"),
  ];
}

function applySettings() {
  if ($("options").returnValue !== "ok") return;
  const data = new FormData($("options-form"));
  change(() => {
    battle.attacker = data.get("attacker");
    battle.stances = data.has("stances");
    if (battle.type === "siege") {
      battle.storm = data.has("storm");
      for (const piece of Object.keys(PIECES)) battle.siege[piece] = Number(data.get(piece) || 0);
    }
    Object.assign(battle.expect, {
      time_limit_s: Number(data.get("time_limit_s")) || null, difficulty: data.get("difficulty"),
      funds: "funds_custom", funds_amount: Number(data.get("funds_amount")),
      ai_stats_modifier: Number(data.get("ai_stats_modifier")),
      unit_scale: Number(data.get("unit_scale")), realism: data.has("realism"),
    });
  });
}

/* Armies */

function cardImage(card) {
  return make("img", { src: `/card/${card}`, alt: "", loading: "lazy",
    onerror: (event) => event.target.replaceWith(make("em", {}, (lobby.units[card] || {}).name)) });
}

function drawArmies() {
  const wrong = new Set(found.filter((p) => p.level === "error").map(problemUnit)
    .filter(Boolean).map((unit) => unit.id));
  for (const side of SIDES) {
    const army = battle.armies[side];
    const spent = cost(side);
    const funds = battle.expect.funds_amount;
    const men = army.units.reduce((sum, unit) => sum + menAt(facts(unit), scaleNow()), 0);
    const race = lobby.races[army.race] || { factions: {} };
    const byName = (a, b) => a[1].localeCompare(b[1]);
    fill(document.querySelector(`.army[data-side=${side}]`),
      make("h2", {}, SIDE_NAMES[side]),
      make("div", { class: "pickers" },
        make("select", { "aria-label": "Race", "data-key": `race-${side}`,
          onchange: (event) => setRace(side, event.target.value) },
        options(Object.entries(lobby.races).map(([key, r]) => [key, r.name]).sort(byName),
          army.race)),
        make("select", { "aria-label": "Faction", "data-key": `faction-${side}`,
          onchange: (event) => setFaction(side, event.target.value) },
        options(Object.entries(race.factions).sort(byName), army.faction))),
      make("div", { class: "purse" },
        make("span", { class: funds && spent > funds ? "over" : "" },
          make("b", {}, count(spent)), funds ? ` of ${count(funds)} funds` : " in units"),
        funds ? make("meter", { min: 0, max: funds, high: funds, value: Math.min(spent, funds) })
          : null,
        make("span", {}, `${army.units.length} of ${lobby.limit} units, ${count(men)} men`)),
      make("div", { class: "cards" }, inOrder(side).map((unit) => make("button", {
        type: "button", title: facts(unit).name, "data-key": `card-${unit.id}`,
        class: `card${chosen.has(unit.id) ? " on" : ""}${wrong.has(unit.id) ? " wrong" : ""}`,
        "aria-pressed": String(chosen.has(unit.id)),
        "aria-label": facts(unit).name,
        onclick: (event) => select([unit.id], event.shiftKey || event.ctrlKey),
      }, cardImage(unit.mount || unit.card),
      make("span", {}, unit.rank ? `rank ${unit.rank}` : count(menAt(facts(unit), scaleNow())))))),
      army.units.length ? null : make("p", { class: "hint" },
        "No units yet. Add some, then drag them on the map."),
      make("div", { class: "deeds" },
        make("button", { type: "button", "data-key": `add-${side}`,
          onclick: () => openTray(side) }, "Add units"),
        make("button", { type: "button", "data-key": `line-${side}`,
          disabled: !army.units.length || !army.placed,
          onclick: () => change(() => arrange(side)) }, "Line up"),
        make("button", { type: "button", disabled: !army.units.length,
          onclick: () => {
            select(battle.armies[side].units.map((unit) => unit.id));
            svg.focus({ preventScroll: true });
          } }, "Select all")),
      make("label", {}, make("input", { type: "checkbox", checked: army.placed,
        "data-key": `placed-${side}`,
        onchange: (event) => change(() => {
          const now = battle.armies[side]; // a line gesture replaces the battle under this panel
          now.placed = event.target.checked;
          if (now.placed) now.units.forEach((unit) => (unit.place ??= freePlace(side, unit)));
        }) }), "Start where I put them"),
      army.placed ? null : make("p", { class: "hint" }, "The game places this army itself."));
  }
}

function setRace(side, race) {
  const factions = Object.entries(lobby.races[race].factions);
  // The race's main faction has the widest roster.
  const size = ([key]) => Object.keys(lobby.rosters[key] || {}).length;
  const best = factions.reduce((a, b) => (size(b) > size(a) ? b : a))[0];
  change(() => {
    Object.assign(battle.armies[side], { race, faction: best, units: [] });
    delete battle.armies[side].extra.recruitment_faction;
  });
  if (trayFor === side) openTray(side);
}

function setFaction(side, faction) {
  change(() => {
    battle.armies[side].faction = faction;
    delete battle.armies[side].extra.recruitment_faction;
  });
  if (trayFor === side) openTray(side);
}

/* The tray of units to add */

function openTray(side) {
  const tray = $("tray");
  const keep = trayFor === side ? tray.querySelector("input[type=search]")?.value || "" : "";
  const opening = tray.hidden;
  trayFor = side;
  tray.hidden = false;
  tray.classList.toggle("foe", side === "enemy");
  const search = make("input", { type: "search", placeholder: "Search units", value: keep,
    oninput: () => stock() });
  const extended = make("input", { type: "checkbox", onchange: () => stock() });
  const shelf = make("div");
  tray.replaceChildren(make("div", { class: "filters" },
    make("h2", {}, side === "player" ? "Add to your army" : "Add to the enemy army"), search,
    make("label", {}, extended, "Extended roster"),
    make("button", { type: "button", onclick: closeTray }, "Done")), shelf);
  const ridden = new Set(Object.values(lobby.mounts).flat());
  function stock() {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const offered = Object.entries(roster(side)).filter(([card, flags]) => lobby.units[card]
      && !ridden.has(card) && (extended.checked || !flags.extended)
      && words.every((word) => lobby.units[card].name.toLowerCase().includes(word)));
    shelf.replaceChildren(...Object.entries(lobby.groups).flatMap(([group, title]) => {
      const cards = offered.filter(([card]) => lobby.units[card].group === group)
        .sort((a, b) => lobby.units[a[0]].cost - lobby.units[b[0]].cost
          || lobby.units[a[0]].name.localeCompare(lobby.units[b[0]].name));
      return cards.length ? [make("h3", {}, title), make("div", { class: "stock" },
        cards.map(([card]) => stockCard(side, card)))] : [];
    }));
    if (!shelf.childElementCount) shelf.append(make("p", {}, "No unit of this faction matches."));
  }
  stock();
  if (opening) tray.scrollIntoView({ block: "nearest" }); // on a phone the map is far above
}

function stockCard(side, card) {
  const unit = lobby.units[card];
  const detail = unit.men > 1 ? `${count(menAt(unit, scaleNow()))} men` : "single";
  return make("button", { type: "button", title: `Add ${unit.name}`,
    onclick: () => addUnit(side, card) }, cardImage(card), make("b", {}, unit.name),
  make("small", {}, `${count(unit.cost)}, ${detail}${unit.range ? `, ${unit.range} m` : ""}`));
}

function closeTray() {
  trayFor = null;
  $("tray").hidden = true;
}

function addUnit(side, card) {
  const army = battle.armies[side];
  const lord = Boolean(roster(side)[card].lord);
  if (lord && army.units.some((unit) => isLord(side, unit))) {
    change(() => {
      const old = army.units.find((unit) => isLord(side, unit));
      Object.assign(old, { card, mount: null });
    });
    return say("An army has one lord, so this one replaced the last.");
  }
  if (army.units.length >= lobby.limit) return say(`An army holds ${lobby.limit} units.`);
  change(() => {
    const unit = { id: nextId++, card, mount: null, rank: 0, slot: null, place: null };
    unit.place = freePlace(side, unit);
    army.units.push(unit);
    chosen = new Set([unit.id]);
  });
}

/* Places: a free spot, a battle line, a drawn line */

/** Where an army stands and faces: at its first unit, or 125 m from the middle to start with. */
function stance(side) {
  const first = battle.armies[side].units.find((unit) => unit.place && !isLord(side, unit));
  if (first) return { ...first.place };
  const { x, z } = middle();
  return side === "player" ? { x, z: z - 125, bearing: 0 } : { x, z: z + 125, bearing: 180 };
}

/** The middle of an army's line, for lining it up again where it stands. */
function centre(side) {
  const own = battle.armies[side].units.filter((unit) => unit.place && !isLord(side, unit));
  const mean = (key) => own.reduce((sum, unit) => sum + unit.place[key], 0) / own.length;
  return own.length ? { ...stance(side), x: mean("x"), z: mean("z") } : stance(side);
}

function middle() {
  const b = ground && ground.bounds;
  return b ? { x: (b.min_x + b.max_x) / 2, z: (b.min_z + b.max_z) / 2 } : { x: 0, z: 0 };
}

const axes = (bearing) => {
  const angle = (bearing * Math.PI) / 180;
  return { ahead: [Math.sin(angle), Math.cos(angle)], right: [Math.cos(angle), -Math.sin(angle)] };
};

function offset(from, across, back) {
  const { ahead, right } = axes(from.bearing);
  return { x: from.x + right[0] * across - ahead[0] * back,
    z: from.z + right[1] * across - ahead[1] * back, bearing: from.bearing };
}

/** Whether a unit would stand on another one, on bad ground or off the field. */
function taken(place, deep, except) {
  const corner = (width, height) => Math.hypot(width, height) / 2;
  if (badGround(place.x, place.z)) return true;
  return everyUnit().some(({ unit }) => {
    if (unit.id === except || !unit.place) return false;
    const { ahead, right } = axes(unit.place.bearing);
    const [dx, dz] = [place.x - unit.place.x, place.z - unit.place.z];
    const same = Math.abs(Math.sin(((place.bearing - unit.place.bearing) * Math.PI) / 180)) < 0.1;
    if (!same) {
      return Math.hypot(dx, dz)
        < corner(unit.place.width, depth(unit)) + corner(place.width, deep);
    }
    return Math.abs(dx * right[0] + dz * right[1]) < (unit.place.width + place.width) / 2 + 3
      && Math.abs(dx * ahead[0] + dz * ahead[1]) < (depth(unit) + deep) / 2 + 3;
  });
}

function badGround(x, z) {
  const grid = ground && ground.blocked;
  const edge = ground && ground.bounds;
  if (edge && (x < edge.min_x || x > edge.max_x || z < edge.min_z || z > edge.max_z)) return true;
  if (!grid) return false;
  const at = (value, start) => Math.floor((value - start) / grid.cell_m + 0.5);
  return (grid.rows[at(z, grid.z0)] || "")[at(x, grid.x0)] === "#";
}

/** The nearest free spot in line with the army, on alternate sides, then in rows behind. */
function freePlace(side, unit) {
  const from = stance(side);
  const width = usualWidth(facts(unit), scaleNow());
  const deep = unitDepth(facts(unit), scaleNow(), width);
  for (let row = 0; row < 8; row++) {
    for (let step = 0; step < 60; step++) {
      const across = (step % 2 ? 1 : -1) * Math.ceil(step / 2) * 6;
      const at = offset(from, across, row * 30);
      const place = { x: round(at.x), z: round(at.z), bearing: from.bearing, width };
      if (!taken(place, deep, unit.id)) return place;
    }
  }
  return { x: round(from.x), z: round(from.z), bearing: from.bearing, width };
}

/** A plain battle line: foot in front, shooters behind, horse on the wings, guns at the back. */
function arrange(side) {
  const army = battle.armies[side];
  const from = centre(side);
  const rows = { front: [], shoot: [], wings: [], guns: [], lead: [] };
  for (const unit of army.units) {
    const kind = unitKind(facts(unit));
    const row = { infantry: "front", monster: "front", missile: "shoot", artillery: "guns",
      lord: "lead", hero: "lead" }[kind] || "wings";
    rows[row].push(unit);
  }
  if (!rows.front.length) [rows.front, rows.shoot] = [rows.shoot, []];
  const width = (unit) => usualWidth(facts(unit), scaleNow());
  const span = (units) => units.reduce((sum, unit) => sum + width(unit) + 5, -5);
  const lay = (units, left, back) => {
    for (const unit of units) {
      const at = offset(from, left + width(unit) / 2, back);
      unit.place = { x: round(at.x), z: round(at.z), bearing: from.bearing, width: width(unit) };
      left += width(unit) + 5;
    }
  };
  const front = Math.max(span(rows.front), 0);
  lay(rows.front, -front / 2, 0);
  lay(rows.shoot, -span(rows.shoot) / 2, 28);
  lay(rows.lead, -span(rows.lead) / 2, 52);
  lay(rows.guns, -span(rows.guns) / 2, 76);
  const half = Math.ceil(rows.wings.length / 2);
  const [left, right] = [rows.wings.slice(0, half), rows.wings.slice(half)];
  lay(left, -front / 2 - 14 - span(left), 0);
  lay(right, front / 2 + 14, 0);
}

/** The game's own gesture: a line drawn from left flank to right flank sets place, width and
    facing. Several units share the line in their present left-to-right order. */
function formLine(units, from, to) {
  const [dx, dz] = [to.x - from.x, to.z - from.z];
  const length = Math.hypot(dx, dz);
  if (!units.length || length < 5) return;
  const bearing = turn((Math.atan2(-dz, dx) * 180) / Math.PI);
  const across = [dx / length, dz / length];
  const order = [...units].sort((a, b) =>
    (a.place.x - b.place.x) * across[0] + (a.place.z - b.place.z) * across[1]);
  const gap = units.length > 1 ? 4 : 0;
  const width = Math.max((length - gap * (order.length - 1)) / order.length, 5);
  order.forEach((unit, index) => {
    const along = width / 2 + index * (width + gap);
    unit.place = { x: round(from.x + across[0] * along), z: round(from.z + across[1] * along),
      bearing, width: round(width) };
  });
}

/* The map */

const svg = $("map");
let pixel = 1; // metres a screen pixel covers

async function loadMap() {
  const key = battle.map;
  ground = null;
  drawBar();
  try {
    const answer = await ask(`/api/map?key=${encodeURIComponent(key)}`);
    if (battle.map !== key) return;
    ground = answer;
  } catch {
    ground = { bounds: null, hills: null, blocked: null, recorded: false,
      sure: true };
  }
  drawMap();
  drawProblems(); // its notes are about the ground, and a check can answer first
}

function fit() {
  const b = (ground && ground.bounds) || { min_x: -512, max_x: 512, min_z: -512, max_z: 512 };
  const box = svg.getBoundingClientRect();
  const [wide, high] = [b.max_x - b.min_x, b.max_z - b.min_z];
  view = { x: (b.min_x + b.max_x) / 2, z: (b.min_z + b.max_z) / 2,
    wide: Math.max(wide, (high * box.width) / Math.max(box.height, 1)) * 1.04 };
  drawMap();
}

function toMap(event) {
  const box = svg.getBoundingClientRect();
  return { x: view.x + (event.clientX - box.left - box.width / 2) * pixel,
    z: view.z - (event.clientY - box.top - box.height / 2) * pixel };
}

let backdrop = "";
function drawMap() {
  const box = svg.getBoundingClientRect();
  if (!box.width) return;
  pixel = view.wide / box.width;
  const high = box.height * pixel;
  svg.setAttribute("viewBox",
    `${view.x - view.wide / 2} ${-view.z - high / 2} ${view.wide} ${high}`);
  const key = `${battle.map}|${Boolean(ground)}|${$("show-bad").checked}`;
  if (key !== backdrop || !svg.querySelector(".land")) {
    svg.replaceChildren(drawLand(), draw("g", { class: "live" }));
    backdrop = key;
  }
  const live = svg.querySelector(".live");
  const wrong = new Set(found.map(problemUnit).filter(Boolean).map((unit) => unit.id));
  const parts = [];
  if ($("show-range").checked) {
    for (const { unit } of picked()) {
      if (unit.place && facts(unit).range) {
        parts.push(draw("circle", { class: "reach", cx: unit.place.x, cy: -unit.place.z,
          r: facts(unit).range }));
      }
    }
  }
  for (const side of SIDES) {
    if (!battle.armies[side].placed) continue;
    for (const unit of battle.armies[side].units) {
      if (unit.place) parts.push(drawPiece(side, unit, wrong.has(unit.id)));
    }
  }
  live.replaceChildren(...parts, ...drawGrips());
  drawScale(box.width);
}

function drawLand() {
  const land = draw("g", { class: "land" });
  if (!ground) return land;
  if (ground.hills) {
    const h = ground.hills;
    land.append(draw("image", { href: `/hills/${battle.map}`, x: h.x, y: -(h.z + h.height),
      width: h.width, height: h.height, preserveAspectRatio: "none" }));
  }
  if (ground.blocked && $("show-bad").checked) {
    const { x0, z0, cell_m: cell, rows } = ground.blocked;
    const path = rows.flatMap((row, r) => [...row].map((mark, c) => (mark === "#"
      ? `M${x0 + c * cell - cell / 2} ${-(z0 + r * cell + cell / 2)}h${cell}v${cell}h${-cell}z`
      : ""))).join("");
    land.append(draw("path", { class: "bad-ground", d: path }));
  }
  if (ground.bounds) {
    const b = ground.bounds;
    land.append(draw("rect", { class: "edge", x: b.min_x, y: -b.max_z,
      width: b.max_x - b.min_x, height: b.max_z - b.min_z }));
  }
  return land;
}

function drawPiece(side, unit, wrong) {
  const { x, z, bearing, width } = unit.place;
  const deep = depth(unit);
  const kind = unitKind(facts(unit));
  const piece = draw("g", {
    class: `unit ${side}${chosen.has(unit.id) ? " on" : ""}${wrong ? " wrong" : ""}`,
    "data-id": unit.id, transform: `translate(${x} ${-z})` });
  const size = Math.min(Math.max(1.0 / Math.sqrt(pixel), 0.72), 1.35) * pixel;
  // The sign sits behind the unit so that the front edge stays clear.
  const back = { x: -axes(bearing).ahead[0], y: axes(bearing).ahead[1] };
  const away = deep / 2 + 11 * size;
  piece.append(
    draw("title", {}, facts(unit).name),
    draw("g", { transform: `rotate(${bearing})` },
      draw("rect", { class: "box", x: -width / 2, y: -deep / 2, width, height: deep }),
      draw("path", { class: "front", d: `M${-width / 2} ${-deep / 2}H${width / 2}M0 ${-deep / 2}`
        + `v${-7 * pixel}` })),
    draw("g", { class: "sign",
      transform: `translate(${back.x * away} ${back.y * away}) scale(${size})` },
    draw("rect", { x: -13, y: -9, width: 26, height: 18, rx: 1.5 }),
    draw("path", { d: UNIT_SIGNS[kind], class: FILLED_SIGNS.has(kind) ? "solid" : "" })));
  return piece;
}

function drawGrips() {
  const units = picked().filter(({ side, unit }) => unit.place && battle.armies[side].placed);
  if (units.length !== 1) return [];
  const { side, unit } = units[0];
  const { ahead, right } = axes(unit.place.bearing);
  const { x, z, width } = unit.place;
  const reach = depth(unit) / 2 + 34 * pixel;
  const grip = (name, ax, az, label) => draw("circle", { class: "grip", "data-grip": name,
    cx: x + ax, cy: -(z + az), r: 6 * pixel, "stroke-width": 1.5 * pixel },
  draw("title", {}, label));
  const parts = [
    draw("path", { class: "grip-line",
      d: `M${x} ${-z}L${x + ahead[0] * reach} ${-(z + ahead[1] * reach)}` }),
    grip("turn", ahead[0] * reach, ahead[1] * reach, "Drag to turn"),
    grip("wide", (right[0] * width) / 2, (right[1] * width) / 2, "Drag to change the width"),
    grip("wide", (-right[0] * width) / 2, (-right[1] * width) / 2, "Drag to change the width"),
  ];
  const near = nearest(side, unit);
  if (near) {
    const to = near.unit.place;
    parts.unshift(draw("path", { class: "gap-line", d: `M${x} ${-z}L${to.x} ${-to.z}` }));
    parts.push(label((x + to.x) / 2, (z + to.z) / 2, `${Math.round(near.metres)} m`));
  }
  return parts;
}

function label(x, z, text) {
  return draw("text", { class: "note", x: 0, y: 0, "font-size": 13,
    transform: `translate(${x} ${-z}) scale(${pixel})` }, text);
}

function nearest(side, unit) {
  const other = side === "player" ? "enemy" : "player";
  let best = null;
  if (!battle.armies[other].placed) return null;
  for (const foe of battle.armies[other].units) {
    if (!foe.place) continue;
    const metres = Math.hypot(foe.place.x - unit.place.x, foe.place.z - unit.place.z);
    if (!best || metres < best.metres) best = { unit: foe, metres };
  }
  return best;
}

function drawScale() {
  const metres = [10, 20, 50, 100, 200, 500].find((m) => m / pixel > 60) || 500;
  $("scale").firstElementChild.style.width = `${metres / pixel}px`;
  $("scale").lastElementChild.textContent = `${metres} m`;
}

function groundHeight(x, z) {
  const h = ground && ground.hills;
  if (!h) return null;
  const row = h.ground[Math.floor((z - h.z) / h.ground_m)];
  return row ? row[Math.floor((x - h.x) / h.ground_m)] ?? null : null;
}

/* Pointer work on the map: left drags units or a selection box, right draws a line, the middle
   button or one finger on open ground moves the map, and the wheel or two fingers zoom. */

function select(ids, add = false) {
  if (!add) chosen = new Set(ids);
  else for (const id of ids) chosen.has(id) ? chosen.delete(id) : chosen.add(id);
  redraw(drawArmies, drawMap, drawUnit);
}

let gesture = null;
const touches = new Map();

svg.addEventListener("contextmenu", (event) => event.preventDefault());
svg.addEventListener("pointerdown", (event) => {
  svg.focus({ preventScroll: true });
  svg.setPointerCapture(event.pointerId);
  const at = toMap(event);
  if (event.pointerType === "touch") {
    touches.set(event.pointerId, event);
    if (touches.size === 2) return void (gesture = pinch());
  }
  const grip = event.target.closest?.("[data-grip]");
  const piece = event.target.closest?.(".unit");
  if (event.button === 1) gesture = { kind: "pan", at, view: { ...view } };
  else if (event.button === 2) gesture = { kind: "line", at, before: JSON.stringify(battle) };
  else if (grip) {
    gesture = { kind: grip.dataset.grip, unit: picked()[0].unit, before: JSON.stringify(battle) };
  } else if (piece) {
    const id = Number(piece.dataset.id);
    if (event.shiftKey || event.ctrlKey) select([id], true);
    else if (!chosen.has(id)) select([id]);
    gesture = { kind: "move", at, before: JSON.stringify(battle), moved: false,
      from: picked().map(({ unit }) => ({ unit, x: unit.place?.x, z: unit.place?.z })) };
  } else if (event.pointerType === "touch") {
    gesture = { kind: "pan", at, view: { ...view }, tap: true };
  } else gesture = { kind: "lasso", at, add: event.shiftKey };
});

svg.addEventListener("pointermove", (event) => {
  const at = toMap(event);
  const high = groundHeight(at.x, at.z);
  $("where").textContent = `x ${Math.round(at.x)}, z ${Math.round(at.z)}`
    + (high == null ? "" : `, height ${high} m`);
  if (event.pointerType === "touch" && touches.has(event.pointerId)) {
    touches.set(event.pointerId, event);
    if (gesture?.kind === "pinch") return movePinch();
  }
  if (!gesture) return;
  const act = { pan: () => {
    const moved = { x: at.x - gesture.at.x, z: at.z - gesture.at.z };
    if (Math.hypot(moved.x, moved.z) > 4 * pixel) gesture.tap = false;
    view.x -= moved.x;
    view.z -= moved.z;
    drawMap();
  }, move: () => {
    const [dx, dz] = [at.x - gesture.at.x, at.z - gesture.at.z];
    if (!gesture.moved && Math.hypot(dx, dz) < 4 * pixel) return;
    gesture.moved = true;
    for (const { unit, x, z } of gesture.from) {
      if (unit.place) Object.assign(unit.place, { x: round(x + dx), z: round(z + dz) });
    }
    drawMap();
    drawUnit();
  }, turn: () => {
    const { place } = gesture.unit;
    const angle = (Math.atan2(at.x - place.x, at.z - place.z) * 180) / Math.PI;
    place.bearing = turn(event.shiftKey ? angle : Math.round(angle / 5) * 5);
    drawMap();
    drawUnit();
  }, wide: () => {
    const { place } = gesture.unit;
    const { right } = axes(place.bearing);
    const half = Math.abs((at.x - place.x) * right[0] + (at.z - place.z) * right[1]);
    place.width = Math.max(Math.round(half * 2), 5);
    drawMap();
    drawUnit();
  }, line: () => {
    const previewed = JSON.parse(gesture.before);
    battle = previewed;
    formLine(picked().map(({ unit }) => unit).filter((unit) => unit.place), gesture.at, at);
    gesture.moved = Math.hypot(at.x - gesture.at.x, at.z - gesture.at.z) >= 5;
    drawMap();
    svg.querySelector(".live").append(draw("path", { class: "order-line",
      d: `M${gesture.at.x} ${-gesture.at.z}L${at.x} ${-at.z}` }));
    drawUnit();
  }, lasso: () => {
    gesture.to = at;
    drawMap();
    svg.querySelector(".live").append(draw("rect", { class: "lasso",
      x: Math.min(at.x, gesture.at.x), y: -Math.max(at.z, gesture.at.z),
      width: Math.abs(at.x - gesture.at.x), height: Math.abs(at.z - gesture.at.z) }));
  } }[gesture.kind];
  act?.();
});

function letGo(event) {
  touches.delete(event.pointerId);
  const done = gesture;
  gesture = null;
  if (!done) return;
  if (done.kind === "lasso" || (done.kind === "pan" && done.tap)) {
    const { at, to } = done;
    const inside = !to ? [] : everyUnit().filter(({ side, unit }) => unit.place
      && battle.armies[side].placed
      && unit.place.x >= Math.min(at.x, to.x) && unit.place.x <= Math.max(at.x, to.x)
      && unit.place.z >= Math.min(at.z, to.z) && unit.place.z <= Math.max(at.z, to.z));
    if (!to || !done.add) select(inside.map(({ unit }) => unit.id));
    else select([...chosen, ...inside.map(({ unit }) => unit.id)]);
  } else if (done.before && (done.moved || done.kind === "turn" || done.kind === "wide")) {
    past.push(done.before);
    future = [];
    refresh();
  }
}
svg.addEventListener("pointerup", letGo);
svg.addEventListener("pointercancel", letGo);

function pinch() {
  const [a, b] = [...touches.values()];
  return { kind: "pinch", wide: view.wide,
    apart: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) };
}
function movePinch() {
  if (touches.size < 2) return;
  const now = pinch();
  view.wide = Math.min(Math.max((gesture.wide * gesture.apart) / Math.max(now.apart, 1), 80), 5000);
  drawMap();
}

svg.addEventListener("wheel", (event) => {
  event.preventDefault();
  const at = toMap(event);
  const wide = Math.min(Math.max(view.wide * Math.exp(event.deltaY * 0.0012), 80), 5000);
  const share = wide / view.wide;
  view = { wide, x: at.x + (view.x - at.x) * share, z: at.z + (view.z - at.z) * share };
  drawMap();
}, { passive: false });

document.addEventListener("keydown", (event) => {
  if (event.target.matches("input, select, textarea") || document.querySelector("dialog[open]"))
    return;
  const held = event.ctrlKey || event.metaKey;
  const key = event.key.toLowerCase();
  if (held && key === "z") return void (event.preventDefault(), travel(past, future));
  if (held && key === "y") return void (event.preventDefault(), travel(future, past));
  if (held && key === "d") return void (event.preventDefault(), copyUnits());
  if (held && key === "a") {
    event.preventDefault();
    return select(everyUnit().map(({ unit }) => unit.id));
  }
  if (key === "escape") return trayFor ? closeTray() : select([]);
  const units = picked().map(({ unit }) => unit).filter((unit) => unit.place);
  if (!units.length || held) return;
  const step = event.shiftKey ? 10 : 1;
  const push = { arrowleft: [-step, 0], arrowright: [step, 0], arrowup: [0, step],
    arrowdown: [0, -step] }[key];
  if (push && document.activeElement === svg) {
    event.preventDefault();
    change(() => units.forEach(({ place }) => {
      place.x = round(place.x + push[0]);
      place.z = round(place.z + push[1]);
    }));
  } else if (key === "q" || key === "e") {
    const by = (key === "q" ? -1 : 1) * (event.shiftKey ? 1 : 5);
    change(() => units.forEach(({ place }) => (place.bearing = turn(place.bearing + by))));
  } else if ((key === "delete" || key === "backspace")
      && document.activeElement.matches("#map, .card")) removeUnits();
});

/* The selected units */

function removeUnits() {
  change(() => {
    for (const side of SIDES) {
      const army = battle.armies[side];
      army.units = army.units.filter((unit) => !chosen.has(unit.id));
    }
    chosen = new Set();
  });
}

function copyUnits() {
  const copies = picked().filter(({ side, unit }) => !isLord(side, unit));
  if (!copies.length) return;
  if (SIDES.some((side) => battle.armies[side].units.length
      + copies.filter((copy) => copy.side === side).length > lobby.limit)) {
    return say(`An army holds ${lobby.limit} units.`);
  }
  change(() => {
    chosen = new Set();
    for (const { side, unit } of copies) {
      const twin = { ...clone(unit), id: nextId++, slot: null };
      if (twin.place) {
        const at = offset(twin.place, twin.place.width + 5, 0);
        Object.assign(twin.place, { x: round(at.x), z: round(at.z) });
      }
      battle.armies[side].units.push(twin);
      chosen.add(twin.id);
    }
  });
}

function drawUnit() {
  const units = picked();
  const panel = $("unit");
  if (!units.length) {
    fill(panel, make("h2", {}, "Select a unit to place it"),
      make("p", { class: "facts" }, "Drag to move. Right-drag from the left flank to the right "
        + "flank to set a line, as in the game. Q and E turn, Ctrl+D copies, the wheel zooms, "
        + "and the middle button moves the map."));
    return;
  }
  // After the event: Tab has moved the focus on by then, and redrawing keeps it there. A click
  // on another unit has changed the selection by then, so the edit goes by these units' ids.
  const ids = new Set(units.map(({ unit }) => unit.id));
  const edit = (apply) => ({ target }) => setTimeout(() => change(() => everyUnit()
    .filter(({ unit }) => ids.has(unit.id)).forEach(({ unit }) => apply(unit, target.value))));
  const deeds = [make("button", { type: "button", onclick: copyUnits }, "Copy"),
    make("button", { type: "button", onclick: removeUnits }, "Remove")];
  const rank = make("label", {}, "Rank", make("select", { "data-key": "rank",
    onchange: edit((unit, value) => (unit.rank = Number(value))) },
  options([...Array(10).keys()].map((n) => [n, String(n)]),
    units.every(({ unit }) => unit.rank === units[0].unit.rank) ? units[0].unit.rank : "")));
  if (units.length > 1) {
    const total = units.reduce((sum, { unit }) => sum + facts(unit).cost, 0);
    fill(panel, make("h2", {}, `${units.length} units`),
      make("p", { class: "facts" }, `${count(total)} in cost. Right-drag a line to spread them.`),
      make("div", { class: "numbers" }, rank, deeds));
    return;
  }
  const { side, unit } = units[0];
  const about = facts(unit);
  const men = menAt(about, scaleNow());
  const near = unit.place && nearest(side, unit);
  const known = [`${count(about.cost)} in cost`, men > 1 ? `${count(men)} men` : "a single figure",
    about.range ? `shoots ${about.range} m` : null,
    about.speed ? `moves ${about.speed} m a second` : null,
    near ? `${Math.round(near.metres)} m from ${facts(near.unit).name}`
      + (about.speed ? `, ${Math.round(near.metres / about.speed)} s at a run` : "") : null];
  const field = (name, key, step) => make("label", {}, name, make("input", {
    type: "number", step, value: unit.place[key], "data-key": key,
    onchange: edit((one, value) => {
      if (value !== "" && Number.isFinite(Number(value))) {
        one.place[key] = key === "bearing" ? turn(Number(value))
          : key === "width" ? Math.max(Number(value), 1) : Number(value);
      }
    }) }));
  const mounts = lobby.mounts[unit.card] || [];
  fill(panel, make("h2", {}, about.name),
    make("p", { class: "facts" }, known.filter(Boolean).join(", ")),
    make("div", { class: "numbers" },
      unit.place && battle.armies[side].placed ? [field("x", "x", 1), field("z", "z", 1),
        field("Facing", "bearing", 5), field("Width", "width", 1)] : null,
      rank,
      mounts.length ? make("label", {}, "Mount", make("select", { "data-key": "mount",
        onchange: edit((one, value) => (one.mount = value || null)) },
      options([["", "On foot"], ...mounts.map((key) =>
        [key, `${mountName(key)} (${count(lobby.units[key].cost)})`])], unit.mount || ""))) : null,
      deeds));
}

function mountName(key) {
  const words = (lobby.units[key].mount || key).replace(/^wh\d?_(\w+?)_(cam_)?mnt_/, "")
    .replace(/^(\w{3})_/, "").replaceAll("_", " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
}

function drawProblems() {
  const errors = found.filter((p) => p.level === "error").length;
  const title = !found.length ? "Ready to save"
    : errors ? `${errors} to fix before saving` : "Can be saved, with something to look at";
  fill($("problems"), make("h2", { class: errors ? "error" : "" }, title),
    make("ul", {}, found.slice(0, 12).map((problem) => make("li", {}, make("button", {
      type: "button", class: problem.level,
      onclick: () => {
        const unit = problemUnit(problem);
        if (!unit) return;
        select([unit.id]);
        svg.focus({ preventScroll: true });
      } }, (problem.side ? `${SIDE_NAMES[problem.side]}: ` : "") + problem.text)))),
    battle.lost.length ? make("p", { class: "facts" }, `The original's ${
      battle.lost.join(" and ")} went with its army list, so this battle does not have them.`)
      : null,
    ground && !ground.hills ? make("p", { class: "facts" },
      "This map is built from small tiles the editor cannot draw, so slopes are not checked.")
      : null,
    ground && ground.hills && !ground.recorded ? make("p", { class: "facts" },
      ground.sure ? "No battle has been recorded on this map yet, so water and buildings are not "
        + "marked."
        : "No battle has been recorded on this map yet, so the hills may be drawn some way off "
        + "and water and buildings are not marked. One watched battle on it fixes both.")
      : null);
}

/* Dialogs: maps, battles, saving */

function openMaps() {
  const types = Object.keys(TYPE_NAMES).filter((type) =>
    Object.values(lobby.maps).some((map) => map.type === type));
  $("map-type").replaceChildren(...options(types.map((type) => [type, TYPE_NAMES[type]]),
    battle.type));
  listMaps();
  $("maps").showModal();
}

function listMaps() {
  const words = $("map-search").value.toLowerCase().split(/\s+/).filter(Boolean);
  const type = $("map-type").value;
  const maps = Object.entries(lobby.maps).filter(([, map]) => map.type === type
    && words.every((word) => map.name.toLowerCase().includes(word)))
    .sort((a, b) => a[1].name.localeCompare(b[1].name));
  $("map-list").replaceChildren(...maps.map(([key, map]) => make("button", { type: "button",
    onclick: () => {
      $("maps").close();
      change(() => Object.assign(battle, { map: key, type }));
      loadMap().then(fit);
    } }, make("img", { src: `/photo/${key}`, loading: "lazy", alt: "",
    onerror: (event) => event.target.remove() }), make("span", {}, map.name))));
}

function listBattles() {
  const words = $("battle-search").value.toLowerCase().split(/\s+/).filter(Boolean);
  const rows = lobby.scenarios.filter((row) =>
    (row.status !== "retired" || $("battle-retired").checked)
    && words.every((word) => `${row.name} ${row.family} ${row.brief}`.toLowerCase()
      .includes(word)));
  $("battle-list").replaceChildren(...rows.map((row) => make("button", { type: "button",
    onclick: () => {
      $("battles").close();
      start(fromScenario(row), row.editable ? `Opened ${row.name}`
        : `Opened a copy of ${row.name}. Saving it asks for a new name.`);
    } }, make("b", {}, row.name), make("span", {}, row.status.replace("_", " ")),
  make("small", {}, row.brief || (lobby.maps[row.map] || {}).name || ""))));
}

function openSaving(exists = false) {
  const form = $("saving-form");
  const text = (name, value, placeholder) => make("textarea", { name, placeholder }, value);
  fill(form, make("h2", {}, "Save this battle"),
    make("div", { class: "form" },
      make("span", {}, "Name"), make("input", { name: "name", value: battle.name, required: true,
        pattern: "[a-z0-9]+(-[a-z0-9]+)*", placeholder: "emp-grn-hold-the-ford-v1",
        title: "Lower-case letters, digits and hyphens" }),
      make("span", {}, "Group"), make("input", { name: "family", value: battle.family,
        placeholder: "Battles that belong together" }),
      make("span", {}, "What it tests"), text("tests", battle.tests,
        "One sentence: what a good commander has to get right"),
      make("span", {}, "The situation"), text("brief", battle.brief,
        "One or two sentences on who stands where")),
    exists ? make("p", { class: "over" }, `${battle.name} already exists. Saving again replaces it.`)
      : null,
    make("div", { class: "ends" }, cancel("saving"),
      make("button", { value: exists ? "replace" : "save", class: "main" },
        exists ? "Replace it" : "Save battle")));
  $("saving").returnValue = "";
  if (!$("saving").open) $("saving").showModal();
}

async function finishSaving() {
  const answer = $("saving").returnValue;
  if (answer !== "save" && answer !== "replace") return;
  const data = new FormData($("saving-form"));
  const before = battle.name;
  for (const key of ["name", "family", "tests", "brief"]) battle[key] = data.get(key).trim();
  try {
    const reply = await ask("/api/save", { name: battle.name, scenario: toScenario(),
      replace: answer === "replace" });
    lobby.scenarios = reply.scenarios;
    drawBar();
    say(`Saved ${reply.name} in ${reply.file}. Commit that file before playing it.`);
  } catch (error) {
    if (error.exists) return openSaving(true);
    battle.name = before;
    drawBar();
    say(error.message);
  }
}

/* Start */

for (const button of document.querySelectorAll("dialog .shut")) {
  button.addEventListener("click", () => button.closest("dialog").close());
}
$("open").addEventListener("click", () => (listBattles(), $("battles").showModal()));
$("fresh").addEventListener("click", () => start(emptyBattle()));
$("undo").addEventListener("click", () => travel(past, future));
$("redo").addEventListener("click", () => travel(future, past));
$("settings").addEventListener("click", openSettings);
$("options").addEventListener("close", applySettings);
$("save").addEventListener("click", () => openSaving());
$("saving").addEventListener("close", finishSaving);
$("pick").addEventListener("click", openMaps);
$("map-search").addEventListener("input", listMaps);
$("map-type").addEventListener("change", listMaps);
$("battle-search").addEventListener("input", listBattles);
$("battle-retired").addEventListener("change", listBattles);
$("show-bad").addEventListener("change", () => drawMap());
$("show-range").addEventListener("change", () => drawMap());
new ResizeObserver(() => battle && drawMap()).observe(svg);

ask("/api/start").then((answer) => {
  lobby = answer;
  const wanted = new URLSearchParams(location.search).get("battle");
  const row = lobby.scenarios.find((one) => one.name === wanted);
  start(row ? fromScenario(row) : emptyBattle());
}, (error) => say(`The editor could not start: ${error.message}`));
