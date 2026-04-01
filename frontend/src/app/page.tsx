'use client'

import { useState, useEffect, useMemo } from 'react'
import Papa from 'papaparse'
import {
  BarChart, Bar, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, Cell,
} from 'recharts'

// ── Constants ─────────────────────────────────────────────────────────────────

const QUARTERS = [
  'Q1 2023', 'Q2 2023', 'Q3 2023', 'Q4 2023',
  'Q1 2024', 'Q2 2024', 'Q3 2024', 'Q4 2024',
]

const VERTICALS = ['eCommerce', 'SaaS', 'Mobile Apps', 'DTC', 'Creator Economy']
const CHANNELS  = ['Meta', 'TikTok', 'YouTube', 'CTV']

const V_COLORS: Record<string, string> = {
  eCommerce:       '#06b6d4',
  SaaS:            '#8b5cf6',
  'Mobile Apps':   '#10b981',
  DTC:             '#f59e0b',
  'Creator Economy': '#ef4444',
}

const C_COLORS: Record<string, string> = {
  Meta:    '#1877F2',
  TikTok:  '#FF0050',
  YouTube: '#FF4444',
  CTV:     '#7c3aed',
}

// ── Types ─────────────────────────────────────────────────────────────────────

interface Row {
  brand:    string
  vertical: string
  quarter:  string
  channel:  string
  spend_m:  number
  roas:     number
}

// ── Shared chart theme ────────────────────────────────────────────────────────

const TOOLTIP_STYLE = {
  contentStyle: {
    background: '#161b22',
    border: '1px solid #1e2736',
    borderRadius: 8,
    color: '#e2e4f0',
    fontSize: 12,
    boxShadow: '0 4px 24px rgba(0,0,0,0.5)',
  },
  labelStyle:  { color: '#9ca3af', marginBottom: 4 },
  itemStyle:   { color: '#e2e4f0' },
}

const AXIS_TICK = { fill: '#6b7280', fontSize: 11 }

// ── Card component ────────────────────────────────────────────────────────────

function Card({ title, subtitle, children }: {
  title: string
  subtitle?: string
  children: React.ReactNode
}) {
  return (
    <div style={{
      background: '#0f1117',
      border: '1px solid #1e2736',
      borderRadius: 12,
      padding: '20px 20px 12px',
      display: 'flex',
      flexDirection: 'column',
      gap: 4,
    }}>
      <div style={{ marginBottom: 12 }}>
        <p style={{
          color: '#9ca3af',
          fontSize: 10,
          textTransform: 'uppercase',
          letterSpacing: '0.1em',
          fontWeight: 600,
        }}>
          {title}
        </p>
        {subtitle && (
          <p style={{ color: '#4b5563', fontSize: 11, marginTop: 2 }}>{subtitle}</p>
        )}
      </div>
      {children}
    </div>
  )
}

// ── Filter chip ───────────────────────────────────────────────────────────────

function Chip({
  label, active, color, onClick,
}: { label: string; active: boolean; color: string; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      style={{
        padding: '3px 10px',
        borderRadius: 6,
        border: `1px solid ${active ? color : '#1e2736'}`,
        background: active ? color + '1a' : 'transparent',
        color: active ? color : '#6b7280',
        fontSize: 11,
        fontWeight: 500,
        cursor: 'pointer',
        transition: 'all 0.12s ease',
        whiteSpace: 'nowrap',
      }}
    >
      {label}
    </button>
  )
}

// ── Stat pill ─────────────────────────────────────────────────────────────────

function StatPill({ label, value }: { label: string; value: string }) {
  return (
    <div style={{
      background: '#161b22',
      border: '1px solid #1e2736',
      borderRadius: 8,
      padding: '6px 14px',
      display: 'flex',
      gap: 8,
      alignItems: 'baseline',
    }}>
      <span style={{ color: '#e2e4f0', fontSize: 15, fontWeight: 700, fontVariantNumeric: 'tabular-nums' }}>
        {value}
      </span>
      <span style={{ color: '#6b7280', fontSize: 11 }}>{label}</span>
    </div>
  )
}

// ── Main Dashboard ────────────────────────────────────────────────────────────

