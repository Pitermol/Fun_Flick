const API_BASE = '/api';

async function post(endpoint, data) {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(data),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function login(mail) {
  return post('/login', { mail });
}

export async function fillCoreForm(uid, sex, age, hobbies, likeSport) {
  return post('/fill_core_form', {
    uid: String(uid),
    sex: String(sex),
    age: String(age),
    hobbies,
    like_sport: String(likeSport),
  });
}

export async function createSession(uid, freeHours, company, place, budget, vibe) {
  return post('/create_session', {
    uid: String(uid),
    free_hours: String(freeHours),
    company: String(company),
    place,
    budget: String(budget),
    vibe,
  });
}

export async function swipe(sid, activityId, activitySubcat, like) {
  return post('/swipe', {
    sid: String(sid),
    activity_id: String(activityId),
    activity_subcat: activitySubcat,
    like: String(like),
  });
}

export async function generateBatch(sid) {
  return post('/generate_batch', { sid: String(sid) });
}

export async function getUserSessions(uid) {
  return post('/user_sessions', { uid: String(uid) });
}

export async function resumeSession(sid, uid) {
  return post('/resume_session', { sid: String(sid), uid: String(uid) });
}

export async function getTopRecommendations(sid) {
  return post('/top_recommendations', { sid: String(sid) });
}
