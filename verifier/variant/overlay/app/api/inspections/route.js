import { NextResponse } from 'next/server';
import { readAll, appendOne, nextId } from '../../../lib/storage';

// 另一套写法：不写 force-dynamic，只声明 revalidate = 0（每次请求都不吃缓存）
export const revalidate = 0;

export async function GET() {
  return NextResponse.json(readAll(), { headers: { 'Cache-Control': 'no-store' } });
}

export async function POST(request) {
  let payload = {};
  try {
    payload = await request.json();
  } catch (e) {
    payload = {};
  }
  const point = String(payload.point == null ? '' : payload.point).trim();
  const date = String(payload.date == null ? '' : payload.date).trim();
  if (point === '' || date === '') {
    return NextResponse.json({ ok: false, error: '缺少 point 或 date' }, { status: 400 });
  }
  const rows = readAll();
  const row = {
    id: nextId(rows),
    point,
    area: String(payload.area == null ? '' : payload.area).trim(),
    date,
    status: payload.status === 'done' ? 'done' : 'pending',
  };
  appendOne(row);
  return NextResponse.json(row, { status: 200 });
}