export default function Dashboard() {
  const [data,             setData]             = useState<Row[]>([])
  const [loading,          setLoading]          = useState(true)
  const [selVerticals,     setSelVerticals]     = useState<string[]>(VERTICALS)
  const [selChannels,      setSelChannels]      = useState<string[]>(CHANNELS)
  const [quarterRange,     setQuarterRange]     = useState<[number, number]>([0, 7])

  useEffect(() => {
    fetch('/data/ad_spend.csv')
      .then(r => r.text())
      .then(text => {
        const result = Papa.parse<Row>(text, { header: true, dynamicTyping: true })
        setData(result.data.filter(r => r.brand && r.spend_m != null))
        setLoading(false)
      })
  }, [])

  const toggle = (item: string, list: string[], setter: (v: string[]) => void) =>
    setter(list.includes(item) ? list.filter(x => x !== item) : [...list, item])

  // filtered rows respecting all three filter axes
  const filtered = useMemo(() => {
    const [from, to] = quarterRange
    return data.filter(r =>
      selVerticals.includes(r.vertical) &&
      selChannels.includes(r.channel) &&
      QUARTERS.indexOf(r.quarter) >= from &&
      QUARTERS.indexOf(r.quarter) <= to,
    )
  }, [data, selVerticals, selChannels, quarterRange])

  const lastQuarter = QUARTERS[quarterRange[1]]
  const visQuarters = QUARTERS.slice(quarterRange[0], quarterRange[1] + 1)

  // ── Derived stats ──────────────────────────────────────────────────────────
  const totalSpend = filtered.reduce((s, r) => s + r.spend_m, 0)
  const avgRoas    = filtered.length
    ? filtered.reduce((s, r) => s + r.roas, 0) / filtered.length
    : 0

  // ── Chart 1: Brand spend in last quarter ──────────────────────────────────
  const brandSpendData = useMemo(() => {
    const q = filtered.filter(r => r.quarter === lastQuarter)
    const map: Record<string, { spend: number; vertical: string }> = {}
    q.forEach(r => {
      if (!map[r.brand]) map[r.brand] = { spend: 0, vertical: r.vertical }
      map[r.brand].spend += r.spend_m
    })
    return Object.entries(map)
      .map(([brand, v]) => ({ brand, spend: +v.spend.toFixed(2), vertical: v.vertical }))
      .sort((a, b) => b.spend - a.spend)
      .slice(0, 15)
  }, [filtered, lastQuarter])

  // ── Chart 2: Spend trend stacked by vertical ──────────────────────────────
  const spendTrendData = useMemo(() =>
    visQuarters.map(q => {
      const row: Record<string, string | number> = { quarter: q }
      const qRows = filtered.filter(r => r.quarter === q)
      selVerticals.forEach(v => {
        row[v] = +qRows.filter(r => r.vertical === v)
          .reduce((s, r) => s + r.spend_m, 0)
          .toFixed(2)
      })
      return row
    }),
  [filtered, visQuarters, selVerticals])

  // ── Chart 3: Platform share shift ────────────────────────────────────────
  const platformShareData = useMemo(() =>
    visQuarters.map(q => {
      const qRows = filtered.filter(r => r.quarter === q)
      const total = qRows.reduce((s, r) => s + r.spend_m, 0)
      const row: Record<string, string | number> = { quarter: q }
      selChannels.forEach(c => {
        const cSpend = qRows.filter(r => r.channel === c).reduce((s, r) => s + r.spend_m, 0)
        row[c] = total > 0 ? +(cSpend / total * 100).toFixed(1) : 0
      })
      return row
    }),
  [filtered, visQuarters, selChannels])

  // ── Chart 4: Spend by platform (last quarter) ────────────────────────────
  const platformSpendData = useMemo(() =>
    selVerticals.map(v => {
      const row: Record<string, string | number> = { vertical: v }
      const vRows = filtered.filter(r => r.quarter === lastQuarter && r.vertical === v)
      selChannels.forEach(c => {
        row[c] = +vRows.filter(r => r.channel === c)
          .reduce((s, r) => s + r.spend_m, 0)
          .toFixed(2)
      })
      return row
    }),
  [filtered, lastQuarter, selVerticals, selChannels])

  // ── Chart 5: HHI brand concentration ────────────────────────────────────
  const hhiData = useMemo(() =>
    visQuarters.map(q => {
      const row: Record<string, string | number> = { quarter: q }
      selVerticals.forEach(v => {
        const vBrands: Record<string, number> = {}
        filtered.filter(r => r.quarter === q && r.vertical === v)
          .forEach(r => { vBrands[r.brand] = (vBrands[r.brand] || 0) + r.spend_m })
        const total = Object.values(vBrands).reduce((s, x) => s + x, 0)
        if (total > 0) {
          const hhi = Object.values(vBrands)
            .reduce((s, x) => s + Math.pow(x / total, 2), 0) * 10000
          row[v] = +hhi.toFixed(0)
        }
      })
      return row
    }),
  [filtered, visQuarters, selVerticals])

  // ── Chart 6: ROAS by platform ────────────────────────────────────────────
  const roasData = useMemo(() =>
    selChannels.map(c => {
      const row: Record<string, string | number> = { channel: c }
      selVerticals.forEach(v => {
        const rows = filtered.filter(r => r.channel === c && r.vertical === v)
        if (rows.length > 0)
          row[v] = +(rows.reduce((s, r) => s + r.roas, 0) / rows.length).toFixed(2)
      })
      return row
    }),
  [filtered, selChannels, selVerticals])

  // ── Render ────────────────────────────────────────────────────────────────

  if (loading) {
    return (
      <div style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#08090c',
      }}>
        <div style={{ textAlign: 'center', gap: 12 }}>
          <div style={{
            width: 32, height: 32,
            border: '2px solid #1e2736',
            borderTopColor: '#5e6ad2',
            borderRadius: '50%',
            animation: 'spin 0.8s linear infinite',
            margin: '0 auto 12px',
          }} />
          <p style={{ color: '#6b7280', fontSize: 13 }}>Loading data…</p>
        </div>
        <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      </div>
    )
  }

  return (
    <div style={{ minHeight: '100vh', background: '#08090c', color: '#e2e4f0' }}>

      {/* ── Header ── */}
      <header style={{
        borderBottom: '1px solid #1e2736',
        padding: '0 28px',
        height: 56,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        background: '#08090c',
        zIndex: 20,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span style={{
            fontWeight: 700,
            fontSize: 14,
            letterSpacing: '-0.025em',
            color: '#f1f5f9',
          }}>
            Ad Intelligence Dashboard
          </span>
          <span style={{
            color: '#374151',
            fontSize: 14,
            fontWeight: 300,
          }}>|</span>
          <span style={{ color: '#4b5563', fontSize: 12 }}>
            Built to explore the measurement questions behind video ad optimization
          </span>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <StatPill label="total spend" value={`$${totalSpend.toFixed(0)}M`} />
          <StatPill label="avg ROAS" value={`${avgRoas.toFixed(2)}x`} />
          <StatPill label="data points" value={filtered.length.toLocaleString()} />
        </div>
      </header>

      {/* ── Filters ── */}
      <div style={{
        padding: '10px 28px',
        borderBottom: '1px solid #1e2736',
        display: 'flex',
        gap: 20,
        alignItems: 'center',
        flexWrap: 'wrap',
        background: '#0a0b0f',
        position: 'sticky',
        top: 56,
        zIndex: 19,
      }}>

        {/* Vertical chips */}
        <div style={{ display: 'flex', gap: 5, alignItems: 'center' }}>
          <span style={{ color: '#374151', fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', marginRight: 4 }}>
            VERTICAL
          </span>
          {VERTICALS.map(v => (
            <Chip
              key={v}
              label={v}
              active={selVerticals.includes(v)}
              color={V_COLORS[v]}
              onClick={() => toggle(v, selVerticals, setSelVerticals)}
            />
          ))}
        </div>

        <div style={{ width: 1, height: 18, background: '#1e2736' }} />

        {/* Platform chips */}
        <div style={{ display: 'flex', gap: 5, alignItems: 'center' }}>
          <span style={{ color: '#374151', fontSize: 10, fontWeight: 600, letterSpacing: '0.08em', marginRight: 4 }}>
            PLATFORM
          </span>
          {CHANNELS.map(c => (
            <Chip
              key={c}
              label={c}
              active={selChannels.includes(c)}
              color={C_COLORS[c]}
              onClick={() => toggle(c, selChannels, setSelChannels)}
            />
          ))}
        </div>

        <div style={{ width: 1, height: 18, background: '#1e2736' }} />

        {/* Quarter range */}
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <span style={{ color: '#374151', fontSize: 10, fontWeight: 600, letterSpacing: '0.08em' }}>
            QUARTERS
          </span>
          <select
            value={quarterRange[0]}
            onChange={e => {
              const v = +e.target.value
              setQuarterRange([v, Math.max(v, quarterRange[1])])
            }}
            style={{
              background: '#0f1117',
              color: '#e2e4f0',
              border: '1px solid #1e2736',
              borderRadius: 6,
              padding: '3px 8px',
              fontSize: 11,
              cursor: 'pointer',
            }}
          >
            {QUARTERS.map((q, i) => <option key={q} value={i}>{q}</option>)}
          </select>
          <span style={{ color: '#374151', fontSize: 12 }}>→</span>
          <select
            value={quarterRange[1]}
            onChange={e => {
              const v = +e.target.value
              setQuarterRange([Math.min(quarterRange[0], v), v])
            }}
            style={{
              background: '#0f1117',
              color: '#e2e4f0',
              border: '1px solid #1e2736',
              borderRadius: 6,
              padding: '3px 8px',
              fontSize: 11,
              cursor: 'pointer',
            }}
          >
            {QUARTERS.map((q, i) => <option key={q} value={i}>{q}</option>)}
          </select>
        </div>
      </div>

      {/* ── Chart Grid ── */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(2, 1fr)',
        gap: 14,
        padding: '20px 28px 32px',
        maxWidth: 1440,
        margin: '0 auto',
      }}>

        {/* Chart 1 — Brand Spend */}
        <Card
          title={`Brand Spend — ${lastQuarter}`}
          subtitle="Spend share by brand across selected verticals"
        >
          <ResponsiveContainer width="100%" height={290}>
            <BarChart
              data={brandSpendData}
              layout="vertical"
              margin={{ left: 4, right: 40, top: 0, bottom: 0 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" horizontal={false} />
              <XAxis
                type="number"
                tick={AXIS_TICK}
                tickFormatter={v => `$${(v as number).toFixed(1)}M`}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                type="category"
                dataKey="brand"
                tick={{ ...AXIS_TICK, fontSize: 10 }}
                width={72}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                {...TOOLTIP_STYLE}
                formatter={(v: number) => [`$${v.toFixed(2)}M`, 'Spend']}
              />
              <Bar dataKey="spend" radius={[0, 4, 4, 0]} maxBarSize={16}>
                {brandSpendData.map((entry, i) => (
                  <Cell key={i} fill={V_COLORS[entry.vertical]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Chart 2 — Spend Trend */}
        <Card
          title="Total Spend Trend by Vertical"
          subtitle="Stacked quarterly spend with seasonal patterns visible"
        >
          <ResponsiveContainer width="100%" height={290}>
            <BarChart
              data={spendTrendData}
              margin={{ left: 0, right: 12, top: 0, bottom: 20 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" vertical={false} />
              <XAxis
                dataKey="quarter"
                tick={{ ...AXIS_TICK, fontSize: 10 }}
                angle={-30}
                textAnchor="end"
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={AXIS_TICK}
                tickFormatter={v => `$${(v as number).toFixed(0)}M`}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                {...TOOLTIP_STYLE}
                formatter={(v: number) => [`$${v.toFixed(2)}M`]}
              />
              <Legend
                wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
                iconType="circle"
                iconSize={8}
              />
              {selVerticals.map(v => (
                <Bar key={v} dataKey={v} stackId="a" fill={V_COLORS[v]} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Chart 3 — Platform Share Shift */}
        <Card
          title="Platform Share Shift over Time"
          subtitle="Which platforms are eating budget as TikTok rises and CTV recedes"
        >
          <ResponsiveContainer width="100%" height={290}>
            <LineChart
              data={platformShareData}
              margin={{ left: 0, right: 32, top: 10, bottom: 20 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" />
              <XAxis
                dataKey="quarter"
                tick={{ ...AXIS_TICK, fontSize: 10 }}
                angle={-30}
                textAnchor="end"
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={AXIS_TICK}
                tickFormatter={v => `${v}%`}
                domain={[0, 55]}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                {...TOOLTIP_STYLE}
                formatter={(v: number) => [`${v.toFixed(1)}%`]}
              />
              <Legend
                wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
                iconType="circle"
                iconSize={8}
              />
              {selChannels.map(c => (
                <Line
                  key={c}
                  type="monotone"
                  dataKey={c}
                  stroke={C_COLORS[c]}
                  strokeWidth={2}
                  dot={{ r: 3, fill: C_COLORS[c], strokeWidth: 0 }}
                  activeDot={{ r: 5 }}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Chart 4 — Spend by Platform */}
        <Card
          title={`Top Spenders by Platform — ${lastQuarter}`}
          subtitle="Meta vs TikTok vs YouTube vs CTV breakdown per vertical"
        >
          <ResponsiveContainer width="100%" height={290}>
            <BarChart
              data={platformSpendData}
              margin={{ left: 0, right: 12, top: 0, bottom: 20 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" vertical={false} />
              <XAxis
                dataKey="vertical"
                tick={{ ...AXIS_TICK, fontSize: 10 }}
                tickFormatter={v => (v as string).split(' ')[0]}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={AXIS_TICK}
                tickFormatter={v => `$${(v as number).toFixed(0)}M`}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                {...TOOLTIP_STYLE}
                formatter={(v: number) => [`$${v.toFixed(2)}M`]}
              />
              <Legend
                wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
                iconType="circle"
                iconSize={8}
              />
              {selChannels.map(c => (
                <Bar key={c} dataKey={c} fill={C_COLORS[c]} radius={[3, 3, 0, 0]} maxBarSize={20} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </Card>

        {/* Chart 5 — Brand Concentration (HHI) */}
        <Card
          title="Brand Concentration by Vertical (HHI)"
          subtitle="Higher = one brand dominates   ·   Lower = competitive spread"
        >
          <ResponsiveContainer width="100%" height={290}>
            <LineChart
              data={hhiData}
              margin={{ left: 10, right: 32, top: 10, bottom: 20 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" />
              <XAxis
                dataKey="quarter"
                tick={{ ...AXIS_TICK, fontSize: 10 }}
                angle={-30}
                textAnchor="end"
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={AXIS_TICK}
                domain={[800, 4200]}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip {...TOOLTIP_STYLE} />
              <Legend
                wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
                iconType="circle"
                iconSize={8}
              />
              {selVerticals.map(v => (
                <Line
                  key={v}
                  type="monotone"
                  dataKey={v}
                  stroke={V_COLORS[v]}
                  strokeWidth={2}
                  dot={{ r: 3, fill: V_COLORS[v], strokeWidth: 0 }}
                  activeDot={{ r: 5 }}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Chart 6 — ROAS by Platform */}
        <Card
          title="Estimated ROAS by Platform"
          subtitle="Avg return on ad spend — the metric Creatify directly moves"
        >
          <ResponsiveContainer width="100%" height={290}>
            <BarChart
              data={roasData}
              margin={{ left: 0, right: 12, top: 0, bottom: 0 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e2736" vertical={false} />
              <XAxis
                dataKey="channel"
                tick={AXIS_TICK}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                tick={AXIS_TICK}
                tickFormatter={v => `${(v as number).toFixed(1)}x`}
                domain={[0, 6]}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                {...TOOLTIP_STYLE}
                formatter={(v: number) => [`${v.toFixed(2)}x`, 'ROAS']}
              />
              <Legend
                wrapperStyle={{ fontSize: 11, paddingTop: 8 }}
                iconType="circle"
                iconSize={8}
              />
              {selVerticals.map(v => (
                <Bar key={v} dataKey={v} fill={V_COLORS[v]} radius={[3, 3, 0, 0]} maxBarSize={18} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </Card>

      </div>
    </div>
  )
}
