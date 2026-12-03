import assert from "node:assert/strict";

const base = process.env.BANC_URL;
const ids: number[] = [3, 1, 3];
const values: number[] = [];
for (const id of ids) {
    const item = await (await fetch(base + "/item/" + id)).json();
    assert.equal(item.id, id);
    values.push(item.valeur);
}
console.log(values.join(","));
