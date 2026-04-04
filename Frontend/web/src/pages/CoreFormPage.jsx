import { useState } from 'react';
import { fillCoreForm } from '../api/client';

const HOBBY_OPTIONS = [
  'Игры', 'Аниме', 'Кино', 'Спорт', 'Музыка', 'Чтение',
  'Кулинария', 'Путешествия', 'Искусство', 'Технологии',
  'Фото', 'Настолки',
];

const STEPS = ['Пол', 'Возраст', 'Хобби', 'Спорт'];

export default function CoreFormPage({ userId, onComplete }) {
  const [step, setStep] = useState(0);
  const [sex, setSex] = useState(null);
  const [age, setAge] = useState(20);
  const [hobbies, setHobbies] = useState([]);
  const [likeSport, setLikeSport] = useState(null);
  const [loading, setLoading] = useState(false);

  function toggleHobby(hobby) {
    setHobbies((prev) =>
      prev.includes(hobby) ? prev.filter((h) => h !== hobby) : [...prev, hobby]
    );
  }

  function canProceed() {
    if (step === 0) return sex !== null;
    if (step === 1) return age >= 6 && age <= 100;
    if (step === 2) return hobbies.length >= 1;
    if (step === 3) return likeSport !== null;
    return false;
  }

  async function handleNext() {
    if (step < 3) {
      setStep(step + 1);
      return;
    }
    setLoading(true);
    try {
      const hobbiesStr = hobbies.join(',');
      const res = await fillCoreForm(userId, sex, age, hobbiesStr, likeSport);
      if (res.status === 0) {
        onComplete({ sex, age, hobbies: hobbiesStr, like_sport: likeSport });
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page" id="core-form-page">
      <div style={{ marginBottom: 24 }}>
        <p className="text-small" style={{ marginBottom: 8 }}>
          Шаг {step + 1} из {STEPS.length}
        </p>
        <div className="progress-bar-container">
          <div
            className="progress-bar-fill"
            style={{ width: `${((step + 1) / STEPS.length) * 100}%` }}
          />
        </div>
      </div>

      <h1 className="heading-lg" style={{ marginBottom: 8 }}>
        Расскажи о себе
      </h1>
      <p className="text-body" style={{ marginBottom: 32 }}>
        {step === 0 && 'Выбери свой пол'}
        {step === 1 && 'Сколько тебе лет?'}
        {step === 2 && 'Что тебе нравится? Выбери хотя бы одно'}
        {step === 3 && 'Любишь спорт и активный отдых?'}
      </p>

      <div style={{ flex: 1 }}>
        {step === 0 && (
          <div className="toggle-group" style={{ maxWidth: 300 }}>
            <button
              id="sex-male"
              className={`toggle-option ${sex === 0 ? 'active' : ''}`}
              onClick={() => setSex(0)}
            >
              👤 Мужской
            </button>
            <button
              id="sex-female"
              className={`toggle-option ${sex === 1 ? 'active' : ''}`}
              onClick={() => setSex(1)}
            >
              👩 Женский
            </button>
          </div>
        )}

        {step === 1 && (
          <div style={{ textAlign: 'center' }}>
            <div className="slider-value gradient-text">{age}</div>
            <input
              id="age-slider"
              type="range"
              className="slider-input"
              min={6}
              max={70}
              value={age}
              onChange={(e) => setAge(Number(e.target.value))}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span className="text-small">6</span>
              <span className="text-small">70</span>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="chips-container">
            {HOBBY_OPTIONS.map((hobby) => (
              <button
                key={hobby}
                className={`chip ${hobbies.includes(hobby) ? 'active' : ''}`}
                onClick={() => toggleHobby(hobby)}
              >
                {hobby}
              </button>
            ))}
          </div>
        )}

        {step === 3 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12, maxWidth: 300 }}>
            <button
              id="sport-yes"
              className={`chip ${likeSport === 1 ? 'active' : ''}`}
              onClick={() => setLikeSport(1)}
              style={{ padding: '16px 24px', fontSize: 16 }}
            >
              💪 Да, люблю!
            </button>
            <button
              id="sport-no"
              className={`chip ${likeSport === 0 ? 'active' : ''}`}
              onClick={() => setLikeSport(0)}
              style={{ padding: '16px 24px', fontSize: 16 }}
            >
              😌 Нет, предпочитаю спокойное
            </button>
          </div>
        )}
      </div>

      <div style={{ display: 'flex', gap: 12, paddingTop: 20 }}>
        {step > 0 && (
          <button className="btn btn-secondary" onClick={() => setStep(step - 1)} style={{ flex: 1 }}>
            Назад
          </button>
        )}
        <button
          id="core-next"
          className="btn btn-primary"
          onClick={handleNext}
          disabled={!canProceed() || loading}
          style={{ flex: 1 }}
        >
          {loading ? <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2 }} /> : step === 3 ? 'Готово' : 'Далее'}
        </button>
      </div>
    </div>
  );
}
