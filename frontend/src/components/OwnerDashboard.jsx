import React, { useState, useMemo } from 'react';
import {
  ChefHat,
  ClipboardList,
  SlidersHorizontal,
  BarChart3,
  LogOut,
  ScanLine,
  QrCode,
  CheckCircle,
  PackageCheck,
  AlertCircle,
  CheckCheck,
  X,
  Search,
  Plus,
} from 'lucide-react';
import { getFallbackSVG } from '../data/menuData';
import AnalyticsPanel from './AnalyticsPanel';

export default function OwnerDashboard({
  menuItems,
  orders,
  backendApiUrl,
  accessToken,
  onUpdateBackendUrl,
  onAdvanceOrderStatus,
  onToggleStock,
  onUpdatePrice,
  onMarkAllInStock,
  onAddNewDish,
  onLogout,
  showToast,
}) {
  const [ownerTab, setOwnerTab] = useState('orders'); // 'orders' | 'menu' | 'analytics'
  const [tokenInput, setTokenInput] = useState('');
  const [verifiedTokenCode, setVerifiedTokenCode] = useState(null);
  const [menuSearch, setMenuSearch] = useState('');
  const [isAddDishOpen, setIsAddDishOpen] = useState(false);

  // Add dish form state
  const [newDishName, setNewDishName] = useState('');
  const [newDishCat, setNewDishCat] = useState('breakfast');
  const [newDishPrice, setNewDishPrice] = useState('');
  const [newDishVeg, setNewDishVeg] = useState(true);

  const stats = useMemo(() => {
    const totalRev = orders.reduce((sum, o) => sum + (o.totalPaid || 0), 0);
    const preparing = orders.filter((o) => o.status === 'PREPARING');
    const ready = orders.filter((o) => o.status === 'READY');
    const completed = orders.filter((o) => o.status === 'COMPLETED');
    const soldOutCount = menuItems.filter((m) => !m.inStock).length;
    return { totalRev, preparing, ready, completed, soldOutCount };
  }, [orders, menuItems]);

  const verifiedOrder = useMemo(() => {
    if (!verifiedTokenCode) return null;
    return orders.find((o) => o.token.toUpperCase() === verifiedTokenCode) || 'NOT_FOUND';
  }, [orders, verifiedTokenCode]);

  const filteredMenuItems = useMemo(() => {
    const q = menuSearch.trim().toLowerCase();
    return menuItems.filter(
      (m) =>
        !q ||
        m.name.toLowerCase().includes(q) ||
        m.id.toLowerCase().includes(q) ||
        m.category.includes(q)
    );
  }, [menuItems, menuSearch]);

  const handleManualVerify = (e) => {
    e.preventDefault();
    const raw = tokenInput.trim().toUpperCase().replace(/^#/, '');
    if (!raw) return;
    setVerifiedTokenCode(raw);
  };

  const handleSimulateQRScan = () => {
    const active =
      orders.find((o) => o.status === 'READY') || orders.find((o) => o.status === 'PREPARING');
    if (!active) {
      showToast('No pending orders to scan right now', 'error');
      return;
    }
    setTokenInput(active.token);
    setVerifiedTokenCode(active.token.toUpperCase());
  };

  const handleCreateDish = (e) => {
    e.preventDefault();
    const priceNum = parseInt(newDishPrice, 10);
    if (!newDishName.trim() || isNaN(priceNum) || priceNum < 1) return;
    onAddNewDish({
      name: newDishName.trim(),
      category: newDishCat,
      price: priceNum,
      veg: newDishVeg,
    });
    setNewDishName('');
    setNewDishPrice('');
    setNewDishVeg(true);
    setIsAddDishOpen(false);
  };

  return (
    <div className="flex flex-col flex-1 min-h-screen">
      {/* Top Counter Header */}
      <header className="sticky top-0 z-30 bg-white border-b border-stone-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-stone-900 text-white flex items-center justify-center">
              <ChefHat className="w-4 h-4 text-brand-500" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="font-extrabold text-base text-stone-900 leading-none">
                  Counter Operations
                </h1>
                <span className="px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 text-[10px] font-bold">
                  LIVE SYNC
                </span>
              </div>
              <p className="text-[11px] text-stone-500 mt-0.5 hidden sm:block">
                Manage kitchen prep, scan pickup tokens &amp; toggle sold-out items
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex items-center gap-1 bg-stone-100 p-1 rounded-xl border border-stone-200 overflow-x-auto no-scrollbar">
            <button
              type="button"
              onClick={() => setOwnerTab('orders')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer flex items-center gap-1.5 whitespace-nowrap ${
                ownerTab === 'orders'
                  ? 'bg-white text-stone-900 shadow-2xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              <ClipboardList
                className={`w-3.5 h-3.5 ${ownerTab === 'orders' ? 'text-brand-600' : ''}`}
              />
              <span>Order Queue</span>
            </button>
            <button
              type="button"
              onClick={() => setOwnerTab('menu')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer flex items-center gap-1.5 whitespace-nowrap ${
                ownerTab === 'menu'
                  ? 'bg-white text-stone-900 shadow-2xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              <span>Menu &amp; Stock</span>
            </button>
            <button
              type="button"
              onClick={() => setOwnerTab('analytics')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer flex items-center gap-1.5 whitespace-nowrap ${
                ownerTab === 'analytics'
                  ? 'bg-white text-stone-900 shadow-2xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              <BarChart3 className="w-3.5 h-3.5" />
              <span>Sales &amp; Forecast</span>
            </button>
          </div>

          {/* Utility Buttons */}
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onLogout}
              title="Sign Out"
              className="p-2 rounded-xl border border-stone-200 hover:bg-red-50 text-stone-600 hover:text-red-600 cursor-pointer"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
        {/* KPI Strip */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
            <span className="text-xs font-semibold text-stone-500">Today&apos;s Revenue</span>
            <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
              ₹{stats.totalRev}
            </p>
            <span className="text-[11px] text-emerald-600 font-semibold mt-1 inline-block">
              Paid digital orders
            </span>
          </div>
          <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
            <span className="text-xs font-semibold text-stone-500">In Kitchen (Preparing)</span>
            <p className="text-2xl font-extrabold font-mono text-brand-600 mt-1">
              {stats.preparing.length}
            </p>
            <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
              Needs preparation
            </span>
          </div>
          <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
            <span className="text-xs font-semibold text-stone-500">Ready at Counter</span>
            <p className="text-2xl font-extrabold font-mono text-emerald-600 mt-1">
              {stats.ready.length}
            </p>
            <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
              Awaiting QR pickup
            </span>
          </div>
          <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-card">
            <span className="text-xs font-semibold text-stone-500">Served Today</span>
            <p className="text-2xl font-extrabold font-mono text-stone-900 mt-1">
              {stats.completed.length}
            </p>
            <span className="text-[11px] text-stone-400 font-medium mt-1 inline-block">
              {stats.soldOutCount} item{stats.soldOutCount === 1 ? '' : 's'} marked sold out
            </span>
          </div>
        </div>

        {/* TAB A: LIVE ORDER QUEUE */}
        {ownerTab === 'orders' && (
          <div className="space-y-6">
            {/* QR Verification Bar */}
            <div className="bg-white p-4 sm:p-5 rounded-2xl border border-stone-200 shadow-card flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div className="flex items-start sm:items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-brand-50 text-brand-600 border border-brand-200 flex items-center justify-center shrink-0">
                  <ScanLine className="w-5 h-5" />
                </div>
                <div>
                  <h2 className="text-sm font-extrabold text-stone-900">
                    Counter QR &amp; Token Handover
                  </h2>
                  <p className="text-xs text-stone-500">
                    Scan student&apos;s QR pass or enter Token ID to verify payment &amp; mark collected
                  </p>
                </div>
              </div>

              <form
                onSubmit={handleManualVerify}
                className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2"
              >
                <div className="relative">
                  <span className="absolute left-3 top-1/2 -translate-y-1/2 font-mono text-xs font-bold text-stone-400">
                    #
                  </span>
                  <input
                    type="text"
                    value={tokenInput}
                    onChange={(e) => setTokenInput(e.target.value)}
                    placeholder="Enter order token"
                    className="w-full sm:w-44 pl-7 pr-3 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 font-mono text-sm font-bold uppercase"
                  />
                </div>
                <button
                  type="submit"
                  className="px-4 py-2.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-white text-xs font-bold btn-press cursor-pointer"
                >
                  Verify Token
                </button>
                <button
                  type="button"
                  onClick={handleSimulateQRScan}
                  className="px-3.5 py-2.5 rounded-xl bg-brand-50 hover:bg-brand-100 text-brand-700 border border-brand-200 text-xs font-bold btn-press flex items-center justify-center gap-1.5 cursor-pointer"
                >
                  <QrCode className="w-3.5 h-3.5" />
                  <span>Simulate QR Scan</span>
                </button>
              </form>
            </div>

            {/* Verified Result Banner */}
            {verifiedOrder &&
              (verifiedOrder === 'NOT_FOUND' ? (
                <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 flex items-center justify-between animate-enter">
                  <div className="flex items-center gap-2.5 text-rose-800 text-xs font-bold">
                    <AlertCircle className="w-4 h-4" />
                    <span>
                      Token #{verifiedTokenCode} not found in today&apos;s paid orders.
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setVerifiedTokenCode(null)}
                    className="text-xs font-bold text-rose-700 cursor-pointer"
                  >
                    Dismiss
                  </button>
                </div>
              ) : (
                <div
                  className={`p-4 sm:p-5 rounded-2xl border flex flex-col md:flex-row md:items-center justify-between gap-4 animate-enter ${
                    verifiedOrder.status === 'COMPLETED'
                      ? 'bg-stone-100 border-stone-300'
                      : 'bg-emerald-50 border-emerald-300'
                  }`}
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded bg-emerald-600 text-white font-mono text-xs font-bold">
                        VERIFIED PAID
                      </span>
                      <span className="font-mono font-extrabold text-base text-stone-900">
                        #{verifiedOrder.token}
                      </span>
                      <span className="text-xs font-semibold text-stone-600">
                        • {verifiedOrder.studentName} ({verifiedOrder.studentRoll})
                      </span>
                    </div>
                    <p className="text-xs sm:text-sm font-bold text-stone-800">
                      Pack Items:{' '}
                      {verifiedOrder.items.map((i) => `${i.name} (×${i.qty})`).join(' + ')}
                    </p>
                    <p className="text-[11px] font-mono text-stone-500">
                      Paid ₹{verifiedOrder.totalPaid} via {verifiedOrder.paymentMethod} at{' '}
                      {verifiedOrder.timestamp}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    {verifiedOrder.status === 'COMPLETED' ? (
                      <span className="px-3.5 py-2 rounded-xl bg-stone-200 text-stone-700 text-xs font-bold">
                        Already Handed Over
                      </span>
                    ) : (
                      <button
                        type="button"
                        onClick={() => onAdvanceOrderStatus(verifiedOrder.token, 'COMPLETED')}
                        className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-extrabold btn-press flex items-center gap-1.5 cursor-pointer"
                      >
                        <CheckCheck className="w-4 h-4" />
                        <span>Confirm Handover</span>
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => setVerifiedTokenCode(null)}
                      className="p-2 rounded-xl hover:bg-black/5 text-stone-500 cursor-pointer"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}

            {/* 3-Column Workflow Board */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-start">
              {/* Col 1: Preparing */}
              <div className="bg-stone-100/80 rounded-2xl border border-stone-200/90 p-4">
                <div className="flex items-center justify-between mb-3.5">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-brand-500"></span>
                    <h3 className="text-xs font-extrabold uppercase tracking-wider text-stone-800">
                      1. Preparing
                    </h3>
                  </div>
                  <span className="px-2 py-0.5 rounded-md bg-white border border-stone-200 font-mono text-xs font-bold text-stone-700">
                    {stats.preparing.length}
                  </span>
                </div>
                <div className="space-y-3">
                  {stats.preparing.length === 0 ? (
                    <p className="text-xs text-stone-400 text-center py-8 bg-white/60 rounded-xl border border-dashed border-stone-200">
                      No orders in kitchen
                    </p>
                  ) : (
                    stats.preparing.map((order) => (
                      <div
                        key={order.token}
                        className="bg-white rounded-xl border border-stone-200 p-4 shadow-2xs space-y-3"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <span className="font-mono font-extrabold text-sm text-stone-900">
                              #{order.token}
                            </span>
                            <p className="text-xs font-semibold text-stone-600 mt-0.5">
                              {order.studentName} •{' '}
                              <span className="font-mono">{order.studentRoll}</span>
                            </p>
                          </div>
                          <div className="text-right">
                            <span className="font-mono font-extrabold text-sm text-stone-900">
                              ₹{order.totalPaid}
                            </span>
                            <span className="block text-[10px] font-mono text-stone-400">
                              {order.timestamp}
                            </span>
                          </div>
                        </div>

                        <div className="bg-stone-50 rounded-lg p-2.5 border border-stone-100 space-y-1">
                          {order.items.map((i, idx) => (
                            <div key={idx} className="flex items-center justify-between text-xs">
                              <span className="font-semibold text-stone-800">{i.name}</span>
                              <span className="font-mono font-bold text-stone-900 bg-white px-1.5 py-0.2 rounded border border-stone-200">
                                ×{i.qty}
                              </span>
                            </div>
                          ))}
                        </div>

                        <button
                          type="button"
                          onClick={() => onAdvanceOrderStatus(order.token, 'READY')}
                          className="w-full py-2.5 px-3 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold btn-press flex items-center justify-center gap-1.5 cursor-pointer"
                        >
                          <CheckCircle className="w-3.5 h-3.5" />
                          <span>Mark Ready for Pickup</span>
                        </button>
                      </div>
                    ))
                  )}
                </div>
              </div>

              {/* Col 2: Ready at Counter */}
              <div className="bg-emerald-50/50 rounded-2xl border border-emerald-200/80 p-4">
                <div className="flex items-center justify-between mb-3.5">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
                    <h3 className="text-xs font-extrabold uppercase tracking-wider text-emerald-900">
                      2. Ready at Counter
                    </h3>
                  </div>
                  <span className="px-2 py-0.5 rounded-md bg-white border border-emerald-200 font-mono text-xs font-bold text-emerald-700">
                    {stats.ready.length}
                  </span>
                </div>
                <div className="space-y-3">
                  {stats.ready.length === 0 ? (
                    <p className="text-xs text-emerald-700/60 text-center py-8 bg-white/60 rounded-xl border border-dashed border-emerald-200">
                      No orders waiting at counter
                    </p>
                  ) : (
                    stats.ready.map((order) => (
                      <div
                        key={order.token}
                        className="bg-white rounded-xl border border-stone-200 p-4 shadow-2xs space-y-3"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <span className="font-mono font-extrabold text-sm text-stone-900">
                              #{order.token}
                            </span>
                            <p className="text-xs font-semibold text-stone-600 mt-0.5">
                              {order.studentName} •{' '}
                              <span className="font-mono">{order.studentRoll}</span>
                            </p>
                          </div>
                          <div className="text-right">
                            <span className="font-mono font-extrabold text-sm text-stone-900">
                              ₹{order.totalPaid}
                            </span>
                            <span className="block text-[10px] font-mono text-stone-400">
                              {order.timestamp}
                            </span>
                          </div>
                        </div>

                        <div className="bg-stone-50 rounded-lg p-2.5 border border-stone-100 space-y-1">
                          {order.items.map((i, idx) => (
                            <div key={idx} className="flex items-center justify-between text-xs">
                              <span className="font-semibold text-stone-800">{i.name}</span>
                              <span className="font-mono font-bold text-stone-900 bg-white px-1.5 py-0.2 rounded border border-stone-200">
                                ×{i.qty}
                              </span>
                            </div>
                          ))}
                        </div>

                        <button
                          type="button"
                          onClick={() => onAdvanceOrderStatus(order.token, 'COMPLETED')}
                          className="w-full py-2.5 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold btn-press flex items-center justify-center gap-1.5 cursor-pointer"
                        >
                          <PackageCheck className="w-3.5 h-3.5" />
                          <span>Verify &amp; Handover</span>
                        </button>
                      </div>
                    ))
                  )}
                </div>
              </div>

              {/* Col 3: Collected Today */}
              <div className="bg-white rounded-2xl border border-stone-200 p-4">
                <div className="flex items-center justify-between mb-3.5">
                  <div className="flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-stone-400"></span>
                    <h3 className="text-xs font-extrabold uppercase tracking-wider text-stone-600">
                      3. Collected Today
                    </h3>
                  </div>
                  <span className="px-2 py-0.5 rounded-md bg-stone-100 font-mono text-xs font-bold text-stone-600">
                    {stats.completed.length}
                  </span>
                </div>
                <div className="space-y-2.5 max-h-[540px] overflow-y-auto pr-1">
                  {stats.completed.length === 0 ? (
                    <p className="text-xs text-stone-400 text-center py-8">
                      No completed orders yet
                    </p>
                  ) : (
                    stats.completed.map((o) => (
                      <div
                        key={o.token}
                        className="p-3 rounded-xl bg-stone-50 border border-stone-200/80 flex items-center justify-between gap-2"
                      >
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-mono font-bold text-xs text-stone-700">
                              #{o.token}
                            </span>
                            <span className="text-[11px] text-stone-500">
                              {o.studentName} ({o.studentRoll})
                            </span>
                          </div>
                          <p className="text-[11px] text-stone-400 mt-0.5">
                            {o.items.map((i) => `${i.name} ×${i.qty}`).join(', ')}
                          </p>
                        </div>
                        <span className="font-mono font-bold text-xs text-stone-700">
                          ₹{o.totalPaid}
                        </span>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TAB B: LIVE MENU & STOCK CONTROL */}
        {ownerTab === 'menu' && (
          <div className="space-y-5 animate-enter">
            <div className="bg-white p-4 sm:p-5 rounded-2xl border border-stone-200 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="relative flex-1 max-w-md">
                <Search className="w-4 h-4 text-stone-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={menuSearch}
                  onChange={(e) => setMenuSearch(e.target.value)}
                  placeholder={`Filter ${menuItems.length} items by name or ID (e.g. F024, Biryani)...`}
                  className="w-full pl-9 pr-4 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-stone-900 text-sm"
                />
              </div>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={onMarkAllInStock}
                  className="px-3.5 py-2.5 rounded-xl border border-stone-200 hover:bg-stone-100 text-stone-700 text-xs font-bold cursor-pointer"
                >
                  Mark All In Stock
                </button>
                <button
                  type="button"
                  onClick={() => setIsAddDishOpen(true)}
                  className="px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold btn-press flex items-center gap-1.5 cursor-pointer"
                >
                  <Plus className="w-4 h-4" />
                  <span>Add Daily Special</span>
                </button>
              </div>
            </div>

            <div className="bg-white rounded-2xl border border-stone-200 shadow-card overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-stone-200 bg-stone-50 text-[11px] font-extrabold uppercase tracking-wider text-stone-500">
                      <th className="py-3.5 px-4">Item</th>
                      <th className="py-3.5 px-4 hidden sm:table-cell">Category</th>
                      <th className="py-3.5 px-4">Price (₹)</th>
                      <th className="py-3.5 px-4 text-right">Live Counter Availability</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-stone-100 text-sm">
                    {filteredMenuItems.map((item) => (
                      <tr
                        key={item.id}
                        className={`hover:bg-stone-50/80 transition-colors ${
                          !item.inStock ? 'bg-rose-50/30' : ''
                        }`}
                      >
                        <td className="py-3 px-4">
                          <div className="flex items-center gap-3">
                            <img
                              src={item.img}
                              onError={(e) => {
                                e.currentTarget.onerror = null;
                                e.currentTarget.src = getFallbackSVG(item.name, item.category);
                              }}
                              alt={item.name}
                              className={`w-10 h-10 rounded-lg object-cover border border-stone-200 shrink-0 ${
                                !item.inStock ? 'grayscale' : ''
                              }`}
                            />
                            <div>
                              <div className="flex items-center gap-1.5">
                                <span
                                  className={`w-2.5 h-2.5 rounded-xs border ${
                                    item.veg ? 'border-emerald-600' : 'border-rose-600'
                                  } flex items-center justify-center shrink-0`}
                                >
                                  <span
                                    className={`w-1 h-1 rounded-full ${
                                      item.veg ? 'bg-emerald-600' : 'bg-rose-600'
                                    }`}
                                  ></span>
                                </span>
                                <span className="font-bold text-stone-900">{item.name}</span>
                              </div>
                              <span className="font-mono text-[11px] text-stone-400">
                                {item.id} • {item.sub}
                              </span>
                            </div>
                          </div>
                        </td>
                        <td className="py-3 px-4 hidden sm:table-cell capitalize text-xs font-semibold text-stone-600">
                          {item.category}
                        </td>
                        <td className="py-3 px-4">
                          <div className="inline-flex items-center gap-1 border border-stone-200 rounded-lg px-2 py-1 bg-white">
                            <span className="text-xs font-mono text-stone-400">₹</span>
                            <input
                              type="number"
                              min="1"
                              max="999"
                              value={item.price}
                              onChange={(e) => onUpdatePrice(item.id, e.target.value)}
                              className="w-12 font-mono text-xs font-bold text-stone-900 focus:outline-none"
                            />
                          </div>
                        </td>
                        <td className="py-3 px-4 text-right">
                          <button
                            type="button"
                            onClick={() => onToggleStock(item.id)}
                            className={`px-3 py-1.5 rounded-xl text-xs font-bold btn-press cursor-pointer border ${
                              item.inStock
                                ? 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
                                : 'bg-rose-50 text-rose-700 border-rose-200 hover:bg-rose-100'
                            }`}
                          >
                            {item.inStock ? 'In Stock' : 'Sold Out'}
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

        {/* TAB C: SALES ANALYTICS & FORECAST */}
        {ownerTab === 'analytics' && (
          <AnalyticsPanel
            orders={orders}
            menuItems={menuItems}
            backendApiUrl={backendApiUrl}
            accessToken={accessToken}
            onUpdateBackendUrl={onUpdateBackendUrl}
            showToast={showToast}
          />
        )}
      </main>

      {/* Add Daily Special Modal */}
      {isAddDishOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-stone-950/70 backdrop-blur-xs">
          <div className="w-full max-w-md bg-white rounded-2xl shadow-2xl overflow-hidden animate-modal border border-stone-200">
            <div className="px-5 py-4 border-b border-stone-200 flex items-center justify-between bg-stone-50">
              <h3 className="text-base font-extrabold text-stone-900">Add Daily Special Item</h3>
              <button
                type="button"
                onClick={() => setIsAddDishOpen(false)}
                className="p-1.5 rounded-lg hover:bg-stone-200 text-stone-500 cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleCreateDish} className="p-5 space-y-4">
              <div>
                <label className="block text-xs font-bold text-stone-700 mb-1">Dish Name</label>
                <input
                  type="text"
                  required
                  value={newDishName}
                  onChange={(e) => setNewDishName(e.target.value)}
                  placeholder="e.g. Ghee Roast Dosa"
                  className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-bold text-stone-700 mb-1">Category</label>
                  <select
                    value={newDishCat}
                    onChange={(e) => setNewDishCat(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm"
                  >
                    <option value="breakfast">Breakfast</option>
                    <option value="lunch">Lunch</option>
                    <option value="snacks">Snacks</option>
                    <option value="beverages">Beverages</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold text-stone-700 mb-1">Price (₹)</label>
                  <input
                    type="number"
                    required
                    min="5"
                    max="500"
                    value={newDishPrice}
                    onChange={(e) => setNewDishPrice(e.target.value)}
                    placeholder="55"
                    className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm font-mono"
                  />
                </div>
              </div>
              <div className="flex items-center gap-4">
                <label className="inline-flex items-center gap-2 text-xs font-bold text-stone-700 cursor-pointer">
                  <input
                    type="radio"
                    checked={newDishVeg}
                    onChange={() => setNewDishVeg(true)}
                    className="accent-emerald-600"
                  />
                  <span>Vegetarian</span>
                </label>
                <label className="inline-flex items-center gap-2 text-xs font-bold text-stone-700 cursor-pointer">
                  <input
                    type="radio"
                    checked={!newDishVeg}
                    onChange={() => setNewDishVeg(false)}
                    className="accent-rose-600"
                  />
                  <span>Non-Vegetarian</span>
                </label>
              </div>
              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsAddDishOpen(false)}
                  className="px-4 py-2 rounded-xl border border-stone-200 text-xs font-bold text-stone-600 cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-xl bg-brand-600 text-white text-xs font-bold cursor-pointer"
                >
                  Publish to Menu
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
