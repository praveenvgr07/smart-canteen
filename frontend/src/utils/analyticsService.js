export function toISODateLocal(dateObj) {
  const y = dateObj.getFullYear();
  const m = String(dateObj.getMonth() + 1).padStart(2, '0');
  const d = String(dateObj.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function addDaysISO(baseDate, offsetDays) {
  const d = new Date(baseDate);
  d.setDate(d.getDate() + offsetDays);
  return toISODateLocal(d);
}

export function formatDisplayDate(isoStr) {
  if (!isoStr) return '—';
  const [y, m, d] = isoStr.split('-').map(Number);
  const dt = new Date(y, m - 1, d);
  return dt.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' });
}

export async function tryBackendFetch(
  backendApiUrl,
  path,
  options = {},
  onStatusChange,
  accessToken
) {
  const baseUrl = (backendApiUrl || '').replace(/\/$/, '');
  if (!baseUrl) return null;
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 5000);
    const headers = {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    };
    if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
    const res = await fetch(`${baseUrl}${path}`, {
      ...options,
      headers,
      signal: controller.signal,
    });
    clearTimeout(timer);
    if (!res.ok) return null;
    const data = await res.json();
    if (onStatusChange) onStatusChange(true);
    return data;
  } catch (_) {
    if (onStatusChange) onStatusChange(false);
    return null;
  }
}

export function generateHistoricalDayRecord(isoDate, orders = [], menuItems = []) {
  const todayISO = toISODateLocal(new Date());

  if (isoDate === todayISO) {
    const itemMap = {};
    const payMap = { 'UPI / GPay': 0, 'Student Wallet': 0, Card: 0 };
    let totalRev = 0;

    orders.forEach((ord) => {
      totalRev += ord.totalPaid || 0;
      const pm = ord.paymentMethod || 'UPI / GPay';
      payMap[pm] = (payMap[pm] || 0) + (ord.totalPaid || 0);

      (ord.items || []).forEach((it) => {
        const menuRef = menuItems.find((m) => m.id === it.id || m.name === it.name);
        const cat = menuRef ? menuRef.category : 'lunch';
        if (!itemMap[it.name]) {
          itemMap[it.name] = { name: it.name, category: cat, price: it.price, qty: 0, revenue: 0 };
        }
        itemMap[it.name].qty += it.qty;
        itemMap[it.name].revenue += it.lineTotal;
      });
    });

    const itemsSold = Object.values(itemMap).sort((a, b) => b.revenue - a.revenue);
    const categoryTotals = { breakfast: 0, lunch: 0, snacks: 0, beverages: 0 };
    itemsSold.forEach((it) => {
      categoryTotals[it.category] = (categoryTotals[it.category] || 0) + it.revenue;
    });

    const peakSlot = Object.entries(categoryTotals).sort((a, b) => b[1] - a[1])[0]?.[0] || 'lunch';
    return {
      date: isoDate,
      isToday: true,
      orderCount: orders.length,
      revenue: totalRev,
      peakSlot: peakSlot.charAt(0).toUpperCase() + peakSlot.slice(1),
      topDish: itemsSold[0]?.name || 'Chicken Biryani',
      categoryTotals,
      paymentTotals: payMap,
      itemsSold,
    };
  }

  const [y, m, d] = isoDate.split('-').map(Number);
  const dt = new Date(y, m - 1, d);
  const dayOfWeek = dt.getDay();
  const seed = y * 372 + m * 31 + d;
  const hash = ((seed * 9301 + 49297) % 233280) / 233280;
  const dayFactor = dayOfWeek === 0 ? 0.35 : dayOfWeek === 6 ? 0.62 : 0.92 + hash * 0.28;

  const signatureCatalog = [
    { id: 'F024', baseQty: 34 },
    { id: 'F002', baseQty: 58 },
    { id: 'F001', baseQty: 66 },
    { id: 'F023', baseQty: 38 },
    { id: 'F053', baseQty: 74 },
    { id: 'F055', baseQty: 82 },
    { id: 'F035', baseQty: 78 },
    { id: 'F047', baseQty: 41 },
    { id: 'F026', baseQty: 26 },
    { id: 'F017', baseQty: 32 },
    { id: 'F054', baseQty: 29 },
    { id: 'F044', baseQty: 22 },
  ];

  let revenue = 0;
  let totalPlates = 0;
  const categoryTotals = { breakfast: 0, lunch: 0, snacks: 0, beverages: 0 };
  const itemsSold = [];

  signatureCatalog.forEach((entry, idx) => {
    const item = menuItems.find((m) => m.id === entry.id);
    if (!item) return;
    const itemJitter = 0.82 + (((seed + idx * 17) % 37) / 37) * 0.36;
    const qty = Math.max(2, Math.round(entry.baseQty * dayFactor * itemJitter));
    const itemRev = qty * item.price;

    revenue += itemRev;
    totalPlates += qty;
    categoryTotals[item.category] = (categoryTotals[item.category] || 0) + itemRev;
    itemsSold.push({
      name: item.name,
      category: item.category,
      price: item.price,
      qty,
      revenue: itemRev,
    });
  });

  itemsSold.sort((a, b) => b.revenue - a.revenue);
  const orderCount = Math.max(12, Math.round(totalPlates / 2.35));
  const upiAmt = Math.round(revenue * 0.72);
  const walletAmt = Math.round(revenue * 0.21);
  const cardAmt = Math.max(0, revenue - upiAmt - walletAmt);

  return {
    date: isoDate,
    isToday: false,
    orderCount,
    revenue,
    peakSlot: 'Lunch (12:30 PM)',
    topDish: itemsSold[0]?.name || 'Chicken Biryani',
    categoryTotals,
    paymentTotals: {
      'UPI / GPay': upiAmt,
      'Student Wallet': walletAmt,
      Card: cardAmt,
    },
    itemsSold,
  };
}

