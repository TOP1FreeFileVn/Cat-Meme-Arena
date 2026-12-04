// Run JavaScript inside the Android test app: node tools/app_eval.mjs "<expression>"   (await allowed; prints the result and any page errors)
import { execFileSync } from 'node:child_process';
const ADB = process.env.LOCALAPPDATA + '/catarena-android/sdk/platform-tools/adb.exe', adb = (...a) => execFileSync(ADB, a, { encoding: 'utf8' }).trim();
const pid = adb('shell', 'pidof', 'com.catarena.app'); adb('forward', 'tcp:9333', 'localabstract:webview_devtools_remote_' + pid);
const page = (await (await fetch('http://127.0.0.1:9333/json')).json()).find(p => p.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
let n = 0; const wait = {}, send = (method, params = {}) => new Promise(r => { wait[++n] = r; ws.send(JSON.stringify({ id: n, method, params })); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) wait[m.id]?.(m); else if (m.method === 'Runtime.exceptionThrown') console.log('PAGE ERROR', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
await send('Runtime.enable');
const r = await send('Runtime.evaluate', { expression: `(async()=>{const C=window.CatCustom;return ${process.argv[2]}})()`, awaitPromise: true, returnByValue: true, userGesture: true });
const x = r.result?.exceptionDetails; console.log(x ? 'ERROR ' + (x.exception?.description || x.text) : typeof r.result.result.value === 'string' ? r.result.result.value : JSON.stringify(r.result.result.value)); ws.close();
