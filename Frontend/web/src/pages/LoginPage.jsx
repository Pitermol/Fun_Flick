import { useState } from 'react';
import { login } from '../api/client';

export default function LoginPage({ onLogin }) {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    if (!email.trim()) return;
    setLoading(true);
    setError('');
    try {
      const res = await login(email.trim());
      if (res.status === 0 || res.id) {
        onLogin(res.id, res.core?.status ?? 0);
      } else {
        setError(res.error_def || 'Ошибка входа');
      }
    } catch (err) {
      setError('Не удалось подключиться к серверу');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page page-center" id="login-page">
      <div className="bg-decoration bg-decoration-1" />
      <div className="bg-decoration bg-decoration-2" />

      <div style={{ width: '100%', position: 'relative', zIndex: 1, textAlign: 'center' }}>
        <div style={{ marginBottom: 12 }}>
          <span style={{ fontSize: 48 }}>🎯</span>
        </div>
        <h1 className="heading-xl" style={{ marginBottom: 8 }}>
          Fun <span className="gradient-text">Flick</span>
        </h1>
        <p className="text-body" style={{ marginBottom: 40 }}>
          Найди идеальное занятие за секунды
        </p>

        <form onSubmit={handleSubmit} style={{ width: '100%' }}>
          <div className="input-group" style={{ marginBottom: 16 }}>
            <input
              id="login-email"
              type="email"
              className="input-field"
              placeholder="Введите email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
          </div>

          {error && (
            <p style={{ color: 'var(--danger)', fontSize: 14, marginBottom: 12 }}>{error}</p>
          )}

          <button
            id="login-submit"
            type="submit"
            className="btn btn-primary btn-full"
            disabled={loading || !email.trim()}
          >
            {loading ? <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2 }} /> : 'Начать'}
          </button>
        </form>

        <p className="text-small" style={{ marginTop: 24 }}>
          Свайпай активности • Получай рекомендации
        </p>
      </div>
    </div>
  );
}
