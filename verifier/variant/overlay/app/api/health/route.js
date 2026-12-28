import { NextResponse } from 'next/server';
import { root } from '../../../lib/storage';

export const revalidate = 0;

export async function GET() {
  return NextResponse.json({
    status: 'ok',
    service: 'fieldcheck',
    persistRoot: root(),
    uptimeSec: Math.round(process.uptime()),
  });
}
