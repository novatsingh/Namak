// Run trusted compiler fixtures with an output-only DOM.
const fs = require('node:fs');
const vm = require('node:vm');
const page = fs.readFileSync(process.argv[2], 'utf8');
const output = {textContent:"",setAttribute(){}};
global.document = {getElementById:() => output};
vm.runInThisContext(page.split('<script>')[1].split('</script>')[0]);
process.once("beforeExit",()=>process.stdout.write(output.textContent));
