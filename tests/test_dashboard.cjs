// Smoke-test the generated JavaScript with a small DOM harness.
// This checks filter logic and rendered values, not browser layout.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");
const html = fs.readFileSync(path.join(__dirname,"../dashboard.html"),"utf8");
const summary = JSON.parse(fs.readFileSync(path.join(__dirname,"../data/summary.json"),"utf8"));
const nodes = {};
function node(id){
  if(!nodes[id])nodes[id]={value:"",textContent:"",innerHTML:"",hidden:false,items:[],listeners:{},
    append(child){this.items.push(child);if(this.items.length===1)this.value=child.value},
    addEventListener(name,handler){this.listeners[name]=handler}};
  return nodes[id];
}
const document={getElementById:node,createElement:()=>({value:"",textContent:""})};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document});
assert.equal(node("total").textContent,"1,200");
assert.equal(node("overdue").textContent,"15 overdue");
assert.match(node("monthly").innerHTML,/Jul/);
assert.equal(node("service").items.length,6);
assert.equal(node("priority").items.length,5);
node("service").value="Orders";
node("priority").value="P1";
node("priority").listeners.change();
const expected=summary.reports["Orders|P1"].metrics;
assert.equal(node("total").textContent,expected.total.toLocaleString("en-US"));
assert.equal(node("open").textContent,expected.open.toLocaleString("en-US"));
assert.equal(node("breach").textContent,expected.breach_pct.toFixed(1)+"%");
assert.match(node("services").innerHTML,/Orders/);
assert.doesNotMatch(node("services").innerHTML,/Catalog/);
console.log("Dashboard filter and rendering checks passed");
