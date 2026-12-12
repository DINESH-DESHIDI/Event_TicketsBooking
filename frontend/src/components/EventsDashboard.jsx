import { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { useAuth } from "../context/AuthContext";

const CATEGORIES = ["", "concert", "conference", "sports", "theatre", "other"];

const CATEGORY_BADGE = {
  concert: "bg-violet-50 text-violet-700 ring-violet-200",
  conference: "bg-sky-50 text-sky-700 ring-sky-200",
  sports: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  theatre: "bg-amber-50 text-amber-700 ring-amber-200",
  other: "bg-slate-100 text-slate-700 ring-slate-200",
};

export default function EventsDashboard() {
  const { token } = useAuth();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [ticketCounts, setTicketCounts] = useState({});
  const [bookingIdInFlight, setBookingIdInFlight] = useState(null);
  const [showMoreFilters, setShowMoreFilters] = useState(false);

  const [filters, setFilters] = useState({
    name: "",
    venue: "",
    category: "",
    min_price: "",
    max_price: "",
    start_date: "",
    end_date: "",
  });

  const loadEvents = async (activeFilters = filters) => {
    setLoading(true);
    setError("");
    try {
      const hasFilters = Object.values(activeFilters).some((v) => v !== "");
      const data = hasFilters
        ? await apiClient.searchEvents(token, activeFilters)
        : await apiClient.getUpcomingEvents(token);
      setEvents(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents({});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleFilterChange = (field, value) => {
    setFilters((prev) => ({ ...prev, [field]: value }));
  };

  const handleCategorySelect = (cat) => {
    const next = { ...filters, category: cat };
    setFilters(next);
    loadEvents(next);
  };

  const handleSearch = (e) => {
    e.preventDefault();
    loadEvents(filters);
  };

  const handleResetFilters = () => {
    const empty = {
      name: "",
      venue: "",
      category: "",
      min_price: "",
      max_price: "",
      start_date: "",
      end_date: "",
    };
    setFilters(empty);
    loadEvents(empty);
  };

  const handleBook = async (event) => {
    const count = Number(ticketCounts[event.id] ?? 1);
    setError("");
    setFeedback("");
    setBookingIdInFlight(event.id);
    try {
      const booking = await apiClient.bookTickets(token, event.id, count);
      setFeedback(
        `Booked ${booking.tickets} ticket(s) for ${event.name} ($${booking.total_price.toFixed(2)}).`
      );
      await loadEvents(filters);
    } catch (err) {
      setError(err.message);
    } finally {
      setBookingIdInFlight(null);
    }
  };

  const now = new Date();
  const hasAdvancedFilters = Boolean(
    filters.venue ||
      filters.min_price ||
      filters.max_price ||
      filters.start_date ||
      filters.end_date
  );

  return (
    <div className="space-y-6">
      <section className="bg-white rounded-2xl border border-slate-200/80 p-5 sm:p-6 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">
              Upcoming Events
            </h1>
            <p className="text-sm text-slate-500">
              Browse live events and reserve your seats instantly.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowMoreFilters((prev) => !prev)}
            className="self-start sm:self-auto inline-flex items-center gap-1.5 text-sm font-medium text-indigo-600 hover:text-indigo-700"
          >
            <span>{showMoreFilters ? "Hide filters" : "More filters"}</span>
            {hasAdvancedFilters && (
              <span className="h-2 w-2 rounded-full bg-indigo-600" />
            )}
          </button>
        </div>

        <form onSubmit={handleSearch} className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-2.5">
            <div className="relative flex-1">
              <svg
                className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                strokeWidth="2"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M21 21l-4.35-4.35m1.85-5.15a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
              <input
                type="text"
                aria-label="Search by event name"
                placeholder="Search events by name..."
                value={filters.name}
                onChange={(e) => handleFilterChange("name", e.target.value)}
                className="w-full rounded-xl border border-slate-300 pl-10 pr-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
              />
            </div>

            <div className="flex gap-2">
              <button
                type="submit"
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium shadow-sm transition"
              >
                Search
              </button>
              {(filters.name || filters.category || hasAdvancedFilters) && (
                <button
                  type="button"
                  onClick={handleResetFilters}
                  className="px-4 py-2.5 rounded-xl border border-slate-300 text-slate-600 hover:bg-slate-50 text-sm font-medium transition"
                >
                  Reset
                </button>
              )}
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {CATEGORIES.map((cat) => {
              const active = filters.category === cat;
              return (
                <button
                  key={cat || "all"}
                  type="button"
                  onClick={() => handleCategorySelect(cat)}
                  className={`px-3.5 py-1.5 rounded-full text-xs font-medium transition ${
                    active
                      ? "bg-slate-900 text-white shadow-sm"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200/80"
                  }`}
                >
                  {cat ? cat.charAt(0).toUpperCase() + cat.slice(1) : "All"}
                </button>
              );
            })}
          </div>

          {showMoreFilters && (
            <div className="pt-3 border-t border-slate-100 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  Venue
                </label>
                <input
                  type="text"
                  aria-label="Filter by venue"
                  placeholder="Any venue"
                  value={filters.venue}
                  onChange={(e) => handleFilterChange("venue", e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  Min Price ($)
                </label>
                <input
                  type="number"
                  min="0"
                  aria-label="Minimum price"
                  placeholder="0"
                  value={filters.min_price}
                  onChange={(e) =>
                    handleFilterChange("min_price", e.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  Max Price ($)
                </label>
                <input
                  type="number"
                  min="0"
                  aria-label="Maximum price"
                  placeholder="Any"
                  value={filters.max_price}
                  onChange={(e) =>
                    handleFilterChange("max_price", e.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  From Date
                </label>
                <input
                  type="datetime-local"
                  aria-label="Start date"
                  value={filters.start_date}
                  onChange={(e) =>
                    handleFilterChange("start_date", e.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-500 mb-1">
                  To Date
                </label>
                <input
                  type="datetime-local"
                  aria-label="End date"
                  value={filters.end_date}
                  onChange={(e) =>
                    handleFilterChange("end_date", e.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>
          )}
        </form>
      </section>

      {feedback && (
        <div
          role="status"
          className="rounded-xl bg-emerald-50 border border-emerald-200 px-4 py-3 text-sm text-emerald-800"
        >
          {feedback}
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-rose-700"
        >
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3].map((n) => (
            <div
              key={n}
              className="h-56 rounded-2xl bg-white border border-slate-200/80 p-5 animate-pulse"
            />
          ))}
        </div>
      ) : events.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center">
          <p className="text-base font-medium text-slate-700">
            No upcoming events found
          </p>
          <p className="text-sm text-slate-500 mt-1">
            Try clearing your search filters to see all available events.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {events.map((event) => {
            const eventDate = new Date(event.date_and_time);
            const isPast = eventDate <= now;
            const isSoldOut = event.seats_available <= 0;
            const disabled =
              isPast || isSoldOut || bookingIdInFlight === event.id;
            const selectedQty = ticketCounts[event.id] ?? 1;
            const badgeStyle =
              CATEGORY_BADGE[event.category] || CATEGORY_BADGE.other;

            return (
              <article
                key={event.id}
                className="bg-white rounded-2xl border border-slate-200/80 p-5 shadow-sm hover:shadow-md transition flex flex-col justify-between gap-5"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`px-2.5 py-0.5 text-xs font-semibold capitalize rounded-full ring-1 ring-inset ${badgeStyle}`}
                    >
                      {event.category}
                    </span>
                    <span className="text-xs font-mono text-slate-400">
                      {event.event_code}
                    </span>
                  </div>

                  <div>
                    <h3 className="text-lg font-semibold text-slate-900 leading-snug">
                      {event.name}
                    </h3>
                  </div>

                  <div className="space-y-1.5 text-sm text-slate-600">
                    <div className="flex items-center gap-2">
                      <svg
                        className="w-4 h-4 text-slate-400 shrink-0"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth="1.8"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          d="M17.657 16.657L13.414 20.9a2 2 0 01-2.828 0l-4.243-4.243a8 8 0 1111.314 0z"
                        />
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"
                        />
                      </svg>
                      <span className="truncate">{event.venue}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <svg
                        className="w-4 h-4 text-slate-400 shrink-0"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                        strokeWidth="1.8"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
                        />
                      </svg>
                      <span className="text-xs text-slate-500">
                        {eventDate.toLocaleDateString(undefined, {
                          weekday: "short",
                          month: "short",
                          day: "numeric",
                          year: "numeric",
                        })}{" "}
                        •{" "}
                        {eventDate.toLocaleTimeString(undefined, {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="pt-4 border-t border-slate-100 space-y-3">
                  <div className="flex items-baseline justify-between">
                    <div>
                      <span className="text-xl font-bold text-slate-900">
                        ${Number(event.ticket_price).toFixed(2)}
                      </span>
                      <span className="text-xs text-slate-500 ml-1">
                        / ticket
                      </span>
                    </div>
                    <span
                      className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${
                        isSoldOut
                          ? "bg-rose-50 text-rose-700"
                          : "bg-emerald-50 text-emerald-700"
                      }`}
                    >
                      {isSoldOut
                        ? "Sold Out"
                        : `${event.seats_available} seats left`}
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      min="1"
                      max={Math.max(1, event.seats_available)}
                      disabled={disabled}
                      aria-label={`Ticket count for ${event.name}`}
                      value={selectedQty}
                      onChange={(e) =>
                        setTicketCounts((prev) => ({
                          ...prev,
                          [event.id]: Math.max(1, Number(e.target.value) || 1),
                        }))
                      }
                      className="w-20 rounded-xl border border-slate-300 px-3 py-2 text-sm text-center disabled:bg-slate-100"
                    />
                    <button
                      type="button"
                      disabled={disabled}
                      onClick={() => handleBook(event)}
                      className="flex-1 py-2 px-4 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:bg-slate-200 disabled:text-slate-500 disabled:cursor-not-allowed text-white text-sm font-medium transition"
                    >
                      {isPast
                        ? "Started"
                        : isSoldOut
                          ? "Sold Out"
                          : bookingIdInFlight === event.id
                            ? "Booking..."
                            : "Book"}
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
