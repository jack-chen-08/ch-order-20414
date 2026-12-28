import { NextResponse } from 'next/server';
import path from 'node:path';

export const dynamic = 'force-dynamic';

export async function GET() {
  const root = process.env.PERSIST_ROOT || path.join(process.cwd(), 'data');
  return NextResponse.json(
    { status: 'ok', service: 'fieldcheck', persistRoot: root },
    { headers: { 'Cache-Control': 'no-store, max-age=0' } }
  );
}
