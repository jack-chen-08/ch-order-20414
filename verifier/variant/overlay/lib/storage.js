import fs from 'node:fs';
import path from 'node:path';

// 另一套写法：每次调用现读 env（不缓存模块级常量），目录按需创建
function baseDir() {
  const env = process.env.PERSIST_ROOT;
  return env && env.trim() ? env.trim() : path.resolve(process.cwd(), 'data');
}

export function root() {
  return baseDir();
}

function file() {
  return path.join(baseDir(), 'inspections.json');
}

export function readAll() {
  const f = file();
  if (!fs.existsSync(f)) {
    return [];
  }
  try {
    const raw = fs.readFileSync(f, 'utf-8');
    const parsed = JSON.parse(raw || '[]');
    return Array.isArray(parsed) ? parsed : [];
  } catch (e) {
    return [];
  }
}

export function writeAll(rows) {
  const dir = baseDir();
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'inspections.json'), JSON.stringify(rows, null, 2), 'utf-8');
}

export function appendOne(row) {
  const rows = readAll();
  rows.push(row);
  writeAll(rows);
  return row;
}

export function nextId(rows) {
  return rows.reduce((mx, r) => Math.max(mx, Number(r.id) || 0), 0) + 1;
}
