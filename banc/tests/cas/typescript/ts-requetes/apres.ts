import assert from "node:assert/strict";

const ids: number[] = [3, 1, 3];
const items = await (await fetch(process.env.BANC_URL + "/items?ids=" + ids.join(","))).json();
assert.deepEqual(items.map(item => item.id), ids);
console.log(items.map(item => item.valeur).join(","));
