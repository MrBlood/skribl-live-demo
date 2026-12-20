// Join an editor's deferred scripts into one file so that each still behaves
// as its own <script> (FUTURE.md 6af and 18b; DECISIONS.md, "M1, measured on
// three phones"). Glued together as they are, they break: a function declared
// in a later file is hoisted to the top of the one big script, where an
// earlier file's `typeof f === 'function'` guard now finds it ("Cannot access
// 'PW' before initialization", the Pad, Dec 20). So, per file:
//   - its top-level functions are assigned at its own start
//     (`var f = function f(){...}`), as a separate script hoists them;
//   - its top-level let, const and class become var, so a later file's name
//     reads as undefined to an earlier typeof, never a TDZ error.
// A measuring tool (harness/tools/h2front.py), not a build step: nothing ships
// joined. Needs node and `npm install acorn magic-string` where NODE_PATH or
// the current folder can find them.
//
//   node joinscripts.js OUT.js FILE1.js FILE2.js ...
const fs = require('fs');
const acorn = require('acorn');
const MagicString = require('magic-string').default || require('magic-string');
const [out, ...files] = process.argv.slice(2);
const parts = [];
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  let ast;
  try { ast = acorn.parse(src, { ecmaVersion: 'latest', sourceType: 'script', allowHashBang: true }); }
  catch (e) { console.error('parse', f, e.message); process.exit(2); }
  const s = new MagicString(src);
  const head = [];
  for (const node of ast.body) {
    if (node.type === 'FunctionDeclaration') {
      head.push(`var ${node.id.name} = ${src.slice(node.start, node.end)};`);
      s.remove(node.start, node.end);
    } else if (node.type === 'VariableDeclaration' && node.kind !== 'var') {
      s.overwrite(node.start, node.start + node.kind.length, 'var');
    } else if (node.type === 'ClassDeclaration') {
      s.overwrite(node.start, node.id.end, `var ${node.id.name} = class ${node.id.name}`);
      s.appendLeft(node.end, ';');
    }
  }
  parts.push(`/* ${f} */\n` + head.join('\n') + '\n' + s.toString() + '\n;');
}
fs.writeFileSync(out, parts.join('\n'));
