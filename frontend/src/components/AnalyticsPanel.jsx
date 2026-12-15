import React, { useState, useEffect, useCallback } from 'react';
import {
  Cpu,
  RefreshCw,
  CalendarDays,
  CalendarSearch,
  TrendingUp,
  Sparkles,
} from 'lucide-react';
import {
  toISODateLocal,
  addDaysISO,
  formatDisplayDate,
  getLastWeekSales,
  getSalesByDate,
  predictFutureSales,
} from '../utils/analyticsService';

export default function AnalyticsPanel({
  orders,
  menuItems,
  backendApiUrl,
  accessToken,
  onUpdateBackendUrl,
  showToast,
}) {
  const [subTab, setSubTab] = useState('week'); // 'week' | 'date' | 'predict'
  const [isBackendLive, setIsBackendLive] = useState(false);

  // Week module state
  const [weekData, setWeekData] = useState({ days: [], priorWeekGrowthPct: 6.4 });

  // Specific date module state
  const [selectedDate, setSelectedDate] = useState(() => toISODateLocal(new Date()));
  const [dateRecord, setDateRecord] = useState(null);

  // Forecast module state
  const [targetDate, setTargetDate] = useState(() => addDaysISO(new Date(), 1));
  const [campusContext, setCampusContext] = useState('regular');
  const [weatherContext, setWeatherContext] = useState('normal');
  const [forecastData, setForecastData] = useState(null);

  const loadWeek = useCallback(async () => {
    const data = await getLastWeekSales({
      backendApiUrl,
      accessToken,
      orders,
      menuItems,
      onStatusChange: setIsBackendLive,
    });
    setWeekData(data);
  }, [backendApiUrl, accessToken, orders, menuItems]);

  const loadSpecificDate = useCallback(
    async (iso) => {
      const rec = await getSalesByDate({
        backendApiUrl,
        accessToken,
        isoDate: iso,
        orders,
        menuItems,
        onStatusChange: setIsBackendLive,
      });
      setDateRecord(rec);
    },
    [backendApiUrl, accessToken, orders, menuItems]
  );

  const loadForecast = useCallback(
    async (silent = true) => {
      const data = await predictFutureSales({
        backendApiUrl,
        accessToken,
        targetDate,
        context: campusContext,
        weather: weatherContext,
        orders,
        menuItems,
        onStatusChange: setIsBackendLive,
      });
      setForecastData(data);
      if (!silent) {
        showToast(`ML Forecast generated for ${formatDisplayDate(targetDate)}`, 'success');
      }
    },
    [
      backendApiUrl,
      accessToken,
      targetDate,
      campusContext,
      weatherContext,
      orders,
      menuItems,
      showToast,
    ]
  );

  useEffect(() => {
    loadWeek();
    loadSpecificDate(selectedDate);
    loadForecast(true);
  }, [loadWeek, loadSpecificDate, loadForecast, selectedDate]);

  const handleInspectDateFromWeek = (iso) => {
    setSelectedDate(iso);
    setSubTab('date');
  };

  // Week KPIs
  const days = weekData.days || [];
  const totalRev = days.reduce((s, d) => s + d.revenue, 0);
  const totalOrders = days.reduce((s, d) => s + d.orderCount, 0);
  const avgDaily = days.length ? Math.round(totalRev / days.length) : 0;
  const avgOrderVal = totalOrders ? Math.round(totalRev / totalOrders) : 0;
  const bestDay = [...days].sort((a, b) => b.revenue - a.revenue)[0];

  const todayISO = toISODateLocal(new Date());
  const tomorrowISO = addDaysISO(new Date(), 1);

  return (
    <div className="space-y-6">
      {/* Backend ML Model Configuration Bar */}
      <div className="bg-white p-4 sm:p-5 rounded-2xl border border-stone-200 shadow-card flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start sm:items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-stone-900 text-white flex items-center justify-center shrink-0">
            <Cpu className="w-5 h-5 text-brand-400" />
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-sm font-extrabold text-stone-900">
                Sales Ledger &amp; ML Demand Forecasting
              </h2>
              <span
                className={`px-2 py-0.5 rounded-full font-mono text-[10px] font-bold border ${
                  isBackendLive
                    ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    : 'bg-amber-50 text-amber-800 border-amber-200'
                }`}
              >
                {isBackendLive ? 'BACKEND ML CONNECTED' : 'MODEL READY • LOCAL + LIVE SYNC'}
              </span>
            </div>
            <p className="text-xs text-stone-500 mt-0.5">
              Inspect trailing 7-day revenue, query any historical date, or run predictions via your backend ML endpoint
            </p>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 font-mono text-[11px] font-bold text-stone-400">
              API
            </span>
            <input
              type="text"
              value={backendApiUrl}
              onChange={(e) => onUpdateBackendUrl(e.target.value)}
              placeholder="http://localhost:8000/api/v1"
              className="w-full sm:w-56 pl-10 pr-3 py-2 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 font-mono text-xs text-stone-700"
            />
          </div>
          <button
            type="button"
            onClick={() => {
              loadWeek();
              loadSpecificDate(selectedDate);
              loadForecast(true);
              showToast('Analytics synced');
            }}
            className="px-3.5 py-2 rounded-xl border border-stone-200 hover:bg-stone-100 text-stone-800 text-xs font-bold btn-press flex items-center justify-center gap-1.5 cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Sync Data</span>
          </button>
        </div>
      </div>

      {/* Sub-Navigation */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => setSubTab('week')}
          className={`px-4 py-2 rounded-xl text-xs font-bold btn-press flex items-center gap-2 cursor-pointer ${
            subTab === 'week'
              ? 'bg-stone-900 text-white'
              : 'bg-white text-stone-700 border border-stone-200 hover:bg-stone-50'
          }`}
        >
          <CalendarDays className={`w-3.5 h-3.5 ${subTab === 'week' ? 'text-brand-400' : 'text-stone-500'}`} />
          <span>Last 7 Days Sales</span>
        </button>
        <button
          type="button"
          onClick={() => setSubTab('date')}
          className={`px-4 py-2 rounded-xl text-xs font-bold btn-press flex items-center gap-2 cursor-pointer ${
            subTab === 'date'
              ? 'bg-stone-900 text-white'
              : 'bg-white text-stone-700 border border-stone-200 hover:bg-stone-50'
          }`}
        >
          <CalendarSearch className={`w-3.5 h-3.5 ${subTab === 'date' ? 'text-brand-400' : 'text-stone-500'}`} />
          <span>Specific Date Lookup</span>
        </button>
        <button
          type="button"
          onClick={() => setSubTab('predict')}
          className={`px-4 py-2 rounded-xl text-xs font-bold btn-press flex items-center gap-2 cursor-pointer ${
            subTab === 'predict'
              ? 'bg-stone-900 text-white'
              : 'bg-white text-stone-700 border border-stone-200 hover:bg-stone-50'
          }`}
        >
          <TrendingUp className="w-3.5 h-3.5 text-brand-600" />
          <span>Predict Future Sales</span>
        </button>
      </div>

      {/* MODULE 1: LAST 7 DAYS */}
      {subTab === 'week' && (
        <div className="space-y-5 animate-enter">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
            <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
              <span className="text-xs font-semibold text-stone-500">7-Day Total Revenue</span>
              <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
                ₹{totalRev.toLocaleString('en-IN')}
              </p>
              <span className="text-[11px] font-semibold text-emerald-600 mt-1 inline-block">
                +{weekData.priorWeekGrowthPct || 6.4}% vs prior week
              </span>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
              <span className="text-xs font-semibold text-stone-500">7-Day Total Orders</span>
              <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
                {totalOrders.toLocaleString('en-IN')}
              </p>
              <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
                Verified QR tokens
              </span>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
              <span className="text-xs font-semibold text-stone-500">Avg. Daily Revenue</span>
              <p className="text-2xl font-extrabold font-mono text-brand-600 mt-1">
                ₹{avgDaily.toLocaleString('en-IN')}
              </p>
              <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
                Avg order: ₹{avgOrderVal}
              </span>
            </div>
            <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
              <span className="text-xs font-semibold text-stone-500">Highest Sales Day</span>
              <p className="text-lg font-extrabold text-stone-900 mt-1.5 truncate">
                {bestDay ? formatDisplayDate(bestDay.date) : '—'}
              </p>
              <span className="text-[11px] font-mono font-bold text-emerald-600 mt-1 inline-block">
                {bestDay
                  ? `₹${bestDay.revenue.toLocaleString('en-IN')} (${bestDay.orderCount} orders)`
                  : '₹0'}
              </span>
            </div>
          </div>

          {/* SVG Bar Chart */}
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
              <div>
                <h3 className="text-sm font-extrabold text-stone-900">
                  Trailing 7-Day Daily Revenue (₹)
                </h3>
                <p className="text-xs text-stone-500">
                  Click any bar to inspect that exact date&apos;s itemized sales
                </p>
              </div>
              <div className="flex items-center gap-4 text-xs">
                <span className="inline-flex items-center gap-1.5 font-semibold text-stone-600">
                  <span className="w-2.5 h-2.5 rounded-xs bg-stone-800"></span> Past 6 Days
                </span>
                <span className="inline-flex items-center gap-1.5 font-semibold text-brand-700">
                  <span className="w-2.5 h-2.5 rounded-xs bg-brand-600"></span> Today (Live Synced)
                </span>
              </div>
            </div>

            {days.length > 0 && (() => {
              const maxVal = Math.max(1000, ...days.map((d) => d.revenue));
              const chartW = 720;
              const chartH = 220;
              const padLeft = 52;
              const padBottom = 38;
              const padTop = 24;
              const plotH = chartH - padTop - padBottom;
              const slotW = (chartW - padLeft - 20) / days.length;

              return (
                <div className="w-full overflow-x-auto">
                  <svg viewBox={`0 0 ${chartW} ${chartH}`} className="w-full min-w-[520px] h-56 select-none">
                    <line x1={padLeft} y1={padTop} x2={chartW - 16} y2={padTop} stroke="#E7E5E4" strokeDasharray="3 3" />
                    <line x1={padLeft} y1={padTop + plotH / 2} x2={chartW - 16} y2={padTop + plotH / 2} stroke="#E7E5E4" strokeDasharray="3 3" />
                    <line x1={padLeft} y1={padTop + plotH} x2={chartW - 16} y2={padTop + plotH} stroke="#D6D3D1" />
                    <text x={padLeft - 8} y={padTop + 4} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                      ₹{Math.round(maxVal / 1000)}k
                    </text>
                    <text x={padLeft - 8} y={padTop + plotH / 2 + 3} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                      ₹{Math.round(maxVal / 2000)}k
                    </text>
                    <text x={padLeft - 8} y={padTop + plotH} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                      ₹0
                    </text>
                    {days.map((d, idx) => {
                      const barW = Math.min(44, slotW * 0.56);
                      const x = padLeft + idx * slotW + (slotW - barW) / 2;
                      const barH = Math.max(6, Math.round((d.revenue / maxVal) * plotH));
                      const y = padTop + (plotH - barH);
                      const fill = d.isToday ? '#EA580C' : '#292524';
                      return (
                        <g
                          key={d.date}
                          className="cursor-pointer"
                          onClick={() => handleInspectDateFromWeek(d.date)}
                        >
                          <rect x={x} y={y} width={barW} height={barH} rx="6" fill={fill} opacity="0.92" />
                          <text
                            x={x + barW / 2}
                            y={y - 6}
                            textAnchor="middle"
                            fontFamily="JetBrains Mono, monospace"
                            fontSize="10"
                            fontWeight="700"
                            fill="#1C1917"
                          >
                            ₹{d.revenue >= 1000 ? `${(d.revenue / 1000).toFixed(1)}k` : d.revenue}
                          </text>
                          <text
                            x={x + barW / 2}
                            y={chartH - 18}
                            textAnchor="middle"
                            fontFamily="Plus Jakarta Sans, sans-serif"
                            fontSize="10"
                            fontWeight="700"
                            fill={d.isToday ? '#EA580C' : '#57534E'}
                          >
                            {d.isToday ? 'Today' : formatDisplayDate(d.date).split(',')[0]}
                          </text>
                          <text
                            x={x + barW / 2}
                            y={chartH - 5}
                            textAnchor="middle"
                            fontFamily="JetBrains Mono, monospace"
                            fontSize="9"
                            fill="#A8A29E"
                          >
                            {d.date.slice(5)}
                          </text>
                        </g>
                      );
                    })}
                  </svg>
                </div>
              );
            })()}
          </div>

          {/* Day-by-Day Table */}
          <div className="bg-white rounded-2xl border border-stone-200 shadow-card overflow-hidden">
            <div className="px-5 py-3.5 border-b border-stone-200 bg-stone-50 flex items-center justify-between">
              <h3 className="text-xs font-extrabold uppercase tracking-wider text-stone-700">
                Day-by-Day Sales Register (Last 7 Days)
              </h3>
              <span className="font-mono text-[11px] text-stone-400">GET /api/v1/sales/last-week</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-stone-200 text-[11px] font-extrabold uppercase tracking-wider text-stone-500 bg-stone-50/50">
                    <th className="py-3 px-4">Date</th>
                    <th className="py-3 px-4">Orders</th>
                    <th className="py-3 px-4 hidden sm:table-cell">Peak Slot</th>
                    <th className="py-3 px-4 hidden md:table-cell">Top Moving Dish</th>
                    <th className="py-3 px-4 text-right">Revenue (₹)</th>
                    <th className="py-3 px-4 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-100 text-xs sm:text-sm">
                  {[...days].reverse().map((d) => (
                    <tr
                      key={d.date}
                      className={`hover:bg-stone-50/90 transition-colors ${
                        d.isToday ? 'bg-brand-50/35' : ''
                      }`}
                    >
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-stone-900">
                            {formatDisplayDate(d.date)}
                          </span>
                          {d.isToday && (
                            <span className="px-1.5 py-0.5 rounded bg-brand-600 text-white text-[10px] font-bold">
                              TODAY
                            </span>
                          )}
                        </div>
                        <span className="font-mono text-[11px] text-stone-400">{d.date}</span>
                      </td>
                      <td className="py-3 px-4 font-mono font-bold text-stone-800">
                        {d.orderCount}
                      </td>
                      <td className="py-3 px-4 hidden sm:table-cell text-xs font-semibold text-stone-600">
                        {d.peakSlot}
                      </td>
                      <td className="py-3 px-4 hidden md:table-cell text-xs font-bold text-stone-800">
                        {d.topDish}
                      </td>
                      <td className="py-3 px-4 text-right font-mono font-extrabold text-stone-900">
                        ₹{d.revenue.toLocaleString('en-IN')}
                      </td>
                      <td className="py-3 px-4 text-right">
                        <button
                          type="button"
                          onClick={() => handleInspectDateFromWeek(d.date)}
                          className="px-2.5 py-1.5 rounded-lg border border-stone-200 hover:bg-stone-900 hover:text-white text-stone-700 text-[11px] font-bold transition-colors cursor-pointer"
                        >
                          Inspect
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* MODULE 2: SPECIFIC DATE LOOKUP */}
      {subTab === 'date' && dateRecord && (
        <div className="space-y-5 animate-enter">
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card flex flex-col sm:flex-row sm:items-end justify-between gap-4">
            <div className="space-y-1.5">
              <label className="block text-xs font-extrabold uppercase tracking-wider text-stone-600">
                Select Particular Date to Inspect Sales
              </label>
              <div className="flex flex-wrap items-center gap-2">
                <input
                  type="date"
                  max={todayISO}
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                  className="px-3.5 py-2.5 rounded-xl border border-stone-300 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 font-mono text-sm font-bold text-stone-900 cursor-pointer"
                />
                <button
                  type="button"
                  onClick={() => setSelectedDate(todayISO)}
                  className="px-3 py-2.5 rounded-xl bg-brand-50 hover:bg-brand-100 text-brand-700 border border-brand-200 text-xs font-bold cursor-pointer"
                >
                  Today (Live)
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedDate(addDaysISO(new Date(), -1))}
                  className="px-3 py-2.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-700 text-xs font-bold cursor-pointer"
                >
                  Yesterday
                </button>
                <button
                  type="button"
                  onClick={() => setSelectedDate(addDaysISO(new Date(), -7))}
                  className="px-3 py-2.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-700 text-xs font-bold cursor-pointer"
                >
                  7 Days Ago
                </button>
              </div>
            </div>
            <div className="text-left sm:text-right">
              <span className="font-mono text-[11px] text-stone-400 block">
                GET /api/v1/sales/by-date
              </span>
              <span className="text-xs font-bold text-stone-700 mt-0.5 inline-block">
                {formatDisplayDate(selectedDate)} ({selectedDate})
              </span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card">
              <span className="text-xs font-semibold text-stone-500">Day&apos;s Gross Revenue</span>
              <p className="text-3xl font-extrabold font-mono text-stone-900 mt-1">
                ₹{dateRecord.revenue.toLocaleString('en-IN')}
              </p>
              <p className="text-xs text-stone-500 mt-1">
                {dateRecord.orderCount} paid orders • Avg ₹
                {dateRecord.orderCount ? Math.round(dateRecord.revenue / dateRecord.orderCount) : 0}
                /order
              </p>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card space-y-2.5">
              <span className="text-xs font-semibold text-stone-500 block">
                Revenue by Meal Slot
              </span>
              <div className="space-y-2 text-xs">
                {[
                  { label: 'Breakfast', val: dateRecord.categoryTotals?.breakfast || 0, color: 'bg-amber-500' },
                  { label: 'Lunch', val: dateRecord.categoryTotals?.lunch || 0, color: 'bg-brand-600' },
                  { label: 'Snacks', val: dateRecord.categoryTotals?.snacks || 0, color: 'bg-stone-800' },
                  { label: 'Beverages', val: dateRecord.categoryTotals?.beverages || 0, color: 'bg-emerald-600' },
                ].map((c) => {
                  const pct = Math.round((c.val / Math.max(1, dateRecord.revenue)) * 100);
                  return (
                    <div key={c.label}>
                      <div className="flex justify-between font-semibold text-stone-700 mb-0.5">
                        <span>{c.label}</span>
                        <span className="font-mono">
                          ₹{c.val.toLocaleString('en-IN')} ({pct}%)
                        </span>
                      </div>
                      <div className="w-full h-1.5 rounded-full bg-stone-100 overflow-hidden">
                        <div className={`h-full ${c.color} rounded-full`} style={{ width: `${pct}%` }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card space-y-2.5">
              <span className="text-xs font-semibold text-stone-500 block">
                Payment Collection Split
              </span>
              <div className="space-y-2 text-xs">
                {Object.entries(dateRecord.paymentTotals || {}).map(([mode, amt]) => {
                  const pct = Math.round((amt / Math.max(1, dateRecord.revenue)) * 100);
                  return (
                    <div
                      key={mode}
                      className="flex items-center justify-between py-1 border-b border-stone-100 last:border-0"
                    >
                      <span className="font-semibold text-stone-700">{mode}</span>
                      <span className="font-mono font-bold text-stone-900">
                        ₹{amt.toLocaleString('en-IN')}{' '}
                        <span className="text-stone-400 font-normal">({pct}%)</span>
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-stone-200 shadow-card overflow-hidden">
            <div className="px-5 py-3.5 border-b border-stone-200 bg-stone-50 flex items-center justify-between">
              <h3 className="text-xs font-extrabold uppercase tracking-wider text-stone-700">
                Item-Wise Sales Breakdown
              </h3>
              <span className="font-mono text-xs font-bold text-stone-500">
                {(dateRecord.itemsSold || []).length} dishes sold
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-stone-200 text-[11px] font-extrabold uppercase tracking-wider text-stone-500 bg-stone-50/50">
                    <th className="py-3 px-4">Dish Name</th>
                    <th className="py-3 px-4 hidden sm:table-cell">Category</th>
                    <th className="py-3 px-4 text-right">Unit Price</th>
                    <th className="py-3 px-4 text-right">Qty Sold</th>
                    <th className="py-3 px-4 text-right">Item Revenue</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-100 text-xs sm:text-sm">
                  {(dateRecord.itemsSold || []).length === 0 ? (
                    <tr>
                      <td colSpan="5" className="py-8 text-center text-xs text-stone-400">
                        No orders recorded on this date
                      </td>
                    </tr>
                  ) : (
                    dateRecord.itemsSold.map((it, idx) => (
                      <tr key={idx} className="hover:bg-stone-50/80">
                        <td className="py-3 px-4 font-bold text-stone-900">{it.name}</td>
                        <td className="py-3 px-4 hidden sm:table-cell capitalize text-xs text-stone-500">
                          {it.category}
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-xs text-stone-600">
                          ₹{it.price}
                        </td>
                        <td className="py-3 px-4 text-right font-mono font-bold text-stone-900">
                          {it.qty}
                        </td>
                        <td className="py-3 px-4 text-right font-mono font-extrabold text-stone-900">
                          ₹{it.revenue.toLocaleString('en-IN')}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* MODULE 3: FUTURE SALES PREDICTION */}
      {subTab === 'predict' && (
        <div className="space-y-5 animate-enter">
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card">
            <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 flex-1">
                <div>
                  <label className="block text-xs font-bold text-stone-700 mb-1.5">
                    Target Forecast Date
                  </label>
                  <input
                    type="date"
                    min={tomorrowISO}
                    value={targetDate}
                    onChange={(e) => setTargetDate(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 font-mono text-sm font-bold text-stone-900"
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold text-stone-700 mb-1.5">
                    Campus Schedule Factor
                  </label>
                  <select
                    value={campusContext}
                    onChange={(e) => setCampusContext(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 text-sm font-semibold text-stone-800"
                  >
                    <option value="regular">Regular College Day (1.0x)</option>
                    <option value="exam">Mid-Sem / Exam Week (0.78x)</option>
                    <option value="fest">Cultural Fest / Event Day (1.38x)</option>
                    <option value="weekend">Saturday / Reduced Classes (0.55x)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold text-stone-700 mb-1.5">
                    Weather / Beverage Shift
                  </label>
                  <select
                    value={weatherContext}
                    onChange={(e) => setWeatherContext(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 text-sm font-semibold text-stone-800"
                  >
                    <option value="normal">Normal / Warm</option>
                    <option value="rainy">Rainy (Hot Chai &amp; Snacks +25%)</option>
                    <option value="hot">Peak Summer (Cold Drinks +30%)</option>
                  </select>
                </div>
              </div>

              <button
                type="button"
                onClick={() => loadForecast(false)}
                className="px-5 py-3 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-extrabold text-xs sm:text-sm btn-press flex items-center justify-center gap-2 shrink-0 cursor-pointer"
              >
                <Sparkles className="w-4 h-4" />
                <span>Run ML Forecast</span>
              </button>
            </div>
          </div>

          {forecastData && (
            <>
              <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
                <div className="bg-white p-4 rounded-2xl border border-brand-200 ring-2 ring-brand-500/10 shadow-card">
                  <span className="text-xs font-semibold text-stone-500">
                    Predicted Target Revenue
                  </span>
                  <p className="text-2xl font-extrabold font-mono text-brand-600 mt-1">
                    ₹{forecastData.target.predictedRevenue.toLocaleString('en-IN')}
                  </p>
                  <span className="text-[11px] font-mono text-stone-500 mt-1 inline-block">
                    Range: ₹{forecastData.target.lowBound.toLocaleString('en-IN')} – ₹
                    {forecastData.target.highBound.toLocaleString('en-IN')}
                  </span>
                </div>
                <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
                  <span className="text-xs font-semibold text-stone-500">
                    Expected Order Volume
                  </span>
                  <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
                    {forecastData.target.predictedOrders} orders
                  </p>
                  <span className="text-[11px] font-semibold text-emerald-600 mt-1 inline-block">
                    {forecastData.confidencePct}% model confidence
                  </span>
                </div>
                <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
                  <span className="text-xs font-semibold text-stone-500">Projected Peak Rush</span>
                  <p className="text-lg font-extrabold font-mono text-stone-900 mt-1.5">
                    {forecastData.peakWindow}
                  </p>
                  <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
                    Lunch counter load
                  </span>
                </div>
                <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
                  <span className="text-xs font-semibold text-stone-500">
                    Next 7-Day Projection
                  </span>
                  <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
                    ₹
                    {(forecastData.forecastDays || [])
                      .reduce((s, d) => s + d.predictedRevenue, 0)
                      .toLocaleString('en-IN')}
                  </p>
                  <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
                    Rolling 7-day outlook
                  </span>
                </div>
              </div>

              {/* 14-Day Combined SVG Chart */}
              <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-card">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
                  <div>
                    <h3 className="text-sm font-extrabold text-stone-900">
                      14-Day Revenue Trajectory: Last 7 Days Actual vs Next 7 Days Predicted
                    </h3>
                    <p className="text-xs text-stone-500">
                      POST /api/v1/sales/predict • Helps plan raw material procurement &amp; counter staffing
                    </p>
                  </div>
                  <div className="flex items-center gap-4 text-xs">
                    <span className="inline-flex items-center gap-1.5 font-semibold text-stone-700">
                      <span className="w-2.5 h-2.5 rounded-xs bg-stone-800"></span> Actual Sales
                    </span>
                    <span className="inline-flex items-center gap-1.5 font-semibold text-brand-700">
                      <span className="w-2.5 h-2.5 rounded-xs bg-brand-500 border border-dashed border-brand-800"></span>{' '}
                      ML Predicted
                    </span>
                  </div>
                </div>

                {(() => {
                  const actualPoints = days.map((d) => ({
                    label: d.isToday ? 'Today' : d.date.slice(5),
                    val: d.revenue,
                    isPredicted: false,
                  }));
                  const predPoints = (forecastData.forecastDays || []).map((d) => ({
                    label: d.date.slice(5),
                    val: d.predictedRevenue,
                    isPredicted: true,
                    isTarget: d.date === targetDate,
                  }));
                  const series = [...actualPoints, ...predPoints];
                  const maxVal = Math.max(1000, ...series.map((s) => s.val));
                  const chartW = 840;
                  const chartH = 220;
                  const padLeft = 52;
                  const padBottom = 34;
                  const padTop = 24;
                  const plotH = chartH - padTop - padBottom;
                  const slotW = (chartW - padLeft - 16) / Math.max(1, series.length);
                  const splitX = padLeft + actualPoints.length * slotW;

                  return (
                    <div className="w-full overflow-x-auto">
                      <svg viewBox={`0 0 ${chartW} ${chartH}`} className="w-full min-w-[640px] h-56 select-none">
                        <line x1={padLeft} y1={padTop} x2={chartW - 12} y2={padTop} stroke="#E7E5E4" strokeDasharray="3 3" />
                        <line x1={padLeft} y1={padTop + plotH / 2} x2={chartW - 12} y2={padTop + plotH / 2} stroke="#E7E5E4" strokeDasharray="3 3" />
                        <line x1={padLeft} y1={padTop + plotH} x2={chartW - 12} y2={padTop + plotH} stroke="#D6D3D1" />
                        <line x1={splitX} y1={padTop - 6} x2={splitX} y2={padTop + plotH + 4} stroke="#EA580C" strokeWidth="1.5" strokeDasharray="4 3" />
                        <text x={padLeft - 8} y={padTop + 4} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                          ₹{Math.round(maxVal / 1000)}k
                        </text>
                        <text x={padLeft - 8} y={padTop + plotH / 2 + 3} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                          ₹{Math.round(maxVal / 2000)}k
                        </text>
                        <text x={padLeft - 8} y={padTop + plotH} textAnchor="end" fontFamily="JetBrains Mono, monospace" fontSize="9" fill="#78716C">
                          ₹0
                        </text>
                        {series.map((pt, idx) => {
                          const barW = Math.min(34, slotW * 0.62);
                          const x = padLeft + idx * slotW + (slotW - barW) / 2;
                          const barH = Math.max(6, Math.round((pt.val / maxVal) * plotH));
                          const y = padTop + (plotH - barH);
                          const fill = pt.isTarget ? '#C2410C' : pt.isPredicted ? '#F97316' : '#292524';
                          return (
                            <g key={idx}>
                              <rect
                                x={x}
                                y={y}
                                width={barW}
                                height={barH}
                                rx="5"
                                fill={fill}
                                fillOpacity={pt.isPredicted ? '0.82' : '0.95'}
                                stroke={pt.isPredicted ? '#9A3412' : 'none'}
                                strokeWidth={pt.isPredicted ? '1' : '0'}
                                strokeDasharray={pt.isPredicted ? '3 2' : 'none'}
                              />
                              <text
                                x={x + barW / 2}
                                y={y - 5}
                                textAnchor="middle"
                                fontFamily="JetBrains Mono, monospace"
                                fontSize="9"
                                fontWeight="700"
                                fill={pt.isPredicted ? '#C2410C' : '#1C1917'}
                              >
                                {(pt.val / 1000).toFixed(1)}k
                              </text>
                              <text
                                x={x + barW / 2}
                                y={chartH - 12}
                                textAnchor="middle"
                                fontFamily="JetBrains Mono, monospace"
                                fontSize="9"
                                fontWeight={pt.isTarget ? '800' : '500'}
                                fill={pt.isPredicted ? '#EA580C' : '#57534E'}
                              >
                                {pt.label}
                              </text>
                            </g>
                          );
                        })}
                      </svg>
                    </div>
                  );
                })()}
              </div>

              {/* Prep Quantities Table */}
              <div className="bg-white rounded-2xl border border-stone-200 shadow-card overflow-hidden">
                <div className="px-5 py-3.5 border-b border-stone-200 bg-stone-50 flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                  <h3 className="text-xs font-extrabold uppercase tracking-wider text-stone-700">
                    Recommended Kitchen Prep Quantities (Target Date)
                  </h3>
                  <span className="text-[11px] text-stone-500">
                    Estimated plate/cup demand to prevent stockouts &amp; food waste
                  </span>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-stone-200 text-[11px] font-extrabold uppercase tracking-wider text-stone-500 bg-stone-50/50">
                        <th className="py-3 px-4">Item</th>
                        <th className="py-3 px-4 hidden sm:table-cell">Meal Slot</th>
                        <th className="py-3 px-4 text-right">7-Day Daily Avg</th>
                        <th className="py-3 px-4 text-right">Predicted Demand</th>
                        <th className="py-3 px-4 text-right">Est. Revenue</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100 text-xs sm:text-sm">
                      {(forecastData.prepItems || []).map((item, idx) => (
                        <tr key={idx} className="hover:bg-stone-50/80">
                          <td className="py-3 px-4 font-bold text-stone-900">{item.name}</td>
                          <td className="py-3 px-4 hidden sm:table-cell capitalize text-xs text-stone-500">
                            {item.category}
                          </td>
                          <td className="py-3 px-4 text-right font-mono text-xs text-stone-500">
                            {item.avgQty} plates
                          </td>
                          <td className="py-3 px-4 text-right">
                            <span className="px-2.5 py-1 rounded-lg bg-brand-50 text-brand-700 border border-brand-200 font-mono text-xs font-extrabold">
                              {item.predictedQty} units
                            </span>
                          </td>
                          <td className="py-3 px-4 text-right font-mono font-extrabold text-stone-900">
                            ₹{item.estRevenue.toLocaleString('en-IN')}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
