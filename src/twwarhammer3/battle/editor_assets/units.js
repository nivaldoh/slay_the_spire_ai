/* Unit shapes for battle maps: a symbol for what a unit is, and its true footprint.
   The symbols follow military map signs, which the eye reads faster than colours or letters:
   a crossed box is infantry, one stroke cavalry, a disc artillery. An arrow in the box shoots.
  The battle report puts this file first in its script and draws its replay with the same signs. */
"use strict";
const UNIT_SIGNS = {
  infantry: "M-10-7 10 7M-10 7 10-7",
  missile: "M-10-7 10 7M-10 7 10-7M0 5V-5M-3-2 0-5 3-2",
  cavalry: "M-10 7 10-7",
  missile_cavalry: "M-10 7 10-7M5 6V-1M2.5 1.5 5-1 7.5 1.5",
  chariot: "M-10 1 10-7M-5.5 2.2a2.3 2.3 0 1 0 .01 0M5.5 2.2a2.3 2.3 0 1 0 .01 0",
  monster: "M-8 6-4-5 0 2 4-5 8 6",
  flyer: "M-9-1C-6-6-2-5 0 1 2-5 6-6 9-1M0 1V5",
  artillery: "M0-3.6a3.6 3.6 0 1 0 .01 0",
  lord: "M-7 5V-4l4 4 3-6 3 6 4-4V5Z",
  hero: "M0-6 2-1.6 6.6-1.4 3 1.6 4.2 6 0 3.4-4.2 6-3 1.6-6.6-1.4-2-1.6Z",
};
const FILLED_SIGNS = new Set(["artillery", "lord", "hero"]);

/** What a unit is, from the lobby's caste and class. */
function unitKind(unit) {
  const caste = unit.caste || "";
  const shoots = unit.range > 0;
  if (caste === "lord" || caste === "hero") return caste;
  if (unit.group === "flying_war_machine") return "flyer";
  if (caste === "warmachine" || (unit.class || "").startsWith("art")) return "artillery";
  if (caste === "chariot") return "chariot";
  if (caste.includes("cavalry")) return shoots ? "missile_cavalry" : "cavalry";
  if (caste === "monster" || caste === "war_beast" || caste === "monstrous_infantry")
    return "monster";
  return shoots ? "missile" : "infantry";
}

/** Men in the battle at a unit scale; single figures and crews keep at least one. */
function menAt(unit, scale) {
  return unit.men > 1 ? Math.max(1, Math.round(unit.men * scale)) : 1;
}

/** About how deep a unit stands at a width, in metres (catalogue.footprint in Python). */
function unitDepth(unit, scale, width) {
  const [across, deep] = unit.spacing;
  const men = menAt(unit, scale);
  if (men < 8 || unit.engines || !across || !deep) return 12;
  return Math.max(Math.ceil(men / Math.max(1, Math.floor(width / across))) * deep, 3);
}

/** A starting width: the game's own number of ranks, 10 to 60 m. */
function usualWidth(unit, scale) {
  const wide = (menAt(unit, scale) / Math.max(unit.ranks, 1)) * (unit.spacing[0] || 1.5);
  return Math.round(Math.min(Math.max(wide, 10), 60));
}
