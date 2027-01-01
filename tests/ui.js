// Exercise the compiled Wasm event paths against an in-memory view tree.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const nodes=[];
const root={
  appendChild:n=>nodes.push(n),
  getElementsByTagName:()=>nodes,
  replaceChildren:()=>{nodes.length=0}
};
global.document={title:"Folio",getElementById:()=>root,createElement:()=>({appendChild:root.appendChild,setAttribute(){}})};
global.location={pathname:"/index.html"};
global.localStorage={getItem:()=>"",setItem(){}};
vm.runInThisContext(fs.readFileSync(process.argv[2],"utf8").split("<script>")[1].split("</script>")[0]);
const node=label=>nodes.find(n=>n.textContent===label);
process.once("beforeExit",()=>{
  for (const label of ["Add 5 pages","Session settings","15 pages"]) node(label).onclick();
  assert(node("10 pages to your goal of 15"));
  for(const label of ["Session settings","Start a new session","Clear page count"]) node(label).onclick();
  assert(node("15 pages to your goal of 15"));
  console.log("Wasm UI callbacks passed.");
});
