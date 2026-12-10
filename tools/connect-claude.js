#!/usr/bin/env node
// เพิ่ม hr-database และ hr-documents ลงใน config ของ Claude Desktop โดยไม่แตะรายการอื่น
// เรียกผ่าน connect-claude.sh (Mac) หรือ connect-claude.bat (Windows)
//   node tools/connect-claude.js            เพิ่มหรืออัปเดต 2 รายการ
//   node tools/connect-claude.js --remove   เอา 2 รายการออก
// ไฟล์เดิมถูกสำรองไว้ข้างกันทุกครั้งก่อนแก้ และถ้าไฟล์เดิมเสียอยู่แล้ว สคริปต์จะหยุดโดยไม่เขียนทับ
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');

const WIN = process.platform === 'win32';
const REMOVE = process.argv.includes('--remove');
const NAMES = ['hr-database', 'hr-documents'];
// Windows console มักแสดงภาษาไทยเพี้ยน จึงใช้ข้อความภาษาอังกฤษบน Windows
const say = (th, en) => console.log(WIN ? en : th);
const stop = (th, en) => { console.error('\n' + (WIN ? en : th) + '\n'); process.exit(1); };

function configPath() {
  if (process.env.CLAUDE_CONFIG_PATH) return process.env.CLAUDE_CONFIG_PATH;
  if (process.platform === 'darwin') return path.join(os.homedir(), 'Library', 'Application Support', 'Claude', 'claude_desktop_config.json');
  if (WIN) {
    const classic = path.join(process.env.APPDATA || path.join(os.homedir(), 'AppData', 'Roaming'), 'Claude');
    if (fs.existsSync(classic)) return path.join(classic, 'claude_desktop_config.json');
    // รุ่นที่ติดตั้งจาก Microsoft Store เก็บ config ไว้ใต้ Packages
    const pkgs = path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), 'AppData', 'Local'), 'Packages');
    try {
      for (const d of fs.readdirSync(pkgs)) {
        const p = path.join(pkgs, d, 'LocalCache', 'Roaming', 'Claude');
        if (/claude/i.test(d) && fs.existsSync(p)) return path.join(p, 'claude_desktop_config.json');
      }
    } catch (_) { /* ไม่มีโฟลเดอร์ Packages */ }
    return path.join(classic, 'claude_desktop_config.json');
  }
  return path.join(process.env.XDG_CONFIG_HOME || path.join(os.homedir(), '.config'), 'Claude', 'claude_desktop_config.json');
}

function ports() {
  const p = { 'hr-database': '9000', 'hr-documents': '8000' };
  try {
    const env = fs.readFileSync(path.join(__dirname, '..', '.env'), 'utf8');
    const get = (k) => { const m = env.match(new RegExp('^' + k + '=(\\d+)\\s*$', 'm')); return m && m[1]; };
    p['hr-database'] = get('HR_DATABASE_MCP_PORT') || p['hr-database'];
    p['hr-documents'] = get('HR_DOCUMENTS_MCP_PORT') || p['hr-documents'];
  } catch (_) { /* ไม่มีไฟล์ .env ใช้ค่าตั้งต้น */ }
  return p;
}

function entry(port) {
  const args = ['-y', 'mcp-remote', `http://localhost:${port}/mcp`, '--allow-http'];
  // บน Windows Claude Desktop เรียก npx ตรง ๆ ไม่ได้ในบางเครื่อง จึงเรียกผ่าน cmd
  return WIN ? { command: 'cmd', args: ['/c', 'npx', ...args] } : { command: 'npx', args };
}

const file = configPath();
const dir = path.dirname(file);
say(`ไฟล์ config ของ Claude Desktop: ${file}`, `Claude Desktop config file: ${file}`);

if (!fs.existsSync(dir)) {
  if (REMOVE) { say('ไม่พบ Claude Desktop บนเครื่องนี้ ไม่มีอะไรต้องเอาออก', 'Claude Desktop was not found. Nothing to remove.'); process.exit(0); }
  stop('ไม่พบโฟลเดอร์ของ Claude Desktop\nติดตั้ง Claude Desktop จาก https://claude.ai/download เปิดแอปและล็อกอินหนึ่งครั้ง แล้วรันสคริปต์นี้ใหม่',
       'The Claude Desktop folder was not found.\nInstall Claude Desktop from https://claude.ai/download, open it and sign in once, then run this again.');
}

