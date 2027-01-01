'use strict';
const vs = require('vscode');
const {execFile} = require('node:child_process');
const path = require('node:path');
exports.activate = ctx => {
  const diagnostics = vs.languages.createDiagnosticCollection('namak');
  const out = vs.window.createOutputChannel('Namak');
  const running = new Map();
  async function run(doc, mode, manual) {
    if (!doc || doc.languageId !== 'namak' || doc.uri.scheme !== 'file' || !vs.workspace.isTrusted) return;
    const cfg = vs.workspace.getConfiguration('namak');
    const tool = cfg.get('compiler');
    if (!tool || !path.isAbsolute(tool) || doc.isDirty) {
      if (manual) vs.window.showWarningMessage('Save the file and set namak.compiler to the absolute path of namak.py or namak.exe.');
      return;
    }
    const python = tool.endsWith('.py');
    const args = [...(python ? [tool] : []), mode, doc.fileName];
    if (mode==='build') {
      const choice=await vs.window.showQuickPick(['strict','release','safe','turbo','tiny'],
        {title:'Namak build mode',placeHolder:'Strict checks arithmetic, ownership and permissions. Turbo relaxes floating-point checks.'});
      if (!choice) return;
      if (choice==='strict') {
        const grants=await vs.window.showQuickPick(['read','write','database','network','listen','storage'],
          {title:'Allow only operations this program needs',canPickMany:true,placeHolder:'Leave empty for no host permissions'});
        if (!grants) return;
        for (const group of grants) args.push('--allow',group);
      }
      const target=doc.fileName.replace(/\.namak$/i,'')+'-'+choice+(process.platform==='win32'?'.exe':'');
      const uri=await vs.window.showSaveDialog({defaultUri:vs.Uri.file(target),saveLabel:'Build program'});
      if (!uri || uri.scheme!=='file' || doc.isDirty || !vs.workspace.isTrusted) return;
      if (/\.namak$/i.test(uri.fsPath)) return vs.window.showErrorMessage('Choose an executable path outside Namak source files.');
      args.push('--'+choice,'--show-plan','-o',uri.fsPath);
    }
    const key = doc.fileName + '/' + mode;
    const version = doc.version;
    const last = running.get(key);
    if (last) last.kill();
    const proc = execFile(python ? cfg.get('python') : tool, args,
      {windowsHide:true, timeout:mode==="build"?180000:15000, maxBuffer:1024*1024}, (err,stdout,stderr) => {
        if (running.get(key)!==proc) return;
        running.delete(key);
        if (doc.isClosed || doc.version!==version) return;
        if (mode==='check') {
          const entries = [];
          if (err) {
            const msg = (stderr || err.message).trim();
            const m = msg.match(/:(?:\s*)(\d+):(\d+):\s*(.*)/);
            const line = m ? Math.max(0,Math.min(+m[1]-1,doc.lineCount-1)) : 0;
            const col = m ? Math.min(+m[2]-1, doc.lineAt(line).text.length) : 0;
            const span = m ? new vs.Range(line, col, line, Math.min(col+1, doc.lineAt(line).text.length)) : doc.lineAt(line).range;
            entries.push(new vs.Diagnostic(span, m ? m[3] : msg, vs.DiagnosticSeverity.Error));
          }
          diagnostics.set(doc.uri, entries);
        }
        if (manual) {
          out.clear();out.appendLine(stderr || stdout || String(err));
          if(mode==='build')out.appendLine(err?'Build failed':'Built '+args[args.length-1]);out.show(true);
        }
      });
    running.set(key,proc);
  }
  ctx.subscriptions.push(out, diagnostics,
    {dispose(){for(const p of running.values())p.kill();running.clear();}},
    vs.commands.registerCommand('namak.build',()=>run(vs.window.activeTextEditor?.document,'build',true)),
    vs.workspace.onDidSaveTextDocument(d=>run(d,'check',false)),
    vs.workspace.onDidCloseTextDocument(d=>diagnostics.delete(d.uri)),
    ...['check','explain'].map((cmd,i)=>vs.commands.registerCommand('namak.'+cmd,
      ()=>run(vs.window.activeTextEditor?.document,i?'ir':'check',true))));
};
