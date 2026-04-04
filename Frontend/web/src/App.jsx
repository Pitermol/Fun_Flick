import { useState, useEffect, useCallback, useRef } from 'react';
import LoginPage from './pages/LoginPage';
import CoreFormPage from './pages/CoreFormPage';
import SessionFormPage from './pages/SessionFormPage';
import SessionsListPage from './pages/SessionsListPage';
import SwipePage from './pages/SwipePage';

const SCREENS = {
  LOGIN: 'login',
  CORE_FORM: 'core_form',
  SESSIONS_LIST: 'sessions_list',
  SESSION_FORM: 'session_form',
  SWIPE: 'swipe',
};

const STORAGE_KEY = 'funflick_state';

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch {}
  return null;
}

function saveState(state) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {}
}

export default function App() {
  // Load saved state once on mount
  const savedRef = useRef(loadState());
  const saved = savedRef.current;

  const [screen, setScreen] = useState(() => {
    if (!saved) return SCREENS.LOGIN;
    // If we were on swipe, go to sessions list to re-resume (backend may have lost in-memory state)
    if (saved.screen === SCREENS.SWIPE && saved.userId) return SCREENS.SESSIONS_LIST;
    return saved.screen || SCREENS.LOGIN;
  });
  const [userId, setUserId] = useState(saved?.userId || null);
  const [coreData, setCoreData] = useState(saved?.coreData || null);
  const [sessionId, setSessionId] = useState(saved?.sessionId || null);
  const [initialBatch, setInitialBatch] = useState(saved?.initialBatch || []);
  const [resumedLikes, setResumedLikes] = useState(saved?.resumedLikes || []);
  const [resumedDislikes, setResumedDislikes] = useState(saved?.resumedDislikes || []);
  const [history, setHistory] = useState(() => {
    if (!saved) return [];
    // If restored to sessions list from swipe, clean history
    if (saved.screen === SCREENS.SWIPE) return [SCREENS.LOGIN];
    return saved.history || [];
  });

  // Persist state to localStorage on every change
  useEffect(() => {
    saveState({
      screen, userId, coreData, sessionId, initialBatch,
      resumedLikes, resumedDislikes, history,
    });
  }, [screen, userId, coreData, sessionId, initialBatch, resumedLikes, resumedDislikes, history]);

  // Navigate to a screen with history tracking
  const navigateTo = useCallback((newScreen) => {
    setHistory((prev) => [...prev, screen]);
    setScreen(newScreen);
  }, [screen]);

  // Go back to previous screen
  const goBack = useCallback(() => {
    setHistory((prev) => {
      if (prev.length === 0) return prev;
      const newHistory = [...prev];
      const prevScreen = newHistory.pop();
      setScreen(prevScreen);
      return newHistory;
    });
  }, []);

  function handleLogin(uid, coreStatus) {
    setUserId(uid);
    if (coreStatus === 1) {
      navigateTo(SCREENS.CORE_FORM);
    } else {
      navigateTo(SCREENS.SESSIONS_LIST);
    }
  }

  function handleCoreFilled(core) {
    setCoreData(core);
    navigateTo(SCREENS.SESSIONS_LIST);
  }

  function handleGoToNewSession() {
    navigateTo(SCREENS.SESSION_FORM);
  }

  function handleSessionCreated(sid, batch) {
    setSessionId(sid);
    setInitialBatch(batch);
    setResumedLikes([]);
    setResumedDislikes([]);
    // Replace history so back from swipe goes to sessions list
    setHistory((prev) => [...prev.filter(s => s !== SCREENS.SESSION_FORM), SCREENS.SESSIONS_LIST]);
    setScreen(SCREENS.SWIPE);
  }

  function handleResumeSession(sid, batch, likeIds, dislikeIds) {
    setSessionId(sid);
    setInitialBatch(batch);
    setResumedLikes(likeIds || []);
    setResumedDislikes(dislikeIds || []);
    setHistory((prev) => [...prev, SCREENS.SESSIONS_LIST]);
    setScreen(SCREENS.SWIPE);
  }

  function handleBackToSessions() {
    setSessionId(null);
    setInitialBatch([]);
    setResumedLikes([]);
    setResumedDislikes([]);
    setHistory([SCREENS.LOGIN]);
    setScreen(SCREENS.SESSIONS_LIST);
  }

  function handleLogout() {
    setUserId(null);
    setCoreData(null);
    setSessionId(null);
    setInitialBatch([]);
    setResumedLikes([]);
    setResumedDislikes([]);
    setHistory([]);
    setScreen(SCREENS.LOGIN);
    localStorage.removeItem(STORAGE_KEY);
  }

  return (
    <div className="app-container">
      {screen === SCREENS.LOGIN && (
        <LoginPage onLogin={handleLogin} />
      )}
      {screen === SCREENS.CORE_FORM && (
        <CoreFormPage userId={userId} onComplete={handleCoreFilled} />
      )}
      {screen === SCREENS.SESSIONS_LIST && (
        <SessionsListPage
          userId={userId}
          onResumeSession={handleResumeSession}
          onNewSession={handleGoToNewSession}
          onBack={handleLogout}
        />
      )}
      {screen === SCREENS.SESSION_FORM && (
        <SessionFormPage
          userId={userId}
          onSessionCreated={handleSessionCreated}
          onBack={goBack}
        />
      )}
      {screen === SCREENS.SWIPE && (
        <SwipePage
          sessionId={sessionId}
          initialBatch={initialBatch}
          onNewSession={handleBackToSessions}
          resumedLikeIds={resumedLikes}
          resumedDislikeIds={resumedDislikes}
        />
      )}
    </div>
  );
}
