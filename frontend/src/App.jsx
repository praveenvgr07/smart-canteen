import React, { useState, useEffect, useCallback } from 'react';
import {
  INITIAL_MENU_ITEMS,
  STORAGE_KEYS,
  PHOTO_BANK,
  refreshMenuImages,
} from './data/menuData';
import UnifiedAuthView from './components/UnifiedAuthView';
import StudentPortal from './components/StudentPortal';
import OwnerDashboard from './components/OwnerDashboard';

const removeSavedSeedOrders = (savedOrders) => {
  const seedTokens = new Set(['ORD-1041', 'ORD-1042', 'ORD-1043', 'ORD-1039']);
  return Array.isArray(savedOrders)
    ? savedOrders.filter((order) => !seedTokens.has(order.token))
    : [];
};

export default function App() {
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEYS.SESSION);
      if (!saved) return null;
      const parsed = JSON.parse(saved);
      if (parsed && !parsed.role) parsed.role = 'student';
      return parsed;
    } catch {
      return null;
    }
  });

  const [menuItems, setMenuItems] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEYS.MENU);
      return saved
        ? refreshMenuImages(JSON.parse(saved))
        : INITIAL_MENU_ITEMS;
    } catch {
      return INITIAL_MENU_ITEMS;
    }
  });

  const [orders, setOrders] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEYS.ORDERS);
      if (!saved) return [];
      return removeSavedSeedOrders(JSON.parse(saved));
    } catch {
      return [];
    }
  });

  const [cart, setCart] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEYS.CART);
      return saved ? JSON.parse(saved) : {};
    } catch {
      return {};
    }
  });

  const [backendApiUrl, setBackendApiUrl] = useState(
    () => (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1').replace(/\/$/, '')
  );
  const [toasts, setToasts] = useState([]);

  const showToast = useCallback((msg, type = 'default') => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, msg, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 2400);
  }, []);

  // Persist changes to localStorage
  useEffect(() => {
    localStorage.setItem(STORAGE_KEYS.MENU, JSON.stringify(menuItems));
  }, [menuItems]);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEYS.ORDERS, JSON.stringify(orders));
  }, [orders]);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEYS.CART, JSON.stringify(cart));
  }, [cart]);

  // Cross-tab real-time sync
  useEffect(() => {
    const handleStorageSync = (e) => {
      if (e.key === STORAGE_KEYS.MENU && e.newValue) {
        setMenuItems(refreshMenuImages(JSON.parse(e.newValue)));
      } else if (e.key === STORAGE_KEYS.ORDERS && e.newValue) {
        setOrders(removeSavedSeedOrders(JSON.parse(e.newValue)));
      } else if (e.key === STORAGE_KEYS.SESSION) {
        setCurrentUser(e.newValue ? JSON.parse(e.newValue) : null);
      }
    };
    window.addEventListener('storage', handleStorageSync);
    return () => window.removeEventListener('storage', handleStorageSync);
  }, []);

  // Remove sold-out items from student cart automatically
  useEffect(() => {
    setCart((prev) => {
      let changed = false;
      const next = { ...prev };
      Object.keys(next).forEach((id) => {
        const item = menuItems.find((m) => m.id === id);
        if (!item || !item.inStock) {
          delete next[id];
          changed = true;
        }
      });
      return changed ? next : prev;
    });
  }, [menuItems]);

  const handleLoginSuccess = (user) => {
    setCurrentUser(user);
    localStorage.setItem(STORAGE_KEYS.SESSION, JSON.stringify(user));
    showToast(
      user.role === 'owner'
        ? `Signed in as ${user.name}`
        : `Signed in as ${user.name} (${user.roll})`,
      'success'
    );
  };

  const handleLogout = () => {
    localStorage.removeItem(STORAGE_KEYS.SESSION);
    setCurrentUser(null);
  };

  // Student cart handlers
  const handleUpdateItemCount = (itemId, delta) => {
    const item = menuItems.find((m) => m.id === itemId);
    if (!item || !item.inStock) return;
    setCart((prev) => {
      const nextQty = Math.max(0, (prev[itemId] || 0) + delta);
      const next = { ...prev };
      if (nextQty === 0) delete next[itemId];
      else next[itemId] = nextQty;
      return next;
    });
  };

  const handleClearCart = () => setCart({});

  const handlePlaceOrder = ({ items, totalPaid, paymentMethod }) => {
    const token = `ORD-${Math.floor(1050 + Math.random() * 8900)}`;
    const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    const newOrder = {
      token,
      status: 'PREPARING',
      timestamp: timeStr,
      studentName: currentUser?.name || 'Student',
      studentRoll: currentUser?.roll || 'N/A',
      paymentMethod,
      totalPaid,
      items: items.map((i) => ({
        id: i.id,
        name: i.name,
        qty: i.qty,
        price: i.price,
        lineTotal: i.lineTotal,
      })),
    };

    setOrders((prev) => [newOrder, ...prev]);
    setCart({});
    showToast(`Order #${token} sent to kitchen!`, 'success');
    return newOrder;
  };

  // Owner handlers
  const handleAdvanceOrderStatus = (token, nextStatus) => {
    setOrders((prev) =>
      prev.map((o) => (o.token === token ? { ...o, status: nextStatus } : o))
    );
    showToast(
      nextStatus === 'READY'
        ? `#${token} moved to Ready for Pickup`
        : `#${token} verified & collected`,
      'success'
    );
  };

  const handleToggleStock = (id) => {
    const target = menuItems.find((m) => m.id === id);
    if (!target) return;
    setMenuItems((prev) =>
      prev.map((m) => (m.id === id ? { ...m, inStock: !m.inStock } : m))
    );
    showToast(`${target.name} marked ${!target.inStock ? 'In Stock' : 'Sold Out'}`);
  };

  const handleUpdatePrice = (id, newVal) => {
    const price = parseInt(newVal, 10);
    if (isNaN(price) || price < 1) return;
    setMenuItems((prev) => prev.map((m) => (m.id === id ? { ...m, price } : m)));
  };

  const handleMarkAllInStock = () => {
    setMenuItems((prev) => prev.map((m) => ({ ...m, inStock: true })));
    showToast('All menu items set to In Stock', 'success');
  };

  const handleAddNewDish = ({ name, category, price, veg }) => {
    const newId = `F${String(menuItems.length + 1).padStart(3, '0')}`;
    const fallbackPhoto =
      category === 'breakfast'
        ? PHOTO_BANK.masalaDosa
        : category === 'lunch'
        ? PHOTO_BANK.vegBiryani
        : category === 'snacks'
        ? PHOTO_BANK.samosa
        : PHOTO_BANK.chai;

    const newItem = {
      id: newId,
      name,
      sub: 'Today Special',
      category,
      price,
      veg,
      inStock: true,
      img: fallbackPhoto,
    };

    setMenuItems((prev) => [newItem, ...prev]);
    showToast(`Added "${name}" to live student menu`, 'success');
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Toast Notifications */}
      <div className="fixed bottom-20 sm:bottom-5 right-4 sm:right-5 z-50 flex flex-col gap-2 pointer-events-none">
        {toasts.map((t) => {
          const bg =
            t.type === 'error'
              ? 'bg-rose-600'
              : t.type === 'success'
              ? 'bg-emerald-700'
              : 'bg-stone-900';
          return (
            <div
              key={t.id}
              className={`${bg} text-white px-4 py-2.5 rounded-xl shadow-elevated text-xs font-bold flex items-center gap-2 animate-modal pointer-events-auto`}
            >
              <span className="w-1.5 h-1.5 rounded-full bg-white"></span>
              <span>{t.msg}</span>
            </div>
          );
        })}
      </div>

      {/* View Router */}
      {!currentUser ? (
        <UnifiedAuthView
          backendApiUrl={backendApiUrl}
          onLoginSuccess={handleLoginSuccess}
          showToast={showToast}
        />
      ) : currentUser.role === 'owner' ? (
        <OwnerDashboard
          menuItems={menuItems}
          orders={orders}
          backendApiUrl={backendApiUrl}
          accessToken={currentUser?.accessToken}
          onUpdateBackendUrl={setBackendApiUrl}
          onAdvanceOrderStatus={handleAdvanceOrderStatus}
          onToggleStock={handleToggleStock}
          onUpdatePrice={handleUpdatePrice}
          onMarkAllInStock={handleMarkAllInStock}
          onAddNewDish={handleAddNewDish}
          onLogout={handleLogout}
          showToast={showToast}
        />
      ) : (
        <StudentPortal
          currentUser={currentUser}
          menuItems={menuItems}
          orders={orders}
          cart={cart}
          onUpdateItemCount={handleUpdateItemCount}
          onClearCart={handleClearCart}
          onPlaceOrder={handlePlaceOrder}
          onLogout={handleLogout}
          showToast={showToast}
        />
      )}
    </div>
  );
}
