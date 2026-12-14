const test = require("node:test"),
  assert = require("node:assert/strict");
const { visibleDomain, transition } = require("../core.js");
const sample = {
  active: true,
  incognito: false,
  url: "https://shop.example.org/path?secret=123#hidden",
};
test("only domain persists", () => {
  assert.equal(visibleDomain(sample, true, true, []), "shop.example.org");
});
test("rejects hidden, idle, private, internal and excluded sites", () => {
  for (const tab of [
    { ...sample, incognito: true },
    { ...sample, active: false },
    { ...sample, url: "about:config" },
  ])
    assert.equal(visibleDomain(tab, true, true, []), null);
  assert.equal(visibleDomain(sample, true, true, ["example.org"]), null);
  assert.equal(visibleDomain(sample, false, true, []), null);
  assert.equal(visibleDomain(sample, true, false, []), null);
});
test("focus loss closes and gaps truncate to checkpoint", () => {
  const s = transition(null, "example.org", 1000).open;
  const open = transition(s, "example.org", 2000).open;
  assert.equal(transition(open, null, 3000).completed.ms, 2000);
  const recovered = transition(open, "example.org", 120000);
  assert.equal(recovered.completed.ms, 1000);
  assert.ok(recovered.completed.recovered);
});
test("short restart never claims offline time", () => {
  const s = transition(
    { domain: "example.org", start: 1000, last: 3000 },
    null,
    9000,
    true,
  );
  assert.equal(s.completed.ms, 2000);
  assert.equal(s.completed.recovered, true);
});