export async function getLastWeekSales({
  backendApiUrl,
  accessToken,
  orders,
  menuItems,
  onStatusChange,
}) {
  const remote = await tryBackendFetch(
    backendApiUrl,
    '/sales/last-week',
    {},
    onStatusChange,
    accessToken
  );
  if (remote && Array.isArray(remote.days)) return remote;

  const today = new Date();
  const days = [];
  for (let i = 6; i >= 0; i--) {
    const iso = addDaysISO(today, -i);
    days.push(generateHistoricalDayRecord(iso, orders, menuItems));
  }
  return { days, priorWeekGrowthPct: 6.4 };
}

export async function getSalesByDate({
  backendApiUrl,
  accessToken,
  isoDate,
  orders,
  menuItems,
  onStatusChange,
}) {
  const remote = await tryBackendFetch(
    backendApiUrl,
    `/sales/by-date?date=${encodeURIComponent(isoDate)}`,
    {},
    onStatusChange,
    accessToken
  );
  if (remote && typeof remote.revenue === 'number') return remote;
  return generateHistoricalDayRecord(isoDate, orders, menuItems);
}

export async function predictFutureSales({
  backendApiUrl,
  accessToken,
  targetDate,
  context,
  weather,
  orders,
  menuItems,
  onStatusChange,
}) {
  const remote = await tryBackendFetch(
    backendApiUrl,
    '/sales/predict',
    {
      method: 'POST',
      body: JSON.stringify({ target_date: targetDate, context, weather }),
    },
    onStatusChange,
    accessToken
  );
  if (remote && typeof remote.predictedRevenue === 'number') return remote;

  const today = new Date();
  let baselineSum = 0;
  for (let i = 1; i <= 6; i++) {
    baselineSum += generateHistoricalDayRecord(addDaysISO(today, -i), orders, menuItems).revenue;
  }
  const dailyBaseline = Math.round(baselineSum / 6);

  const contextMult = { regular: 1.0, exam: 0.78, fest: 1.38, weekend: 0.56 }[context] || 1.0;
  const weatherMult = { normal: 1.0, rainy: 1.09, hot: 1.06 }[weather] || 1.0;

  const forecastDays = [];
  let targetPrediction = null;

  for (let step = 1; step <= 7; step++) {
    const fIso = addDaysISO(today, step);
    const [y, m, d] = fIso.split('-').map(Number);
    const dow = new Date(y, m - 1, d).getDay();
    const dowFactor = dow === 0 ? 0.38 : dow === 6 ? 0.64 : 1.0 + ((step % 3) - 1) * 0.04;
    const mult = (fIso === targetDate ? contextMult : dowFactor) * weatherMult;
    const predRev = Math.round(dailyBaseline * mult);
    const predOrders = Math.max(18, Math.round(predRev / 82));

    const entry = {
      date: fIso,
      predictedRevenue: predRev,
      lowBound: Math.round(predRev * 0.92),
      highBound: Math.round(predRev * 1.08),
      predictedOrders: predOrders,
    };
    forecastDays.push(entry);
    if (fIso === targetDate) targetPrediction = entry;
  }

  if (!targetPrediction) {
    const [y, m, d] = targetDate.split('-').map(Number);
    const dow = new Date(y, m - 1, d).getDay();
    const dowFactor = dow === 0 ? 0.38 : dow === 6 ? 0.64 : 1.02;
    const predRev = Math.round(dailyBaseline * dowFactor * contextMult * weatherMult);
    targetPrediction = {
      date: targetDate,
      predictedRevenue: predRev,
      lowBound: Math.round(predRev * 0.92),
      highBound: Math.round(predRev * 1.08),
      predictedOrders: Math.max(18, Math.round(predRev / 82)),
    };
  }

  const prepSeeds = [
    { id: 'F001', avgQty: 64 },
    { id: 'F002', avgQty: 56 },
    { id: 'F024', avgQty: 33 },
    { id: 'F023', avgQty: 37 },
    { id: 'F035', avgQty: 76 },
    { id: 'F055', avgQty: 80 },
    { id: 'F053', avgQty: 72 },
    { id: 'F054', avgQty: 28 },
  ];

  const prepItems = prepSeeds
    .map((p) => {
      const item = menuItems.find((m) => m.id === p.id);
      if (!item) return null;
      let weatherBoost = 1.0;
      if (weather === 'rainy' && (item.category === 'snacks' || item.id === 'F055' || item.id === 'F053')) {
        weatherBoost = 1.25;
      } else if (weather === 'hot' && item.id === 'F054') {
        weatherBoost = 1.32;
      }
      const predQty = Math.max(5, Math.round(p.avgQty * contextMult * weatherBoost));
      return {
        name: item.name,
        category: item.category,
        avgQty: p.avgQty,
        predictedQty: predQty,
        estRevenue: predQty * item.price,
      };
    })
    .filter(Boolean);

  return {
    target: targetPrediction,
    peakWindow: context === 'exam' ? '10:30 – 11:30 AM' : '12:30 – 1:45 PM',
    confidencePct: context === 'regular' ? 93.2 : 88.6,
    forecastDays,
    prepItems,
  };
}
