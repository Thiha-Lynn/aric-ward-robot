const test=require("node:test"),assert=require("node:assert/strict");
const {budgets,totals}=require("../budget");
test("budget figures and reserves",()=>{
  assert.deepEqual([1,2,3].map(totals),[
    {parts:21000,reserve:3200,total:24200},
    {parts:28965,reserve:4345,total:33310},
    {parts:21655,reserve:3249,total:24904}
  ]);
  assert.equal(budgets.length,15);
});
