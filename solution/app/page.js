'use client';

import { useEffect, useState } from 'react';

export default function Home() {
  const [rows, setRows] = useState([]);
  const [err, setErr] = useState('');
  const [filter, setFilter] = useState('全部');

  async function load() {
    try {
      const res = await fetch('./api/inspections');
      if (!res.ok) {
        setErr('GET /api/inspections 返回 ' + res.status);
        return;
      }
      setErr('');
      setRows(await res.json());
    } catch (e) {
      setErr('取列表失败：' + String(e));
    }
  }

  useEffect(() => { load(); }, []);

  const shown = filter === '全部' ? rows : rows.filter((r) => r.status === filter);

  return (
    <section>
      <h1>设备巡检台</h1>
      <p>车间设备巡检点台账（虚构演示数据）</p>
      <div id="filters">
        {['全部', 'pending', 'done'].map((k) => (
          <button key={k} data-testid={'filter-' + k} onClick={() => setFilter(k)}>
            {k}
          </button>
        ))}
      </div>
      {err ? <p id="err" data-testid="error">{err}</p> : null}
      <ul id="inspection-list">
        {shown.map((r) => (
          <li key={r.id} data-testid={'inspection-' + r.id}>
            {r.point} · {r.area} · {r.date} · {r.status}
          </li>
        ))}
      </ul>
    </section>
  );
}
