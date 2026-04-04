import { useState, useEffect } from 'react';
import { getUserSessions, resumeSession } from '../api/client';

export default function SessionsListPage({ userId, onResumeSession, onNewSession, onBack }) {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [resumingId, setResumingId] = useState(null);

  useEffect(() => {
    loadSessions();
  }, [userId]);

  async function loadSessions() {
    setLoading(true);
    try {
      const res = await getUserSessions(userId);
      if (res.status === 0) {
        setSessions(res.sessions || []);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  async function handleResume(sid) {
    setResumingId(sid);
    try {
      const res = await resumeSession(sid, userId);
      if (res.status === 0 && res.batch) {
        onResumeSession(res.id, res.batch, res.likes || [], res.dislikes || []);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setResumingId(null);
    }
  }

  function formatDate(dateStr) {
    if (!dateStr) return '';
    // format: 2026-04-04_17:22:56
    const parts = dateStr.split('_');
    if (parts.length === 2) {
      return parts[0] + ' ' + parts[1];
    }
    return dateStr;
  }

  const VIBE_LABELS = {
    fun: '🎉 Развлечься',
    intellectual: '🧠 Подумать',
    relax: '😌 Расслабиться',
    creative: '🎨 Творить',
    active: '🏃 Активность',
    social: '👥 Общение',
  };

  return (
    <div className="page" id="sessions-list-page">
      <div className="header-bar">
        <button className="header-action" onClick={onBack} title="Назад" id="sessions-back">
          ←
        </button>
        <h1 className="heading-lg" style={{ flex: 1, textAlign: 'center' }}>Мои сессии</h1>
        <div style={{ width: 40 }} />
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', paddingTop: 60 }}>
          <div className="spinner" />
        </div>
      ) : sessions.length === 0 ? (
        <div className="empty-state" style={{ flex: 1 }}>
          <span className="empty-emoji">📋</span>
          <h2 className="heading-md">Нет сессий</h2>
          <p className="text-body">Создай свою первую сессию!</p>
        </div>
      ) : (
        <div className="results-list" style={{ flex: 1, overflowY: 'auto' }}>
          {sessions.map((sess) => (
            <button
              key={sess.id}
              className="result-item"
              style={{ cursor: 'pointer', width: '100%', background: 'var(--bg-card)', border: '1px solid var(--border-color)', textAlign: 'left', fontFamily: 'var(--font-family)' }}
              onClick={() => handleResume(sess.id)}
              disabled={resumingId === sess.id}
            >
              <div className="result-number">
                {resumingId === sess.id ? (
                  <span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} />
                ) : (
                  sess.id
                )}
              </div>
              <div className="result-info" style={{ minWidth: 0 }}>
                <div className="result-name">
                  {sess.place === 'online' ? '🌐' : '🏠'} {VIBE_LABELS[sess.vibe] || sess.vibe}
                </div>
                <div className="result-category">
                  {formatDate(sess.date_of_creation)} • 👥 {sess.company}
                </div>
              </div>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexShrink: 0 }}>
                <span style={{ color: 'var(--success)', fontSize: 13, fontWeight: 600 }}>
                  ❤️ {sess.likes_count}
                </span>
                <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>
                  ✕ {sess.dislikes_count}
                </span>
              </div>
            </button>
          ))}
        </div>
      )}

      <button
        className="btn btn-primary btn-full"
        onClick={onNewSession}
        style={{ marginTop: 16, flexShrink: 0 }}
        id="new-session-btn"
      >
        + Новая сессия
      </button>
    </div>
  );
}
