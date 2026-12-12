import { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function MyBookingsPage() {
  const { token } = useAuth();
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [cancellingId, setCancellingId] = useState(null);

  const loadBookings = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await apiClient.getMyBookings(token);
      setBookings(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBookings();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleCancel = async (bookingId) => {
    setError("");
    setCancellingId(bookingId);
    try {
      await apiClient.cancelBooking(token, bookingId);
      await loadBookings();
    } catch (err) {
      setError(err.message);
    } finally {
      setCancellingId(null);
    }
  };

  const now = new Date();

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-slate-900 tracking-tight">
            My Bookings
          </h2>
          <p className="text-sm text-slate-500">
            View your ticket reservations and cancel eligible bookings before
            they start.
          </p>
        </div>
        <button
          type="button"
          onClick={loadBookings}
          className="px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
        >
          Refresh
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-rose-700"
        >
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-slate-500 py-8 text-center">
          Loading bookings...
        </p>
      ) : bookings.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center">
          <p className="text-base font-medium text-slate-700">
            No bookings yet
          </p>
          <p className="text-sm text-slate-500 mt-1">
            Head over to Upcoming Events to book your first ticket.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {bookings.map((booking) => {
            const eventDate = booking.event_date_and_time
              ? new Date(booking.event_date_and_time)
              : null;
            const canCancel =
              booking.status === "confirmed" &&
              (!eventDate || eventDate > now);

            return (
              <div
                key={booking.id}
                className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center gap-2.5">
                    <h3 className="font-semibold text-slate-900">
                      {booking.event_name || `Event ${booking.event_id}`}
                    </h3>
                    <span
                      className={`px-2.5 py-0.5 text-xs font-semibold uppercase rounded-full ${
                        booking.status === "confirmed"
                          ? "bg-emerald-50 text-emerald-700"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {booking.status}
                    </span>
                  </div>
                  <p className="text-sm text-slate-600">
                    {booking.event_venue ? `${booking.event_venue} • ` : ""}
                    <span className="font-medium text-slate-800">
                      {booking.tickets} ticket(s)
                    </span>{" "}
                    • Total:{" "}
                    <span className="font-semibold text-slate-900">
                      ${Number(booking.total_price).toFixed(2)}
                    </span>
                  </p>
                  <p className="text-xs text-slate-500">
                    Booked {new Date(booking.booked_at).toLocaleString()}
                    {eventDate
                      ? ` • Event starts ${eventDate.toLocaleString()}`
                      : ""}
                  </p>
                </div>

                {canCancel && (
                  <button
                    type="button"
                    disabled={cancellingId === booking.id}
                    onClick={() => handleCancel(booking.id)}
                    className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white text-sm font-medium transition self-start sm:self-center"
                  >
                    {cancellingId === booking.id ? "Cancelling..." : "Cancel"}
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
