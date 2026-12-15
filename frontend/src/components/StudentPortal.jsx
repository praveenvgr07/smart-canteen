import React, { useState, useMemo } from 'react';
import {
  Utensils,
  Search,
  X,
  QrCode,
  ShoppingBag,
  LogOut,
  ChevronRight,
  Plus,
  Minus,
  BellRing,
  Clock,
  Smartphone,
  Wallet,
  CreditCard,
  Download,
} from 'lucide-react';
import { QRCodeCanvas } from 'qrcode.react';
import { getFallbackSVG } from '../data/menuData';

export default function StudentPortal({
  currentUser,
  menuItems,
  orders,
  cart,
  onUpdateItemCount,
  onClearCart,
  onPlaceOrder,
  onLogout,
  showToast,
}) {
  const [activeCategory, setActiveCategory] = useState('all');
  const [dietFilter, setDietFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [paymentMethod, setPaymentMethod] = useState('UPI / GPay');
  const [isProcessingPayment, setIsProcessingPayment] = useState(false);
  const [activeQRModalOrder, setActiveQRModalOrder] = useState(null);
  const [isOrdersHistoryOpen, setIsOrdersHistoryOpen] = useState(false);

  const categories = useMemo(
    () => [
      { key: 'all', label: 'All Items', count: menuItems.length },
      { key: 'breakfast', label: 'Breakfast', count: menuItems.filter((i) => i.category === 'breakfast').length },
      { key: 'lunch', label: 'Lunch', count: menuItems.filter((i) => i.category === 'lunch').length },
      { key: 'snacks', label: 'Snacks', count: menuItems.filter((i) => i.category === 'snacks').length },
      { key: 'beverages', label: 'Beverages', count: menuItems.filter((i) => i.category === 'beverages').length },
    ],
    [menuItems]
  );

  const filteredItems = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return menuItems.filter((item) => {
      const matchCat = activeCategory === 'all' || item.category === activeCategory;
      const matchDiet =
        dietFilter === 'all' ||
        (dietFilter === 'veg' && item.veg) ||
        (dietFilter === 'nonveg' && !item.veg);
      const matchSearch =
        !q || item.name.toLowerCase().includes(q) || item.sub.toLowerCase().includes(q);
      return matchCat && matchDiet && matchSearch;
    });
  }, [menuItems, activeCategory, dietFilter, searchQuery]);

  const cartSummary = useMemo(() => {
    let totalCount = 0;
    let subtotal = 0;
    const items = [];
    Object.entries(cart).forEach(([id, qty]) => {
      const prod = menuItems.find((m) => m.id === id);
      if (prod && prod.inStock && qty > 0) {
        totalCount += qty;
        subtotal += prod.price * qty;
        items.push({ ...prod, qty, lineTotal: prod.price * qty });
      }
    });
    return { totalCount, subtotal, grandTotal: subtotal, items };
  }, [cart, menuItems]);

  const myOrders = useMemo(
    () => orders.filter((o) => o.studentRoll === currentUser?.roll),
    [orders, currentUser]
  );

  const activeLiveOrder = useMemo(
    () => myOrders.find((o) => o.status === 'READY' || o.status === 'PREPARING'),
    [myOrders]
  );

  const handleCheckout = () => {
    if (cartSummary.totalCount === 0 || isProcessingPayment) return;
    setIsProcessingPayment(true);
    setTimeout(() => {
      const createdOrder = onPlaceOrder({
        items: cartSummary.items,
        totalPaid: cartSummary.grandTotal,
        paymentMethod,
      });
      setIsProcessingPayment(false);
      setIsCartOpen(false);
      if (createdOrder) {
        setActiveQRModalOrder(createdOrder);
      }
    }, 550);
  };

  const handleDownloadQR = () => {
    const canvas = document.getElementById('student-qr-canvas');
    if (!canvas) return;
    const url = canvas.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url;
    a.download = `${activeQRModalOrder?.token || 'Pickup-QR'}.png`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    showToast('QR Pass downloaded');
  };

  const resetFilters = () => {
    setActiveCategory('all');
    setDietFilter('all');
    setSearchQuery('');
  };

  return (
    <div className="flex flex-col flex-1 min-h-screen">
      {/* Sticky Header */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur-md border-b border-stone-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-3">
          {/* Brand */}
          <div className="flex items-center gap-2.5 shrink-0">
            <div className="w-9 h-9 rounded-xl bg-brand-600 text-white flex items-center justify-center">
              <Utensils className="w-4 h-4" />
            </div>
            <div>
              <span className="font-extrabold text-base sm:text-lg tracking-tight text-stone-900 block leading-none">
                CampusBite
              </span>
              <span className="text-[11px] text-stone-500 font-medium hidden sm:block">
                Student Self-Order
              </span>
            </div>
          </div>

          {/* Desktop Search */}
          <div className="hidden md:flex flex-1 max-w-md mx-4">
            <div className="relative w-full">
              <Search className="w-4 h-4 text-stone-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search Masala Dosa, Chicken Biryani, Chai..."
                className="w-full pl-9 pr-8 py-2 rounded-xl bg-stone-100/80 border border-stone-200 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/20 focus:border-brand-600 text-sm transition-all"
              />
              {searchQuery && (
                <button
                  type="button"
                  onClick={() => setSearchQuery('')}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 text-stone-400 hover:text-stone-700 cursor-pointer"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>
          </div>

          {/* Right Controls */}
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setIsOrdersHistoryOpen(true)}
              className="px-3 py-2 rounded-xl bg-stone-100 hover:bg-stone-200/80 text-stone-800 text-xs font-bold btn-press flex items-center gap-1.5 cursor-pointer border border-stone-200/80"
            >
              <QrCode className="w-4 h-4 text-brand-600" />
              <span className="hidden sm:inline">My Orders</span>
              {myOrders.length > 0 && (
                <span className="px-1.5 py-0.2 rounded-full bg-brand-600 text-white font-mono text-[10px]">
                  {myOrders.length}
                </span>
              )}
            </button>

            <button
              type="button"
              onClick={() => setIsCartOpen(true)}
              className="px-3.5 py-2 rounded-xl bg-stone-900 hover:bg-stone-800 text-white text-xs font-bold btn-press flex items-center gap-2 cursor-pointer"
            >
              <ShoppingBag className="w-4 h-4 text-brand-500" />
              <span className="hidden sm:inline">Tray</span>
              <span className="px-1.5 py-0.5 rounded-md bg-brand-600 text-white font-mono text-[11px] font-bold">
                {cartSummary.totalCount}
              </span>
              <span className="hidden lg:inline font-mono text-xs text-stone-300 border-l border-stone-700 pl-2">
                ₹{cartSummary.grandTotal}
              </span>
            </button>

            <div className="flex items-center gap-2 pl-2 border-l border-stone-200">
              <div className="hidden xl:block text-right">
                <p className="text-xs font-bold text-stone-900 leading-none">{currentUser?.name}</p>
                <p className="text-[11px] font-mono text-stone-500 mt-0.5">{currentUser?.roll}</p>
              </div>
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
        </div>

        {/* Mobile Search Row */}
        <div className="md:hidden px-4 pb-2.5">
          <div className="relative w-full">
            <Search className="w-4 h-4 text-stone-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search menu items..."
              className="w-full pl-9 pr-8 py-2 rounded-xl bg-stone-100 border border-stone-200 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery('')}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 text-stone-400"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 pb-28">
        {/* Active Order Live Tracker */}
        {activeLiveOrder && (
          <div className="mb-6 p-4 rounded-2xl bg-white border border-stone-200 shadow-card flex flex-col sm:flex-row sm:items-center justify-between gap-3 animate-enter">
            <div className="flex items-center gap-3">
              <div
                className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${
                  activeLiveOrder.status === 'READY'
                    ? 'bg-emerald-100 text-emerald-700'
                    : 'bg-amber-100 text-amber-700'
                }`}
              >
                {activeLiveOrder.status === 'READY' ? (
                  <BellRing className="w-5 h-5" />
                ) : (
                  <Clock className="w-5 h-5" />
                )}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono font-extrabold text-sm text-stone-900">
                    #{activeLiveOrder.token}
                  </span>
                  <span
                    className={`px-2 py-0.5 rounded-md text-[10px] font-extrabold ${
                      activeLiveOrder.status === 'READY'
                        ? 'bg-emerald-600 text-white'
                        : 'bg-amber-500 text-white'
                    }`}
                  >
                    {activeLiveOrder.status === 'READY'
                      ? 'READY FOR PICKUP'
                      : 'PREPARING IN KITCHEN'}
                  </span>
                </div>
                <p className="text-xs text-stone-500 mt-0.5">
                  {activeLiveOrder.items.map((i) => `${i.name} ×${i.qty}`).join(', ')} • Paid ₹
                  {activeLiveOrder.totalPaid}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setActiveQRModalOrder(activeLiveOrder)}
              className="px-3.5 py-2 rounded-xl bg-stone-900 hover:bg-stone-800 text-white text-xs font-bold btn-press flex items-center gap-1.5 self-start sm:self-auto cursor-pointer"
            >
              <QrCode className="w-3.5 h-3.5 text-brand-400" />
              <span>Show QR Pass</span>
            </button>
          </div>
        )}

        {/* Filter Bar */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
          <div className="flex items-center gap-2 overflow-x-auto no-scrollbar py-1">
            {categories.map((c) => {
              const active = activeCategory === c.key;
              return (
                <button
                  key={c.key}
                  type="button"
                  onClick={() => setActiveCategory(c.key)}
                  className={`px-3.5 py-2 rounded-xl text-xs font-bold whitespace-nowrap flex items-center gap-2 transition-colors btn-press cursor-pointer ${
                    active
                      ? 'bg-brand-600 text-white'
                      : 'bg-white text-stone-600 hover:text-stone-900 border border-stone-200'
                  }`}
                >
                  <span>{c.label}</span>
                  <span
                    className={`font-mono text-[10px] px-1.5 py-0.2 rounded ${
                      active ? 'bg-white/20 text-white' : 'bg-stone-100 text-stone-500'
                    }`}
                  >
                    {c.count}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="inline-flex items-center p-1 bg-white rounded-xl border border-stone-200 self-start sm:self-auto shrink-0">
            <button
              type="button"
              onClick={() => setDietFilter('all')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold cursor-pointer ${
                dietFilter === 'all'
                  ? 'bg-stone-900 text-white'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              All
            </button>
            <button
              type="button"
              onClick={() => setDietFilter('veg')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 cursor-pointer ${
                dietFilter === 'veg'
                  ? 'bg-stone-900 text-white'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              <span className="w-2.5 h-2.5 rounded-xs border border-emerald-600 flex items-center justify-center">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
              </span>
              Veg
            </button>
            <button
              type="button"
              onClick={() => setDietFilter('nonveg')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 cursor-pointer ${
                dietFilter === 'nonveg'
                  ? 'bg-stone-900 text-white'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              <span className="w-2.5 h-2.5 rounded-xs border border-rose-600 flex items-center justify-center">
                <span className="w-1.5 h-1.5 rounded-full bg-rose-600"></span>
              </span>
              Non-Veg
            </button>
          </div>
        </div>

        {/* Summary */}
        <div className="flex items-center justify-between mb-4">
          <p className="text-xs font-semibold text-stone-500">
            Showing {filteredItems.length} of {menuItems.length} items
          </p>
          <span className="text-xs text-stone-400">
            Tap <strong className="text-stone-600">Add +</strong> to select quantity
          </span>
        </div>

        {/* Photo-Driven Food Grid */}
        {filteredItems.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 sm:gap-5">
            {filteredItems.map((item) => {
              const qty = cart[item.id] || 0;
              const soldOut = !item.inStock;

              return (
                <article
                  key={item.id}
                  className={`bg-white rounded-2xl border ${
                    soldOut
                      ? 'border-stone-200 opacity-75'
                      : qty > 0
                      ? 'border-brand-500 ring-2 ring-brand-500/15'
                      : 'border-stone-200 hover:border-stone-300'
                  } shadow-card transition-all overflow-hidden flex flex-col`}
                >
                  <div className="relative aspect-[4/3] w-full bg-stone-100 overflow-hidden">
                    <img
                      src={item.img}
                      alt={item.name}
                      loading="lazy"
                      onError={(e) => {
                        e.currentTarget.onerror = null;
                        e.currentTarget.src = getFallbackSVG(item.name, item.category);
                      }}
                      className={`w-full h-full object-cover ${
                        soldOut ? 'grayscale' : 'hover:scale-105 transition-transform duration-300'
                      }`}
                    />
                    <span className="absolute top-2.5 left-2.5 px-2 py-0.5 rounded-md bg-white/95 text-[11px] font-bold text-stone-700 border border-stone-200/60">
                      {item.sub}
                    </span>
                    <span
                      title={item.veg ? 'Vegetarian' : 'Non-Vegetarian'}
                      className="absolute top-2.5 right-2.5 w-5 h-5 rounded-md bg-white/95 flex items-center justify-center border border-stone-200/60"
                    >
                      <span
                        className={`w-3 h-3 rounded-xs border ${
                          item.veg ? 'border-emerald-600' : 'border-rose-600'
                        } flex items-center justify-center`}
                      >
                        <span
                          className={`w-1.5 h-1.5 rounded-full ${
                            item.veg ? 'bg-emerald-600' : 'bg-rose-600'
                          }`}
                        ></span>
                      </span>
                    </span>
                    {soldOut && (
                      <div className="absolute inset-0 bg-stone-900/45 flex items-center justify-center">
                        <span className="px-3 py-1 rounded-lg bg-stone-900 text-white text-xs font-extrabold uppercase tracking-wider">
                          Sold Out
                        </span>
                      </div>
                    )}
                  </div>

                  <div className="p-4 flex-1 flex flex-col justify-between">
                    <div>
                      <h3 className="font-bold text-sm sm:text-base text-stone-900 leading-snug">
                        {item.name}
                      </h3>
                      <p className="text-[11px] text-stone-400 capitalize mt-0.5">{item.category}</p>
                    </div>

                    <div className="mt-3.5 pt-3 border-t border-stone-100 flex items-center justify-between gap-2">
                      <span className="text-lg font-extrabold font-mono text-stone-900">
                        ₹{item.price}
                      </span>
                      <div>
                        {!item.inStock ? (
                          <span className="px-3 py-1.5 rounded-xl bg-stone-100 text-stone-400 text-xs font-bold">
                            Unavailable
                          </span>
                        ) : qty <= 0 ? (
                          <button
                            type="button"
                            onClick={() => onUpdateItemCount(item.id, 1)}
                            className="px-3.5 py-2 rounded-xl bg-brand-50 hover:bg-brand-600 text-brand-700 hover:text-white border border-brand-200 hover:border-brand-600 font-bold text-xs btn-press flex items-center gap-1 cursor-pointer"
                          >
                            <span>Add</span>
                            <Plus className="w-3.5 h-3.5" />
                          </button>
                        ) : (
                          <div className="inline-flex items-center bg-stone-900 text-white rounded-xl p-0.5">
                            <button
                              type="button"
                              onClick={() => onUpdateItemCount(item.id, -1)}
                              className="w-7 h-7 rounded-lg hover:bg-stone-700 flex items-center justify-center text-stone-200 cursor-pointer"
                            >
                              <Minus className="w-3.5 h-3.5" />
                            </button>
                            <span className="w-7 text-center font-mono font-bold text-xs text-brand-400">
                              {qty}
                            </span>
                            <button
                              type="button"
                              onClick={() => onUpdateItemCount(item.id, 1)}
                              className="w-7 h-7 rounded-lg bg-brand-600 hover:bg-brand-500 flex items-center justify-center text-white cursor-pointer"
                            >
                              <Plus className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        ) : (
          <div className="py-14 text-center bg-white rounded-2xl border border-stone-200">
            <p className="text-base font-bold text-stone-900">No dishes match your filter</p>
            <p className="text-xs text-stone-500 mt-1">
              Try clearing your search or switching categories.
            </p>
            <button
              type="button"
              onClick={resetFilters}
              className="mt-4 px-4 py-2 rounded-xl bg-stone-900 text-white text-xs font-bold cursor-pointer"
            >
              Show All Items
            </button>
          </div>
        )}
      </main>

      {/* Bottom Floating Tray Bar */}
      <div
        className={`fixed bottom-4 left-4 right-4 sm:left-auto sm:right-6 sm:w-96 z-30 transition-all duration-200 ${
          cartSummary.totalCount > 0
            ? 'translate-y-0 opacity-100 pointer-events-auto'
            : 'translate-y-28 opacity-0 pointer-events-none'
        }`}
      >
        <button
          type="button"
          onClick={() => setIsCartOpen(true)}
          className="w-full p-3.5 rounded-2xl bg-stone-900 hover:bg-stone-800 text-white shadow-elevated border border-stone-700 flex items-center justify-between btn-press cursor-pointer"
        >
          <div className="flex items-center gap-3">
            <span className="w-9 h-9 rounded-xl bg-brand-600 text-white font-mono font-bold text-sm flex items-center justify-center">
              {cartSummary.totalCount}
            </span>
            <div className="text-left">
              <span className="text-[11px] text-stone-400 block leading-none">Tray Total</span>
              <span className="text-base font-extrabold font-mono text-white">
                ₹{cartSummary.grandTotal}
              </span>
            </div>
          </div>
          <div className="flex items-center gap-1 text-xs font-bold text-brand-400">
            <span>Checkout &amp; Pay</span>
            <ChevronRight className="w-4 h-4" />
          </div>
        </button>
      </div>

      {/* Slide-Over Cart Drawer */}
      {isCartOpen && (
        <div className="fixed inset-0 z-40">
          <div
            onClick={() => setIsCartOpen(false)}
            className="fixed inset-0 bg-stone-950/50 backdrop-blur-xs"
          />
          <aside className="fixed top-0 right-0 bottom-0 w-full max-w-md bg-white shadow-2xl flex flex-col z-10 animate-enter">
            <div className="px-5 py-4 border-b border-stone-200 flex items-center justify-between bg-stone-50">
              <div>
                <h2 className="text-base font-extrabold text-stone-900">Your Food Tray</h2>
                <p className="text-xs text-stone-500">
                  {cartSummary.totalCount} {cartSummary.totalCount === 1 ? 'item' : 'items'}
                </p>
              </div>
              <div className="flex items-center gap-2">
                {cartSummary.totalCount > 0 && (
                  <button
                    type="button"
                    onClick={onClearCart}
                    className="text-xs font-bold text-rose-600 hover:bg-rose-50 px-2.5 py-1.5 rounded-lg cursor-pointer"
                  >
                    Clear
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => setIsCartOpen(false)}
                  className="p-2 rounded-xl hover:bg-stone-200/70 text-stone-500 cursor-pointer"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-5 space-y-3">
              {cartSummary.items.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center py-12">
                  <p className="text-sm font-bold text-stone-900">Your tray is empty</p>
                  <p className="text-xs text-stone-500 mt-1">
                    Select items from the food grid to place an order.
                  </p>
                </div>
              ) : (
                cartSummary.items.map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center gap-3 p-3 rounded-xl bg-stone-50 border border-stone-200/80"
                  >
                    <img
                      src={item.img}
                      onError={(e) => {
                        e.currentTarget.onerror = null;
                        e.currentTarget.src = getFallbackSVG(item.name, item.category);
                      }}
                      alt={item.name}
                      className="w-14 h-14 rounded-lg object-cover shrink-0 border border-stone-200"
                    />
                    <div className="flex-1 min-w-0">
                      <h4 className="font-bold text-xs sm:text-sm text-stone-900 truncate">
                        {item.name}
                      </h4>
                      <p className="text-xs font-mono text-stone-500">
                        ₹{item.price} × {item.qty}
                      </p>
                      <p className="text-xs font-extrabold font-mono text-stone-900 mt-0.5">
                        ₹{item.lineTotal}
                      </p>
                    </div>
                    <div className="inline-flex items-center bg-white border border-stone-200 rounded-lg p-0.5">
                      <button
                        type="button"
                        onClick={() => onUpdateItemCount(item.id, -1)}
                        className="w-6 h-6 rounded hover:bg-stone-100 flex items-center justify-center text-stone-700 cursor-pointer"
                      >
                        <Minus className="w-3 h-3" />
                      </button>
                      <span className="w-6 text-center font-mono font-bold text-xs">{item.qty}</span>
                      <button
                        type="button"
                        onClick={() => onUpdateItemCount(item.id, 1)}
                        className="w-6 h-6 rounded hover:bg-brand-50 text-brand-600 flex items-center justify-center cursor-pointer"
                      >
                        <Plus className="w-3 h-3" />
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>

            {cartSummary.items.length > 0 && (
              <div className="border-t border-stone-200 p-5 bg-stone-50 space-y-4">
                <div>
                  <label className="block text-[11px] font-bold uppercase tracking-wider text-stone-500 mb-2">
                    Payment Method
                  </label>
                  <div className="grid grid-cols-3 gap-2">
                    {[
                      { label: 'UPI / GPay', icon: Smartphone },
                      { label: 'Student Wallet', icon: Wallet },
                      { label: 'Card', icon: CreditCard },
                    ].map(({ label, icon: Icon }) => (
                      <button
                        key={label}
                        type="button"
                        onClick={() => setPaymentMethod(label)}
                        className={`py-2 px-2 rounded-xl text-xs font-bold flex flex-col items-center gap-1 cursor-pointer ${
                          paymentMethod === label
                            ? 'border-2 border-brand-600 bg-brand-50 text-brand-700'
                            : 'border border-stone-200 bg-white text-stone-600'
                        }`}
                      >
                        <Icon className="w-4 h-4" />
                        <span>{label === 'Student Wallet' ? 'ID Wallet' : label}</span>
                      </button>
                    ))}
                  </div>
                </div>

                <div className="bg-white rounded-xl p-3.5 border border-stone-200 space-y-1.5 text-xs">
                  <div className="flex justify-between text-stone-500">
                    <span>Item Subtotal</span>
                    <span className="font-mono font-semibold text-stone-800">
                      ₹{cartSummary.subtotal}
                    </span>
                  </div>
                  <div className="flex justify-between text-stone-500">
                    <span>Counter Service Fee</span>
                    <span className="font-mono font-semibold text-emerald-600">₹0</span>
                  </div>
                  <div className="pt-2 border-t border-dashed border-stone-200 flex justify-between items-center text-sm">
                    <span className="font-extrabold text-stone-900">Total Payable</span>
                    <span className="text-lg font-extrabold font-mono text-stone-900">
                      ₹{cartSummary.grandTotal}
                    </span>
                  </div>
                </div>

                <button
                  type="button"
                  disabled={isProcessingPayment}
                  onClick={handleCheckout}
                  className="w-full py-3.5 px-5 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-extrabold text-sm btn-press flex items-center justify-center gap-2 cursor-pointer"
                >
                  <QrCode className="w-4 h-4" />
                  <span>
                    {isProcessingPayment
                      ? `Processing ${paymentMethod}...`
                      : `Pay ₹${cartSummary.grandTotal} & Generate QR`}
                  </span>
                </button>
              </div>
            )}
          </aside>
        </div>
      )}

      {/* Digital Pickup QR Pass Modal */}
      {activeQRModalOrder && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-stone-950/75 backdrop-blur-xs overflow-y-auto">
          <div className="w-full max-w-md bg-white rounded-2xl shadow-2xl overflow-hidden animate-modal my-auto border border-stone-200">
            <div className="bg-stone-900 text-white px-5 py-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
                <h3 className="text-sm font-extrabold">Digital Pickup Pass</h3>
              </div>
              <button
                type="button"
                onClick={() => setActiveQRModalOrder(null)}
                className="p-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-white cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5">
              <div className="bg-stone-50 border border-dashed border-stone-300 rounded-2xl p-5 text-center">
                <div className="flex items-center justify-between mb-3">
                  <span className="font-mono text-base font-extrabold text-brand-600 bg-brand-50 px-2.5 py-1 rounded-lg border border-brand-200">
                    #{activeQRModalOrder.token}
                  </span>
                  <span
                    className={`px-2.5 py-1 rounded-full text-[11px] font-bold ${
                      activeQRModalOrder.status === 'READY'
                        ? 'bg-emerald-100 text-emerald-800'
                        : activeQRModalOrder.status === 'COMPLETED'
                        ? 'bg-stone-200 text-stone-700'
                        : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {activeQRModalOrder.status === 'READY'
                      ? 'READY AT COUNTER'
                      : activeQRModalOrder.status === 'COMPLETED'
                      ? 'COLLECTED'
                      : 'PREPARING'}
                  </span>
                </div>

                <div className="bg-white p-3 rounded-xl border border-stone-200 inline-block mx-auto shadow-2xs">
                  <QRCodeCanvas
                    id="student-qr-canvas"
                    value={JSON.stringify({
                      token: activeQRModalOrder.token,
                      roll: activeQRModalOrder.studentRoll,
                      status: activeQRModalOrder.status,
                      paid: activeQRModalOrder.totalPaid,
                    })}
                    size={176}
                    level="M"
                    fgColor="#1C1917"
                    bgColor="#FFFFFF"
                  />
                </div>

                <p className="mt-2.5 text-[11px] text-stone-500">
                  Present this QR code at the pickup counter
                </p>

                <div className="mt-4 pt-3 border-t border-stone-200 grid grid-cols-2 gap-2 text-left text-xs">
                  <div>
                    <span className="text-stone-400 block text-[10px] uppercase font-bold">
                      Student
                    </span>
                    <span className="font-bold text-stone-800 truncate block">
                      {activeQRModalOrder.studentName} ({activeQRModalOrder.studentRoll})
                    </span>
                  </div>
                  <div className="text-right">
                    <span className="text-stone-400 block text-[10px] uppercase font-bold">
                      Paid Amount
                    </span>
                    <span className="font-mono font-extrabold text-emerald-600 text-sm">
                      ₹{activeQRModalOrder.totalPaid}
                    </span>
                  </div>
                </div>
              </div>

              <div className="mt-4">
                <p className="text-[11px] font-bold uppercase tracking-wider text-stone-400 mb-1.5">
                  Order Summary
                </p>
                <div className="max-h-32 overflow-y-auto space-y-1 text-xs">
                  {activeQRModalOrder.items.map((i, idx) => (
                    <div
                      key={idx}
                      className="flex items-center justify-between py-1 border-b border-stone-100 last:border-0"
                    >
                      <span className="font-semibold text-stone-700">
                        {i.name} <span className="font-mono text-stone-400">×{i.qty}</span>
                      </span>
                      <span className="font-mono font-bold text-stone-900">₹{i.lineTotal}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-2.5">
                <button
                  type="button"
                  onClick={handleDownloadQR}
                  className="py-2.5 px-4 rounded-xl bg-stone-100 hover:bg-stone-200 text-stone-900 font-bold text-xs btn-press flex items-center justify-center gap-1.5 cursor-pointer"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>Save QR Image</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveQRModalOrder(null)}
                  className="py-2.5 px-4 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-bold text-xs btn-press cursor-pointer"
                >
                  Done
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Student Orders History Modal */}
      {isOrdersHistoryOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-stone-950/70 backdrop-blur-xs">
          <div className="w-full max-w-lg bg-white rounded-2xl shadow-2xl overflow-hidden animate-modal max-h-[85vh] flex flex-col border border-stone-200">
            <div className="px-5 py-4 border-b border-stone-200 flex items-center justify-between bg-stone-50">
              <div>
                <h3 className="text-base font-extrabold text-stone-900">
                  My Orders &amp; QR Passes
                </h3>
                <p className="text-xs text-stone-500">Live status synced with canteen counter</p>
              </div>
              <button
                type="button"
                onClick={() => setIsOrdersHistoryOpen(false)}
                className="p-1.5 rounded-xl hover:bg-stone-200/70 text-stone-500 cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="p-5 overflow-y-auto space-y-3 flex-1">
              {myOrders.length === 0 ? (
                <div className="text-center py-10">
                  <p className="text-sm font-bold text-stone-900">No orders yet</p>
                  <p className="text-xs text-stone-500 mt-1">
                    Your paid orders and QR pickup passes will appear here.
                  </p>
                </div>
              ) : (
                myOrders.map((ord) => (
                  <div
                    key={ord.token}
                    onClick={() => {
                      setIsOrdersHistoryOpen(false);
                      setActiveQRModalOrder(ord);
                    }}
                    className="p-4 rounded-xl bg-stone-50 hover:bg-brand-50/50 border border-stone-200 hover:border-brand-300 transition-colors cursor-pointer flex items-center justify-between gap-3"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-extrabold text-sm text-stone-900">
                          #{ord.token}
                        </span>
                        {ord.status === 'READY' ? (
                          <span className="px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-800 text-[10px] font-extrabold">
                            READY AT COUNTER
                          </span>
                        ) : ord.status === 'COMPLETED' ? (
                          <span className="px-2 py-0.5 rounded-md bg-stone-200 text-stone-700 text-[10px] font-extrabold">
                            COLLECTED
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded-md bg-amber-100 text-amber-800 text-[10px] font-extrabold">
                            PREPARING
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-stone-600 mt-1">
                        {ord.items.map((i) => `${i.name} ×${i.qty}`).join(', ')}
                      </p>
                      <p className="text-[11px] font-mono text-stone-400 mt-1">
                        {ord.timestamp} • {ord.paymentMethod}
                      </p>
                    </div>
                    <div className="text-right shrink-0">
                      <p className="font-mono font-extrabold text-sm text-stone-900">
                        ₹{ord.totalPaid}
                      </p>
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-brand-600 mt-1">
                        <QrCode className="w-3.5 h-3.5" /> QR Pass
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
