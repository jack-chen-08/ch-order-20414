import { NextResponse } from 'next/server';
import { readAll, writeAll, nextId } from '../../../lib/storage';

export async function GET() {
  return NextResponse.json(readAll());
}

export async function POST(request) {
  const body = await request.json();
  const rows = readAll();
  const row = {
    id: nextId(rows),
    point: body.point || '',
    area: body.area || '',
    date: body.date || '',
    status: 'pending',
  };
  writeAll([row]);
  return NextResponse.json(row, { status: 201 });
}
