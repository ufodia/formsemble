// Compare two authorized snapshots of a single-row toggle in a test fixture.
// Each row is [stable alias, boolean]. No DOM reads, writes or network access.
function checkRowToggle(target, before, after) {
  function index(rows) {
    if (!Array.isArray(rows) || rows.length < 2) return null;
    const values = new Map();
    for (const row of rows) {
      if (!Array.isArray(row) || row.length !== 2) return null;
      const [key, value] = row;
      if (typeof key !== "string" || !key.trim() || values.has(key) || typeof value !== "boolean") return null;
      values.set(key, value);
    }
    return values;
  }

  const previous = index(before);
  const current = index(after);
  if (!previous || !current || !previous.has(target) || previous.size !== current.size) {
    return { status: "incomplete" };
  }
  let otherChanges = 0;
  for (const [key, value] of previous) {
    if (!current.has(key)) return { status: "incomplete" };
    if (key !== target && current.get(key) !== value) otherChanges++;
  }
  const targetChanged = current.get(target) !== previous.get(target);
  const status = targetChanged
    ? (otherChanges ? "also_others" : "target_only")
    : (otherChanges ? "other_only" : "unchanged");
  return { status, targetChanged, otherChanges };
}
