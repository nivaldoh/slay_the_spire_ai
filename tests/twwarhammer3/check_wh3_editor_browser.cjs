/* Drives the battle editor's page in Chromium: draws a line, undoes it, saves. No game or API
   calls. It needs the installed game's files, because the page shows real units and maps.
   Run: uv run python -m twwarhammer3 scenario edit --no-browser
   and then, in another terminal, NODE_PATH=~/.cache/wh3-playwright/node_modules node
   tests/twwarhammer3/check_wh3_editor_browser.cjs http://localhost:8733/
   Saving is answered here and never reaches the server, so no scenario file changes. Expected
   places are worked out by hand from the drag, not read back from the page's own functions. */
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1500, height: 900 } });
  const errors = [];
  page.on("pageerror", (error) => errors.push(String(error)));
  let saved = null;
  await page.route(/\/api\/save$/, (route) => {
    saved = route.request().postDataJSON();
    return route.fulfill({ status: 200, contentType: "application/json",
      body: JSON.stringify({ name: saved.name, file: "custom.json", scenarios: [] }) });
  });
  await page.goto(process.argv[2]);
  await page.waitForSelector(".army.you select");
  await page.waitForSelector("#map .edge");

  const add = async (side, names) => {
    await page.click(`.army.${side} .deeds button:has-text("Add units")`);
    for (const name of names) await page.click(`.stock button:has(b:text-is("${name}"))`);
    await page.click("#tray .filters button");
  };
  await add("you", ["General of the Empire", "Swordsmen", "Swordsmen"]);
  await add("foe", ["Orc Boyz", "Orc Boyz"]);
  assert.equal(await page.locator("#map .unit.player").count(), 3);
  assert.equal(await page.locator(".army.you .card").count(), 3);

  // The map is north up with the same scale both ways: a screen place gives a battle place.
  const box = await page.locator("#map").boundingBox();
  const [left, top, wide] = (await page.locator("#map").getAttribute("viewBox")).split(" ")
    .map(Number);
  const metres = wide / box.width;
  const place = (x, y) => ({ x: left + (x - box.x) * metres, z: -(top + (y - box.y) * metres) });
  const units = (side) => page.evaluate((s) => toScenario().deployment[s], side);

  // Right-drag 200 pixels east and 60 down for the enemy, left flank first: the front is on the
  // left of the stroke, so they face north by 16.7 degrees east, atan(60 / 200).
  await page.click('.army.foe .deeds button:has-text("Select all")');
  const stroke = [{ x: box.x + 400, y: box.y + 280 }, { x: box.x + 600, y: box.y + 340 }];
  const drawLine = async ([a, b]) => {
    await page.mouse.move(a.x, a.y);
    await page.mouse.down({ button: "right" });
    await page.mouse.move(b.x, b.y, { steps: 5 });
    await page.mouse.up({ button: "right" });
  };
  await drawLine(stroke);
  const [from, to] = stroke.map(({ x, y }) => place(x, y));
  const length = Math.hypot(200, 60) * metres;
  const width = (length - 4) / 2; // two units and the 4 m between them
  const line = (await units("enemy")).sort((a, b) => a.x - b.x);
  for (const [index, unit] of line.entries()) {
    const share = (width / 2 + index * (width + 4)) / length;
    assert.equal(unit.bearing, 16.7);
    assert.ok(Math.abs(unit.width - width) < 0.2, `width ${unit.width}, expected ${width}`);
    assert.ok(Math.abs(unit.x - (from.x + (to.x - from.x) * share)) < 0.2);
    assert.ok(Math.abs(unit.z - (from.z + (to.z - from.z) * share)) < 0.2);
  }
  // Drawn the other way, the same line faces the other way.
  await drawLine([...stroke].reverse());
  assert.deepEqual((await units("enemy")).map((unit) => unit.bearing), [196.7, 196.7]);
  await page.click("#undo");
  assert.deepEqual((await units("enemy")).map((unit) => unit.bearing), [16.7, 16.7]);

  // A dragged unit moves by the drag; its neighbours stay.
  const before = await units("friendly");
  const sign = await page.locator("#map .unit.player .sign").nth(1).boundingBox();
  await page.mouse.move(sign.x + sign.width / 2, sign.y + sign.height / 2);
  await page.mouse.down();
  await page.mouse.move(sign.x + sign.width / 2 - 80, sign.y + sign.height / 2 + 50, { steps: 4 });
  await page.mouse.up();
  const after = await units("friendly");
  assert.ok(Math.abs(after[1].x - before[1].x + 80 * metres) < 0.2);
  assert.ok(Math.abs(after[1].z - before[1].z + 50 * metres) < 0.2);
  assert.deepEqual([after[0], after[2]], [before[0], before[2]]);

  // Typed numbers and rank reach the scenario.
  await page.locator('#unit label:has-text("Facing") input').fill("350");
  await page.keyboard.press("Tab");
  await page.locator('#unit label:has-text("Rank") select').selectOption("4");
  await page.waitForFunction(() => /ready|can be saved/i.test(
    document.querySelector("#problems h2")?.textContent));

  await page.click("#save");
  await page.fill('#saving input[name="name"]', "check-battle");
  await page.fill('#saving textarea[name="tests"]', "Hold a line");
  await page.click('#saving button[value="save"]');
  await page.waitForFunction(() => !document.getElementById("toast").hidden);
  assert.equal(saved.name, "check-battle");
  const made = saved.scenario;
  assert.equal(made.tests, "Hold a line");
  assert.deepEqual(made.player.units, ["wh_main_emp_cha_general_0", "wh_main_emp_inf_swordsmen",
    "wh_main_emp_inf_swordsmen"]);
  assert.deepEqual(made.player.experience, { 1: 4 });
  assert.equal(made.enemy.lord, false, "an army without a lord says so");
  assert.equal(made.deployment.friendly[1].bearing, 350);
  assert.ok(!("benchmark" in made));
  assert.deepEqual(errors, []);
  await browser.close();
  console.log("editor page: line, turn, undo, drag, numbers and save as expected");
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
