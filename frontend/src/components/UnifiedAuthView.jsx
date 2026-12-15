import React, { useState } from 'react';
import { Utensils, ArrowRight, Sparkles } from 'lucide-react';
import { apiRequest, getApiErrorMessage } from '../utils/apiClient';

export default function UnifiedAuthView({ backendApiUrl, onLoginSuccess, showToast }) {
  const [authTab, setAuthTab] = useState('login'); // 'login' | 'register'
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Registration fields
  const [regName, setRegName] = useState('');
  const [regRoll, setRegRoll] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regDept, setRegDept] = useState('Computer Science');
  const [regPassword, setRegPassword] = useState('');

  const loginWithBackend = async (identifierValue, passwordValue) => {
    const data = await apiRequest(backendApiUrl, '/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        username_or_email: identifierValue,
        password: passwordValue,
      }),
    });
    const backendUser = data.user;
    const isOwner = backendUser.role !== 'Customer';
    onLoginSuccess({
      role: isOwner ? 'owner' : 'student',
      name: backendUser.full_name,
      roll: backendUser.username,
      dept: isOwner ? 'Canteen Operations' : regDept,
      accessToken: data.access_token,
      backendRole: backendUser.role,
    });
  };

  const handleUnifiedLogin = async (e) => {
    e.preventDefault();
    const idTrimmed = identifier.trim();
    if (!idTrimmed || !password) return;
    setLoginError('');
    setIsSubmitting(true);

    try {
      await loginWithBackend(idTrimmed, password);
    } catch (error) {
      setLoginError(getApiErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleStudentRegister = async (e) => {
    e.preventDefault();
    const name = regName.trim();
    const roll = regRoll.trim().toUpperCase();
    const email = regEmail.trim();
    if (!name || !roll || !email || !regPassword) return;
    setLoginError('');
    setIsSubmitting(true);

    try {
      await apiRequest(backendApiUrl, '/auth/register', {
        method: 'POST',
        body: JSON.stringify({
          username: roll,
          email,
          full_name: name,
          password: regPassword,
        }),
      });
      await loginWithBackend(email, regPassword);
      showToast(`Registered & signed in as ${name} (${roll})`, 'success');
    } catch (error) {
      setLoginError(getApiErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 sm:p-6 bg-[#FAFAF9]">
      <div className="w-full max-w-md bg-white rounded-3xl border border-stone-200 shadow-card p-6 sm:p-8 animate-enter">
        {/* Brand Header */}
        <div className="flex items-center gap-3 pb-6 border-b border-stone-100">
          <div className="w-11 h-11 rounded-2xl bg-brand-600 text-white flex items-center justify-center shadow-sm">
            <Utensils className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-extrabold tracking-tight text-stone-900 leading-none">CampusBite</h1>
            <p className="text-xs text-stone-500 mt-1">Unified Student Self-Order &amp; Counter Portal</p>
          </div>
        </div>

        {/* Auth Switcher */}
        <div className="grid grid-cols-2 gap-1 bg-stone-100 p-1 rounded-xl mt-5 border border-stone-200/70">
          <button
            type="button"
            onClick={() => {
              setAuthTab('login');
              setLoginError('');
            }}
            className={
              authTab === 'login'
                ? 'py-2 rounded-lg text-xs font-bold bg-white text-stone-900 shadow-2xs transition-all cursor-pointer'
                : 'py-2 rounded-lg text-xs font-semibold text-stone-500 hover:text-stone-900 transition-all cursor-pointer'
            }
          >
            Sign In (Student / Admin)
          </button>
          <button
            type="button"
            onClick={() => {
              setAuthTab('register');
              setLoginError('');
            }}
            className={
              authTab === 'register'
                ? 'py-2 rounded-lg text-xs font-bold bg-white text-stone-900 shadow-2xs transition-all cursor-pointer'
                : 'py-2 rounded-lg text-xs font-semibold text-stone-500 hover:text-stone-900 transition-all cursor-pointer'
            }
          >
            Student Register
          </button>
        </div>

        {authTab === 'login' ? (
          <form onSubmit={handleUnifiedLogin} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-bold text-stone-700 mb-1.5">
                Roll Number / Admin Email
              </label>
              <input
                type="text"
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="Enter roll number or admin email"
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-700 mb-1.5">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
              />
            </div>

            {loginError && (
              <div className="text-xs font-semibold text-rose-600 bg-rose-50 border border-rose-200 rounded-xl p-2.5">
                {loginError}
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-3 px-4 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-bold text-sm btn-press flex items-center justify-center gap-2 cursor-pointer"
            >
              <span>{isSubmitting ? 'Authenticating...' : 'Continue to Portal'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>

          </form>
        ) : (
          <form onSubmit={handleStudentRegister} className="mt-5 space-y-3.5">
            <div>
              <label className="block text-xs font-bold text-stone-700 mb-1">Full Name</label>
              <input
                type="text"
                required
                value={regName}
                onChange={(e) => setRegName(e.target.value)}
                placeholder="Enter full name"
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
              />
            </div>

            <div className="grid grid-cols-2 gap-2.5">
              <div>
                <label className="block text-xs font-bold text-stone-700 mb-1">Roll Number</label>
                <input
                  type="text"
                  required
                  value={regRoll}
                  onChange={(e) => setRegRoll(e.target.value)}
                  placeholder="Enter roll number"
                  className="w-full px-3 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 font-mono text-sm uppercase"
                />
              </div>
              <div>
                <label className="block text-xs font-bold text-stone-700 mb-1">Department</label>
                <select
                  value={regDept}
                  onChange={(e) => setRegDept(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
                >
                  <option>Computer Science</option>
                  <option>Electronics</option>
                  <option>Mechanical</option>
                  <option>Information Tech</option>
                  <option>Civil Engg</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-700 mb-1">College Email</label>
              <input
                type="email"
                required
                value={regEmail}
                onChange={(e) => setRegEmail(e.target.value)}
                placeholder="student@college.edu"
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-stone-700 mb-1">Create Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={regPassword}
                onChange={(e) => setRegPassword(e.target.value)}
                placeholder="8+ chars, uppercase, lowercase, number & symbol"
                className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 bg-stone-50 focus:bg-white focus:outline-none focus:border-brand-600 text-sm"
              />
            </div>

            {loginError && (
              <div className="text-xs font-semibold text-rose-600 bg-rose-50 border border-rose-200 rounded-xl p-2.5">
                {loginError}
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-3 px-4 rounded-xl bg-brand-600 hover:bg-brand-700 text-white font-bold text-sm btn-press flex items-center justify-center gap-2 cursor-pointer"
            >
              <Sparkles className="w-4 h-4" />
              <span>{isSubmitting ? 'Creating Account...' : 'Create Student Account'}</span>
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
