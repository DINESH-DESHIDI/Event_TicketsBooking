import { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { useAuth } from "../context/AuthContext";

const INITIAL_FORM = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  date_and_time: "",
  ticket_price: "",
  seats_available: "",
};

export default function AdminPanel() {
  const { token } = useAuth();
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(INITIAL_FORM);
  const [editingId, setEditingId] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");

  const loadEvents = async () => {
    try {
      const data = await apiClient.searchEvents(token, {});
      setEvents(data);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadEvents();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setFeedback("");
    const payload = {
      ...form,
      date_and_time: new Date(form.date_and_time).toISOString(),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    };
    try {
      if (editingId) {
        await apiClient.updateEvent(token, editingId, payload);
        setFeedback("Event updated successfully.");
      } else {
        await apiClient.createEvent(token, payload);
        setFeedback("Event created successfully.");
      }
      setForm(INITIAL_FORM);
      setEditingId(null);
      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (event) => {
    setEditingId(event.id);
    const localDate = new Date(event.date_and_time).toISOString().slice(0, 16);
    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      date_and_time: localDate,
      ticket_price: String(event.ticket_price),
      seats_available: String(event.seats_available),
    });
  };

  const handleDelete = async (eventId) => {
    setError("");
    setFeedback("");
    try {
      await apiClient.deleteEvent(token, eventId);
      setFeedback("Event deleted.");
      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAddSeats = async (eventId) => {
    const seats = Number(seatInputs[eventId] || 0);
    setError("");
    setFeedback("");
    try {
      await apiClient.addSeats(token, eventId, seats);
      setFeedback(`Added ${seats} seat(s).`);
      setSeatInputs((prev) => ({ ...prev, [eventId]: "" }));
      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <section className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-900 mb-1">
          {editingId ? "Update Event" : "Create New Event"}
        </h2>
        <p className="text-sm text-slate-500 mb-5">
          Add a new event or update existing details. Event codes must be unique.
        </p>

        {error && (
          <div
            role="alert"
            className="mb-4 rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-sm text-rose-700"
          >
            {error}
          </div>
        )}
        {feedback && (
          <div
            role="status"
            className="mb-4 rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-sm text-emerald-800"
          >
            {feedback}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"
        >
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Event Code
            </label>
            <input
              type="text"
              required
              placeholder="e.g. EVT-101"
              value={form.event_code}
              onChange={(e) => setForm({ ...form, event_code: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Event Name
            </label>
            <input
              type="text"
              required
              placeholder="Event Name"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Venue
            </label>
            <input
              type="text"
              required
              placeholder="Venue"
              value={form.venue}
              onChange={(e) => setForm({ ...form, venue: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Category
            </label>
            <select
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm bg-white"
            >
              <option value="concert">Concert</option>
              <option value="conference">Conference</option>
              <option value="sports">Sports</option>
              <option value="theatre">Theatre</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Date &amp; Time
            </label>
            <input
              type="datetime-local"
              required
              value={form.date_and_time}
              onChange={(e) =>
                setForm({ ...form, date_and_time: e.target.value })
              }
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Ticket Price ($)
            </label>
            <input
              type="number"
              min="0"
              step="0.01"
              required
              placeholder="0.00"
              value={form.ticket_price}
              onChange={(e) =>
                setForm({ ...form, ticket_price: e.target.value })
              }
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">
              Seats Available
            </label>
            <input
              type="number"
              min="0"
              required
              placeholder="100"
              value={form.seats_available}
              onChange={(e) =>
                setForm({ ...form, seats_available: e.target.value })
              }
              className="w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex items-end gap-2 sm:col-span-2">
            <button
              type="submit"
              className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium transition"
            >
              {editingId ? "Save Changes" : "Create Event"}
            </button>
            {editingId && (
              <button
                type="button"
                onClick={() => {
                  setEditingId(null);
                  setForm(INITIAL_FORM);
                }}
                className="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 text-sm"
              >
                Cancel Edit
              </button>
            )}
          </div>
        </form>
      </section>

      <section className="bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-900 mb-4">
          Manage Events &amp; Inventory
        </h2>
        <div className="space-y-3">
          {events.map((event) => (
            <div
              key={event.id}
              className="border border-slate-200 rounded-xl p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-4"
            >
              <div>
                <div className="font-semibold text-slate-900">
                  {event.name}{" "}
                  <span className="text-xs font-mono text-slate-400">
                    ({event.event_code})
                  </span>
                </div>
                <div className="text-sm text-slate-600">
                  {event.venue} • {event.category} • $
                  {Number(event.ticket_price).toFixed(2)} •{" "}
                  <span className="font-medium text-slate-800">
                    {event.seats_available} seats
                  </span>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <input
                  type="number"
                  min="1"
                  placeholder="+ Seats"
                  value={seatInputs[event.id] || ""}
                  onChange={(e) =>
                    setSeatInputs((prev) => ({
                      ...prev,
                      [event.id]: e.target.value,
                    }))
                  }
                  className="w-24 rounded-xl border border-slate-300 px-3 py-1.5 text-sm"
                />
                <button
                  type="button"
                  onClick={() => handleAddSeats(event.id)}
                  className="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium transition"
                >
                  Add Seats
                </button>
                <button
                  type="button"
                  onClick={() => startEdit(event)}
                  className="px-3.5 py-1.5 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-sm transition"
                >
                  Edit
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(event.id)}
                  className="px-3.5 py-1.5 rounded-xl bg-rose-600 hover:bg-rose-700 text-white text-sm font-medium transition"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
