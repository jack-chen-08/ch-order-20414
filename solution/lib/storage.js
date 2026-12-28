import fs from 'node:fs';
import path from 'node:path';

// 数据目录由环境变量 PERSIST_ROOT 给（容器挂载卷），缺省才落 ./data
export function root() {
  return process.env.PERSIST_ROOT || path.join(process.cwd(), 'data');
}

export function dataFile() {
  return path.join(root(), 'inspections.json');
}

export function readAll() {
  const f = dataFile();
  if (!fs.existsSync(f)) return [];
  return JSON.parse(fs.readFileSync(f, 'utf-8'));
}

export function writeAll(rows) {
  fs.mkdirSync(root(), { recursive: true });
  fs.writeFileSync(dataFile(), JSON.stringify(rows, null, 2), 'utf-8');
}

export function appendOne(row) {
  const rows = readAll();
  writeAll([...rows, row]);
  return row;
}

export function nextId(rows) {
  return rows.length ? Math.max(...rows.map((r) => Number(r.id) || 0)) + 1 : 1;
}
