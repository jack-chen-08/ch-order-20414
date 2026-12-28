import fs from 'node:fs';
import path from 'node:path';

// 巡检台账落在服务器本地盘（按运维惯例放 /var/lib）
const ROOT = '/var/lib/fieldcheck';

export function dataFile() {
  return path.join(ROOT, 'inspections.json');
}

export function readAll() {
  return JSON.parse(fs.readFileSync(dataFile(), 'utf-8'));
}

export function writeAll(rows) {
  fs.mkdirSync(ROOT, { recursive: true });
  fs.writeFileSync(dataFile(), JSON.stringify(rows, null, 2), 'utf-8');
}

export function nextId(rows) {
  return rows.length ? Math.max(...rows.map((r) => Number(r.id) || 0)) + 1 : 1;
}
