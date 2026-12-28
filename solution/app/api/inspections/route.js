import { NextResponse } from 'next/server';
import { readAll, writeAll, nextId } from '../../../lib/storage';

export const dynamic = 'force-dynamic';
export const revalidate = 0;

export async function GET() {
  const rows = readAll();
  return NextResponse.json(rows, {
    headers: { 'Cache-Control': 'no-store, max-age=0' },
  });
}

export async function POST(request) {
  const body = await request.json().catch(() => ({}));
  const point = String(body.point || '').trim();
  const date = String(body.date || '').trim();
  if (!point || !date) {
    return NextResponse.json({ error: 'point 与 date 必填' }, { status: 400 });
  }
  const rows = readAll();
  const row = {
    id: nextId(rows),
    point,
    area: String(body.area || '').trim(),
    date,
    status: body.status === 'done' ? 'done' : 'pending',
  };
  writeAll([...rows, row]);
  return NextResponse.json(row, {
    status: 201,
    headers: { 'Cache-Control': 'no-store, max-age=0' },
  });
}
