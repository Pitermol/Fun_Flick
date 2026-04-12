import { useState, useRef, useCallback, useEffect } from 'react';
import { swipe as apiSwipe, generateBatch } from '../api/client';
import ResultsModal from '../components/ResultsModal';

export default function SwipePage({ sessionId, initialBatch, onNewSession, resumedLikeIds, resumedDislikeIds }) {
  const [batch, setBatch] = useState(initialBatch || []);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [liked, setLiked] = useState([]);
  const [disliked, setDisliked] = useState([]);
  const [showResults, setShowResults] = useState(false);
  const [swiping, setSwiping] = useState(false);
  const [swipeDir, setSwipeDir] = useState(null);
  const [noMoreItems, setNoMoreItems] = useState(false);

  // Track total from resumed session
  const resumedLikesCount = (resumedLikeIds || []).length;
  const resumedDislikesCount = (resumedDislikeIds || []).length;

  // Card drag state
  const cardRef = useRef(null);
  const startPos = useRef({ x: 0, y: 0 });
  const currentPos = useRef({ x: 0, y: 0 });
  const isDragging = useRef(false);

  const currentActivity = batch[currentIndex] || null;

  const doSwipe = useCallback(async (direction) => {
    if (swiping || !currentActivity) return;
    setSwiping(true);
    const isLike = direction === 'right';
    setSwipeDir(direction);

    // Animate card out
    if (cardRef.current) {
      const offX = direction === 'right' ? 500 : -500;
      cardRef.current.style.transition = '0.35s cubic-bezier(0.22, 1, 0.36, 1)';
      cardRef.current.style.transform = `translateX(${offX}px) rotate(${direction === 'right' ? 20 : -20}deg)`;
      cardRef.current.style.opacity = '0';
    }

    try {
      await apiSwipe(sessionId, currentActivity.id, currentActivity.subcategory, isLike ? 1 : 0);
    } catch (err) {
      console.error('Swipe error:', err);
    }

    if (isLike) {
      setLiked((prev) => [...prev, currentActivity]);
    } else {
      setDisliked((prev) => [...prev, currentActivity]);
    }

    setTimeout(async () => {
      const nextIndex = currentIndex + 1;

      if (nextIndex >= batch.length) {
        // Fetch new batch
        try {
          const res = await generateBatch(sessionId);
          if (res.status === 0 && res.batch && res.batch.length > 0) {
            setBatch(res.batch);
            setCurrentIndex(0);
          } else {
            setBatch([]);
            setCurrentIndex(0);
            setNoMoreItems(true);
          }
        } catch {
          setNoMoreItems(true);
        }
      } else {
        setCurrentIndex(nextIndex);
      }

      setSwiping(false);
      setSwipeDir(null);
      if (cardRef.current) {
        cardRef.current.style.transition = 'none';
        cardRef.current.style.transform = '';
        cardRef.current.style.opacity = '1';
      }
    }, 350);
  }, [swiping, currentActivity, currentIndex, batch, sessionId]);

  // Touch/pointer handlers for swipe drag
  function handlePointerDown(e) {
    if (swiping) return;
    isDragging.current = true;
    startPos.current = { x: e.clientX, y: e.clientY };
    currentPos.current = { x: 0, y: 0 };
    if (cardRef.current) {
      cardRef.current.style.transition = 'none';
    }
  }

  function handlePointerMove(e) {
    if (!isDragging.current || swiping) return;
    const dx = e.clientX - startPos.current.x;
    const dy = e.clientY - startPos.current.y;
    currentPos.current = { x: dx, y: dy };
    const rotation = dx * 0.08;
    if (cardRef.current) {
      cardRef.current.style.transform = `translateX(${dx}px) translateY(${dy * 0.3}px) rotate(${rotation}deg)`;
    }
    setSwipeDir(dx > 40 ? 'right' : dx < -40 ? 'left' : null);
  }

  function handlePointerUp() {
    if (!isDragging.current || swiping) return;
    isDragging.current = false;
    const dx = currentPos.current.x;

    if (Math.abs(dx) > 80) {
      doSwipe(dx > 0 ? 'right' : 'left');
    } else {
      // Snap back
      if (cardRef.current) {
        cardRef.current.style.transition = '0.3s cubic-bezier(0.22, 1, 0.36, 1)';
        cardRef.current.style.transform = '';
      }
      setSwipeDir(null);
    }
  }

  // Keyboard shortcuts
  useEffect(() => {
    function handleKey(e) {
      if (showResults) return;
      if (e.key === 'ArrowLeft') doSwipe('left');
      if (e.key === 'ArrowRight') doSwipe('right');
    }
    window.addEventListener('keydown', handleKey);
    return () => window.removeEventListener('keydown', handleKey);
  }, [doSwipe, showResults]);

  const totalLiked = liked.length + resumedLikesCount;
  const totalDisliked = disliked.length + resumedDislikesCount;
  const totalSwiped = totalLiked + totalDisliked;

  return (
    <div className="page" style={{ padding: '12px 16px', overflow: 'hidden' }} id="swipe-page">
      {/* Header */}
      <div className="header-bar">
        <button className="header-action" onClick={onNewSession} title="Мои сессии" id="back-to-sessions">
          ←
        </button>
        <div className="header-logo" style={{ flex: 1, textAlign: 'center' }}>
          Fun <span className="gradient-text">Flick</span>
        </div>
        <button
          className="header-action"
          onClick={() => setShowResults(true)}
          title="Результаты"
          id="results-btn"
        >
          ❤️
          {totalLiked > 0 && (
            <span className="header-badge">{totalLiked}</span>
          )}
        </button>
      </div>

      {/* Swipe Area */}
      <div className="swipe-area">
        {noMoreItems ? (
          <div className="empty-state">
            <span className="empty-emoji">🎉</span>
            <h2 className="heading-md">Активности закончились!</h2>
            <p className="text-body">Посмотри свои результаты</p>
            <button className="btn btn-primary" onClick={() => setShowResults(true)}>
              Посмотреть результаты
            </button>
          </div>
        ) : currentActivity ? (
          <div
            ref={cardRef}
            className="swipe-card"
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerLeave={handlePointerUp}
          >
            {/* Swipe indicators */}
            <div
              className="swipe-indicator swipe-indicator-like"
              style={{ opacity: swipeDir === 'right' ? 1 : 0 }}
            >
              LIKE ✓
            </div>
            <div
              className="swipe-indicator swipe-indicator-nope"
              style={{ opacity: swipeDir === 'left' ? 1 : 0 }}
            >
              NOPE ✗
            </div>

            <div className="swipe-card-category">
              {currentActivity.category} › {currentActivity.subcategory}
            </div>

            <h2 className="swipe-card-title">{currentActivity.name}</h2>
            <p className="swipe-card-desc">{currentActivity.description}</p>

            <div className="swipe-card-meta">
              <span className="swipe-card-tag">⏱ {currentActivity.time} мин</span>
              <span className="swipe-card-tag">
                👥 {currentActivity.players_min === currentActivity.players_max
                  ? currentActivity.players_min
                  : `${currentActivity.players_min}-${currentActivity.players_max}`}
              </span>
              {currentActivity.online ? (
                <span className="swipe-card-tag">🌐 Онлайн</span>
              ) : (
                <span className="swipe-card-tag">🏠 Оффлайн</span>
              )}
              {currentActivity.tags && currentActivity.tags.split(',').slice(0, 3).map((tag) => (
                <span className="swipe-card-tag" key={tag}>{tag.trim()}</span>
              ))}
            </div>
          </div>
        ) : (
          <div className="spinner" />
        )}
      </div>

      {/* Action Buttons */}
      {currentActivity && !noMoreItems && (
        <div className="swipe-actions">
          <button
            className="btn btn-icon btn-danger"
            onClick={() => doSwipe('left')}
            disabled={swiping}
            id="dislike-btn"
            title="Не нравится"
          >
            ✕
          </button>
          <button
            className="btn btn-icon btn-success"
            onClick={() => doSwipe('right')}
            disabled={swiping}
            id="like-btn"
            title="Нравится"
          >
            ♥
          </button>
        </div>
      )}

      {/* Progress */}
      {batch.length > 0 && (
        <div style={{ padding: '0 4px 8px' }}>
          <div className="progress-bar-container">
            <div
              className="progress-bar-fill"
              style={{ width: `${(currentIndex / batch.length) * 100}%` }}
            />
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 6 }}>
            <span className="text-small">{currentIndex + 1} / {batch.length}</span>
            <span className="text-small">Всего оценено: {totalSwiped}</span>
          </div>
        </div>
      )}

      {/* Results Modal */}
      {showResults && (
        <ResultsModal
          sessionId={sessionId}
          liked={liked}
          disliked={disliked}
          resumedLikesCount={resumedLikesCount}
          resumedDislikesCount={resumedDislikesCount}
          onClose={() => setShowResults(false)}
          onNewSession={onNewSession}
        />
      )}
    </div>
  );
}
