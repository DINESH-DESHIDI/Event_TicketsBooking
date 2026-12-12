// Strip trailing slashes or an accidental /api suffix so deployed VITE_API_URL never causes //api or /api/api 404s
const rawBase = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
const API_BASE = rawBase.endsWith("/api") ? rawBase.slice(0, -4) : rawBase;

async function request(path, { method = "GET", body, token } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg || JSON.stringify(item)).join(", ")
      : data.detail;
    throw new Error(detail || `Request failed (${response.status})`);
  }
  return data;
}

export const apiClient = {
  register: (payload) =>
    request("/api/auth/register", { method: "POST", body: payload }),

  login: (payload) =>
    request("/api/auth/login", { method: "POST", body: payload }),

  getUpcomingEvents: (token) => request("/api/events", { token }),

  searchEvents: (token, filters = {}) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== "" && value !== null && value !== undefined) {
        params.set(key, String(value));
      }
    });
    const qs = params.toString();
    return request(qs ? `/api/events/search?${qs}` : "/api/events", { token });
  },

  createEvent: (token, payload) =>
    request("/api/events", { method: "POST", body: payload, token }),

  updateEvent: (token, eventId, payload) =>
    request(`/api/events/${eventId}`, { method: "PUT", body: payload, token }),

  deleteEvent: (token, eventId) =>
    request(`/api/events/${eventId}`, { method: "DELETE", token }),

  bookTickets: (token, eventId, tickets) =>
    request(`/api/events/${eventId}/book`, {
      method: "POST",
      body: { tickets },
      token,
    }),

  addSeats: (token, eventId, seats) =>
    request(`/api/events/${eventId}/add-seats`, {
      method: "POST",
      body: { seats },
      token,
    }),

  getMyBookings: (token) => request("/api/bookings/me", { token }),

  cancelBooking: (token, bookingId) =>
    request(`/api/bookings/${bookingId}/cancel`, { method: "POST", token }),
};
