import { useState } from 'react';
import { createSession } from '../api/client';



const MOODS = [
  { emoji: '🎉', label: 'Развлечься', value: 'fun' },
  { emoji: '🧠', label: 'Подумать', value: 'intellectual' },
  { emoji: '😌', label: 'Расслабиться', value: 'relax' },
  { emoji: '🎨', label: 'Творить', value: 'creative' },
  { emoji: '🏃', label: 'Активность', value: 'active' },
  { emoji: '👥', label: 'Общение', value: 'social' },
];

export default function SessionFormPage({ userId, onSessionCreated, onBack }) {
  const [freeHours, setFreeHours] = useState(2);
  const [company, setCompany] = useState(1);
  const [place, setPlace] = useState('online');
  const [budget, setBudget] = useState(0); // 0, 1000, 3000, 99999 (unlimited)
  const [vibe, setVibe] = useState('');
  const [loading, setLoading] = useState(false);

  const canSubmit = vibe !== '';

  async function handleSubmit() {
    if (!canSubmit) return;
    setLoading(true);
    try {
      const res = await createSession(
        userId,
        freeHours,
        company,
        place,
        budget,
        vibe
      );
      if (res.status === 0 && res.batch) {
        onSessionCreated(res.id, res.batch);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page" id="session-form-page">
      <div className="header-bar">
        {onBack && (
          <button className="header-action" onClick={onBack} title="Назад" id="session-back">
            ←
          </button>
        )}
        <h1 className="heading-lg" style={{ flex: 1 }}>Настрой сессию</h1>
        <div style={{ width: onBack ? 40 : 0 }} />
      </div>
      <p className="text-body" style={{ marginBottom: 24 }}>
        Расскажи, что у тебя сейчас за ситуация
      </p>

      {/* Free Hours */}
      <div className="section">
        <div className="section-title">⏰ Свободное время</div>
        <div style={{ textAlign: 'center' }}>
          <div className="slider-value gradient-text">{freeHours} ч.</div>
          <input
            id="hours-slider"
            type="range"
            className="slider-input"
            min={0.5}
            max={8}
            step={0.5}
            value={freeHours}
            onChange={(e) => setFreeHours(Number(e.target.value))}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span className="text-small">30 мин</span>
            <span className="text-small">8 часов</span>
          </div>
        </div>
      </div>

      {/* Company */}
      <div className="section">
        <div className="section-title">👥 Размер компании</div>
        <div className="counter">
          <button
            className="counter-btn"
            onClick={() => setCompany(Math.max(1, company - 1))}
          >
            −
          </button>
          <span className="counter-value">{company}</span>
          <button
            className="counter-btn"
            onClick={() => setCompany(Math.min(20, company + 1))}
          >
            +
          </button>
          <span className="text-small" style={{ marginLeft: 8 }}>
            {company === 1 ? 'один' : company <= 3 ? 'пара друзей' : 'компания'}
          </span>
        </div>
      </div>

      {/* Place */}
      <div className="section">
        <div className="section-title">📍 Формат</div>
        <div className="toggle-group">
          <button
            id="place-online"
            className={`toggle-option ${place === 'online' ? 'active' : ''}`}
            onClick={() => setPlace('online')}
          >
            🌐 Онлайн
          </button>
          <button
            id="place-offline"
            className={`toggle-option ${place === 'offline' ? 'active' : ''}`}
            onClick={() => setPlace('offline')}
          >
            🏠 Оффлайн
          </button>
        </div>
      </div>

      {/* Budget */}
      <div className="section">
        <div className="section-title">💸 Бюджет</div>
        <div className="chips-container">
          <button
            className={`chip ${budget === 0 ? 'active' : ''}`}
            onClick={() => setBudget(0)}
          >
            Бесплатно (0 ₽)
          </button>
          <button
            className={`chip ${budget === 1000 ? 'active' : ''}`}
            onClick={() => setBudget(1000)}
          >
            До 1000 ₽
          </button>
          <button
            className={`chip ${budget === 3000 ? 'active' : ''}`}
            onClick={() => setBudget(3000)}
          >
            До 3000 ₽
          </button>
          <button
            className={`chip ${budget === 99999 ? 'active' : ''}`}
            onClick={() => setBudget(99999)}
          >
            Без ограничений
          </button>
        </div>
      </div>

      {/* Mood */}
      <div className="section">
        <div className="section-title">🎭 Настроение</div>
        <div className="mood-grid">
          {MOODS.map((mood) => (
            <button
              key={mood.value}
              className={`mood-card ${vibe === mood.value ? 'active' : ''}`}
              onClick={() => setVibe(mood.value)}
            >
              <span className="mood-emoji">{mood.emoji}</span>
              <span className="mood-label">{mood.label}</span>
            </button>
          ))}
        </div>
      </div>

      <button
        id="session-submit"
        className="btn btn-primary btn-full"
        onClick={handleSubmit}
        disabled={!canSubmit || loading}
        style={{ marginTop: 8, flexShrink: 0 }}
      >
        {loading ? <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2 }} /> : '🚀 Поехали!'}
      </button>
    </div>
  );
}
