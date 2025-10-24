import { useState } from 'react';
import {
  FaStethoscope,
  FaUserMd,
  FaNotesMedical,
  FaRegLightbulb,
  FaExclamationTriangle,
  FaCalendarCheck,
  FaTimes,
} from 'react-icons/fa';
import './styles/App.css';

const API_ENDPOINT = import.meta.env.VITE_ASSISTANT_API ?? '/api/assistant/analyze';

function App() {
  const [symptoms, setSymptoms] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [showBooking, setShowBooking] = useState(false);
  const [bookingForm, setBookingForm] = useState({ date: '', time: '', email: '' });
  const [bookingConfirmed, setBookingConfirmed] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    const trimmedSymptoms = symptoms.trim();

    if (!trimmedSymptoms) {
      setError('Please describe your symptoms before submitting.');
      setResult(null);
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await fetch(API_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: trimmedSymptoms }),
      });

      if (!response.ok) {
        throw new Error('The medical assistant is currently unavailable. Please try again later.');
      }

      const data = await response.json();
      setResult({
        specialist: data.specialist ?? 'General Practitioner',
        diagnosis: data.diagnosis ?? 'We could not determine a precise diagnosis. Follow up with a clinician.',
        advice: data.advice ?? 'Monitor your symptoms and seek in-person care if they worsen.',
      });
    } catch (fetchError) {
      console.error(fetchError);
      setError(fetchError.message || 'We could not process your request.');
    } finally {
      setLoading(false);
    }
  };

  const resetBookingForm = () => {
    setBookingForm({ date: '', time: '', email: '' });
    setBookingConfirmed(false);
  };

  const handleBookingSubmit = (event) => {
    event.preventDefault();
    setBookingConfirmed(true);
  };


  const closeBooking = () => {
    setShowBooking(false);
    resetBookingForm();
  };

  return (
    <div className="app-shell">
      <header className="app-header">
        <span className="header-icon" aria-hidden="true">
          <FaStethoscope />
        </span>
        <div>
          <h1>AI Medical Assistant</h1>
          <p className="header-subtitle">Describe how you feel and let the assistant guide your next steps.</p>
        </div>
      </header>

      <main className="app-main">
        <form className="symptom-form" onSubmit={handleSubmit}>
          <label htmlFor="symptoms-input">Describe your symptoms</label>
          <textarea
            id="symptoms-input"
            placeholder="Example: Persistent cough, mild fever, and shortness of breath for three days..."
            value={symptoms}
            onChange={(event) => {
              setSymptoms(event.target.value);
              if (error) {
                setError('');
              }
            }}
            rows={6}
          />
          <button type="submit" className="submit-button" disabled={loading}>
            {loading ? 'Submitting...' : 'Analyze Symptoms'}
          </button>
        </form>

        {loading && (
          <div className="loading-state" role="status" aria-live="polite">
            <div className="spinner" aria-hidden="true" />
            <span>Analyzing your symptoms&hellip;</span>
          </div>
        )}

        {error && (
          <div className="alert" role="alert">
            <FaExclamationTriangle aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        {result && !error && (
          <section className="result-card" aria-live="polite">
            <div className="result-item">
              <div className="icon-circle specialist">
                <FaUserMd aria-hidden="true" />
              </div>
              <div>
                <h2>Recommended Specialist</h2>
                <p>{result.specialist}</p>
              </div>
            </div>

            <div className="result-item">
              <div className="icon-circle diagnosis">
                <FaNotesMedical aria-hidden="true" />
              </div>
              <div>
                <h2>Preliminary Assessment</h2>
                <p>{result.diagnosis}</p>
              </div>
            </div>

            <div className="result-item">
              <div className="icon-circle advice">
                <FaRegLightbulb aria-hidden="true" />
              </div>
              <div>
                <h2>Next Steps</h2>
                <p>{result.advice}</p>
              </div>
            </div>
          </section>
        )}

        {result && !error && (
          <button
            type="button"
            className="book-button"
            onClick={() => {
              resetBookingForm();
              setShowBooking(true);
            }}
          >
            <FaCalendarCheck aria-hidden="true" />
            <span>Book Appointment</span>
          </button>
        )}
      </main>

      {showBooking && (
        <div className="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="booking-title">
          <div className="modal">
            <button className="close-button" onClick={closeBooking} aria-label="Close booking form">
              <FaTimes aria-hidden="true" />
            </button>
            <h2 id="booking-title">Book an appointment</h2>
            <p className="modal-subtitle">Select a preferred date and time, and we will reach out to confirm.</p>

            {bookingConfirmed ? (
              <div className="confirmation">
                <FaCalendarCheck aria-hidden="true" />
                <div>
                  <h3>Request received</h3>
                  <p>We will email you at {bookingForm.email || 'your address'} with the next steps.</p>
                </div>
                <button type="button" className="close-after-confirm" onClick={closeBooking}>
                  Close
                </button>
              </div>
            ) : (
              <form className="booking-form" onSubmit={handleBookingSubmit}>
                <label htmlFor="booking-date">Preferred date</label>
                <input
                  id="booking-date"
                  type="date"
                  value={bookingForm.date}
                  onChange={(event) => setBookingForm((prev) => ({ ...prev, date: event.target.value }))}
                  required
                />

                <label htmlFor="booking-time">Preferred time</label>
                <input
                  id="booking-time"
                  type="time"
                  value={bookingForm.time}
                  onChange={(event) => setBookingForm((prev) => ({ ...prev, time: event.target.value }))}
                  required
                />

                <label htmlFor="booking-email">Contact email</label>
                <input
                  id="booking-email"
                  type="email"
                  placeholder="you@example.com"
                  value={bookingForm.email}
                  onChange={(event) => setBookingForm((prev) => ({ ...prev, email: event.target.value }))}
                  required
                />

                <button type="submit" className="submit-button">
                  Submit Request
                </button>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
