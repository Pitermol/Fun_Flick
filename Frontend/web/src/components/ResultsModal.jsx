import { useMemo, useState, useEffect } from 'react';
import { getTopRecommendations } from '../api/client';

export default function ResultsModal({ sessionId, liked, disliked, resumedLikesCount = 0, resumedDislikesCount = 0, onClose, onNewSession }) {
  const [topItems, setTopItems] = useState([]);
  const [loadingTop, setLoadingTop] = useState(false);

  useEffect(() => {
    async function fetchTop() {
      if (liked.length + resumedLikesCount === 0) return;
      setLoadingTop(true);
      try {
        const res = await getTopRecommendations(sessionId);
        if (res.status === 0 && res.top) {
          setTopItems(res.top);
        }
      } catch (err) {
        console.error("Failed to fetch top:", err);
      } finally {
        setLoadingTop(false);
      }
    }
    fetchTop();
  }, [sessionId, liked.length, resumedLikesCount]);

  const totalLiked = liked.length + resumedLikesCount;
  const totalDisliked = disliked.length + resumedDislikesCount;
  const total = totalLiked + totalDisliked;
  const likeRate = total > 0 ? Math.round((totalLiked / total) * 100) : 0;

  // Category breakdown (only from current session's detailed items)
  const categoryStats = useMemo(() => {
    const stats = {};
    liked.forEach((item) => {
      const cat = item.category || 'other';
      stats[cat] = stats[cat] || { liked: 0, disliked: 0 };
      stats[cat].liked += 1;
    });
    disliked.forEach((item) => {
      const cat = item.category || 'other';
      stats[cat] = stats[cat] || { liked: 0, disliked: 0 };
      stats[cat].disliked += 1;
    });
    return Object.entries(stats).sort((a, b) => (b[1].liked + b[1].disliked) - (a[1].liked + a[1].disliked));
  }, [liked, disliked]);

  // Time distribution
  const totalTime = useMemo(() => {
    return liked.reduce((sum, item) => sum + (item.time || 0), 0);
  }, [liked]);

  const maxCatCount = useMemo(() => {
    return Math.max(1, ...categoryStats.map(([, s]) => s.liked + s.disliked));
  }, [categoryStats]);

  return (
    <div className="modal-overlay" id="results-modal">
      <div className="modal-content">
        <div className="modal-header">
          <h2 className="heading-lg">Результаты</h2>
          <button className="modal-close" onClick={onClose} id="results-close">✕</button>
        </div>

        <div className="modal-body">
          {/* Stats Grid */}
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value gradient-text">{totalLiked}</div>
              <div className="stat-label">Понравилось</div>
            </div>
            <div className="stat-card">
              <div className="stat-value" style={{ color: 'var(--danger)' }}>{totalDisliked}</div>
              <div className="stat-label">Пропущено</div>
            </div>
            <div className="stat-card">
              <div className="stat-value" style={{ color: 'var(--success)' }}>{likeRate}%</div>
              <div className="stat-label">Попадание</div>
            </div>
            <div className="stat-card">
              <div className="stat-value" style={{ color: 'var(--warning)' }}>{totalTime} мин</div>
              <div className="stat-label">Общее время</div>
            </div>
          </div>

          {/* TOP RECOMMENDATIONS */}
          {totalLiked > 0 && (
            <div style={{ marginBottom: 24 }}>
              <h3 className="section-title">🏆 ТОП Рекомендаций для тебя</h3>
              {loadingTop ? (
                <div className="spinner" style={{ margin: '0 auto' }} />
              ) : (
                <div className="results-list" style={{ gap: 12 }}>
                  {topItems.map((item, i) => (
                    <div className="result-item" key={item.id} style={{ background: 'var(--bg-secondary)', border: '1px solid var(--accent-primary)', transform: i === 0 ? 'scale(1.02)' : 'none' }}>
                      <div className="result-number" style={{ background: 'var(--gradient-primary)', color: 'white' }}>{i + 1}</div>
                      <div className="result-info">
                        <div className="result-name">{item.name}</div>
                        <div className="result-category">{item.category} › {item.subcategory}</div>
                      </div>
                      <div className="result-time" style={{ flexDirection: 'column', alignItems: 'flex-end' }}>
                        <span>⏱ {item.time} мин</span>
                        <span style={{ fontSize: '11px', opacity: 0.7 }}>💸 {item.cost === 0 ? 'Бесплатно' : `${item.cost} ₽`}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Category Chart */}
          {categoryStats.length > 0 && (
            <div className="chart-container">
              <h3 className="section-title">📊 Категории</h3>
              {categoryStats.map(([cat, stats]) => (
                <div key={cat}>
                  <div className="chart-bar-row">
                    <span className="chart-bar-label">{cat}</span>
                    <div className="chart-bar-track">
                      <div
                        className="chart-bar-fill liked"
                        style={{ width: `${((stats.liked) / maxCatCount) * 100}%` }}
                      />
                    </div>
                    <span className="chart-bar-count" style={{ color: 'var(--accent-primary)' }}>
                      {stats.liked}
                    </span>
                  </div>
                  {stats.disliked > 0 && (
                    <div className="chart-bar-row" style={{ marginTop: -4 }}>
                      <span className="chart-bar-label" />
                      <div className="chart-bar-track">
                        <div
                          className="chart-bar-fill disliked"
                          style={{ width: `${((stats.disliked) / maxCatCount) * 100}%` }}
                        />
                      </div>
                      <span className="chart-bar-count" style={{ color: 'var(--danger)' }}>
                        {stats.disliked}
                      </span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* Liked Activities List */}
          <h3 className="section-title" style={{ marginBottom: 12 }}>❤️ Все понравившиеся активности</h3>
          {liked.length === 0 && resumedLikesCount === 0 ? (
            <div className="empty-state">
              <span className="empty-emoji">🤔</span>
              <p className="text-body">Пока ничего не понравилось. Продолжай свайпать!</p>
            </div>
          ) : (
            <>
              {resumedLikesCount > 0 && liked.length === 0 && (
                <div className="result-item" style={{ opacity: 0.6 }}>
                  <div className="result-number">•</div>
                  <div className="result-info">
                    <div className="result-name">+{resumedLikesCount} из предыдущей сессии</div>
                    <div className="result-category">Продолжай свайпать, чтобы увидеть детали</div>
                  </div>
                </div>
              )}
              <div className="results-list">
                {liked.map((item, i) => (
                  <div className="result-item" key={item.id}>
                    <div className="result-number">{i + 1}</div>
                    <div className="result-info">
                      <div className="result-name">{item.name}</div>
                      <div className="result-category">{item.category} › {item.subcategory}</div>
                    </div>
                    <div className="result-time">⏱ {item.time} мин</div>
                  </div>
                ))}
              </div>
            </>
          )}

          <div style={{ display: 'flex', gap: 12, marginTop: 24, paddingBottom: 20 }}>
            <button className="btn btn-secondary" onClick={onClose} style={{ flex: 1 }}>
              ← Назад к свайпам
            </button>
            <button className="btn btn-primary" onClick={onNewSession} style={{ flex: 1 }}>
              📋 Мои сессии
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