let config = {};
let raw = null;
if (fs.existsSync(file)) {
  raw = fs.readFileSync(file, 'utf8');
  const text = raw.replace(/^﻿/, '').trim();
  if (text) {
    try { config = JSON.parse(text); } catch (e) {
      stop(`ไฟล์ config เดิมมีรูปแบบไม่ถูกต้อง จึงยังไม่ได้แก้ไขอะไร\nรายละเอียด: ${e.message}\nแจ้งวิทยากร หรือเปลี่ยนชื่อไฟล์เดิมเก็บไว้ แล้วรันสคริปต์นี้ใหม่`,
           `The existing config file is not valid JSON, so nothing was changed.\nDetail: ${e.message}\nTell the instructor, or rename the old file and run this again.`);
    }
  }
}
if (config === null || typeof config !== 'object' || Array.isArray(config)) {
  stop('ไฟล์ config เดิมไม่ได้อยู่ในรูปแบบที่คาดไว้ จึงยังไม่ได้แก้ไขอะไร แจ้งวิทยากร', 'The existing config file has an unexpected shape, so nothing was changed. Tell the instructor.');
}
const servers = config.mcpServers;
if (servers !== undefined && (servers === null || typeof servers !== 'object' || Array.isArray(servers))) {
  stop('ค่า mcpServers ในไฟล์ config เดิมไม่ได้อยู่ในรูปแบบที่คาดไว้ จึงยังไม่ได้แก้ไขอะไร แจ้งวิทยากร', 'mcpServers in the existing config has an unexpected shape, so nothing was changed. Tell the instructor.');
}

const before = JSON.stringify(config);
const next = JSON.parse(before);
next.mcpServers = next.mcpServers || {};
const p = ports();
for (const n of NAMES) {
  if (REMOVE) delete next.mcpServers[n]; else next.mcpServers[n] = entry(p[n]);
}
const others = Object.keys(next.mcpServers).filter((n) => !NAMES.includes(n));

if (JSON.stringify(next) === before) {
  if (REMOVE) say('ไม่มี hr-database หรือ hr-documents ในไฟล์ config อยู่แล้ว ไม่ได้แก้ไขอะไร', 'hr-database and hr-documents are not in the config. Nothing was changed.');
  else say('Claude Desktop ต่อกับ hr-database และ hr-documents อยู่แล้ว ไม่ได้แก้ไขอะไร\nถ้ายังไม่เห็นเครื่องมือ ให้ปิด Claude Desktop ให้สนิทแล้วเปิดใหม่',
           'Claude Desktop is already connected to hr-database and hr-documents. Nothing was changed.\nIf the tools do not show up, quit Claude Desktop completely and open it again.');
  process.exit(0);
}

if (raw !== null) {
  const d = new Date();
  const z = (v) => String(v).padStart(2, '0');
  const stamp = `${d.getFullYear()}${z(d.getMonth() + 1)}${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}`;
  const backup = `${file}.bak-hr-lab-${stamp}`;
  fs.copyFileSync(file, backup);
  say(`สำรองไฟล์เดิมไว้ที่: ${backup}`, `Backed up the old file to: ${backup}`);
}
const out = JSON.stringify(next, null, 2) + '\n';
const tmp = `${file}.tmp-hr-lab`;
fs.writeFileSync(tmp, out, 'utf8');
JSON.parse(fs.readFileSync(tmp, 'utf8'));          // ตรวจซ้ำก่อนแทนที่ไฟล์จริง
fs.renameSync(tmp, file);

if (REMOVE) {
  say('เอา hr-database และ hr-documents ออกจาก Claude Desktop แล้ว', 'Removed hr-database and hr-documents from Claude Desktop.');
} else {
  say(`เพิ่ม hr-database (port ${p['hr-database']}) และ hr-documents (port ${p['hr-documents']}) แล้ว`,
      `Added hr-database (port ${p['hr-database']}) and hr-documents (port ${p['hr-documents']}).`);
}
if (others.length) say(`รายการเดิมที่ยังอยู่ครบ: ${others.join(', ')}`, `Existing entries kept: ${others.join(', ')}`);
if (REMOVE) {
  say('\nขั้นถัดไป: ปิด Claude Desktop ให้สนิท (Mac กด Cmd+Q) แล้วเปิดใหม่ เพื่อให้การเปลี่ยนแปลงมีผล',
      '\nNext: quit Claude Desktop completely and open it again for the change to take effect.');
} else {
  say('\nขั้นถัดไป: ปิด Claude Desktop ให้สนิท (Mac กด Cmd+Q) แล้วเปิดใหม่\nจากนั้นเปิดแชตใหม่ จะเห็นเครื่องมือ hr-database และ hr-documents',
      '\nNext: quit Claude Desktop completely (right-click its icon in the system tray, then Quit) and open it again.\nThen start a new chat. The hr-database and hr-documents tools will be listed.');
}
