import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";
import { apiClient } from "./api/client";

vi.mock("./api/client", () => ({
  apiClient: {
    login: vi.fn(),
    register: vi.fn(),
    getUpcomingEvents: vi.fn(),
    searchEvents: vi.fn(),
    bookTickets: vi.fn(),
    getMyBookings: vi.fn(),
    cancelBooking: vi.fn(),
    createEvent: vi.fn(),
    updateEvent: vi.fn(),
    deleteEvent: vi.fn(),
    addSeats: vi.fn(),
  },
}));

describe("EventPass Frontend SPA", () => {
  beforeEach(() => {
    localStorage.clear();
    vi.clearAllMocks();
  });

  it("renders login and register forms when unauthenticated", async () => {
    render(<App />);
    expect(screen.getByRole("button", { name: "Sign In" })).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Register" }));
    expect(screen.getByLabelText("Full Name")).toBeInTheDocument();
    expect(screen.getByLabelText("Account Role")).toBeInTheDocument();
  });

  it("disables booking for sold out or started events and books available ones", async () => {
    localStorage.setItem("eventpass_token", "fake-jwt");
    localStorage.setItem(
      "eventpass_user",
      JSON.stringify({ id: "u1", name: "Alice", email: "a@b.com", role: "user" })
    );

    const futureDate = new Date(Date.now() + 86400000).toISOString();
    const pastDate = new Date(Date.now() - 86400000).toISOString();

    apiClient.getUpcomingEvents.mockResolvedValue([
      {
        id: "e1",
        event_code: "EVT-1",
        name: "Indie Concert",
        venue: "Hall A",
        category: "concert",
        date_and_time: futureDate,
        ticket_price: 50,
        seats_available: 10,
      },
      {
        id: "e2",
        event_code: "EVT-2",
        name: "Sold Out Show",
        venue: "Hall B",
        category: "theatre",
        date_and_time: futureDate,
        ticket_price: 80,
        seats_available: 0,
      },
      {
        id: "e3",
        event_code: "EVT-3",
        name: "Started Match",
        venue: "Stadium",
        category: "sports",
        date_and_time: pastDate,
        ticket_price: 30,
        seats_available: 5,
      },
    ]);

    apiClient.bookTickets.mockResolvedValue({
      id: "b1",
      tickets: 1,
      total_price: 50,
      status: "confirmed",
    });

    render(<App />);

    await waitFor(() => {
      expect(screen.getByText("Indie Concert")).toBeInTheDocument();
    });

    const bookBtn = screen.getByRole("button", { name: "Book" });
    expect(bookBtn).toBeEnabled();
    expect(screen.getByRole("button", { name: "Sold Out" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Started" })).toBeDisabled();

    await userEvent.click(bookBtn);
    await waitFor(() => {
      expect(apiClient.bookTickets).toHaveBeenCalledWith("fake-jwt", "e1", 1);
    });
  });

  it("shows Cancel button only on eligible bookings in My Bookings", async () => {
    localStorage.setItem("eventpass_token", "fake-jwt");
    localStorage.setItem(
      "eventpass_user",
      JSON.stringify({ id: "u1", name: "Alice", email: "a@b.com", role: "user" })
    );

    const futureDate = new Date(Date.now() + 86400000).toISOString();
    apiClient.getUpcomingEvents.mockResolvedValue([]);
    apiClient.getMyBookings.mockResolvedValue([
      {
        id: "b1",
        event_id: "e1",
        event_name: "Upcoming Conf",
        tickets: 2,
        total_price: 100,
        booked_at: new Date().toISOString(),
        event_date_and_time: futureDate,
        status: "confirmed",
      },
      {
        id: "b2",
        event_id: "e2",
        event_name: "Old Booking",
        tickets: 1,
        total_price: 40,
        booked_at: new Date().toISOString(),
        event_date_and_time: futureDate,
        status: "cancelled",
      },
    ]);

    render(<App />);
    await userEvent.click(screen.getByRole("button", { name: "My Bookings" }));

    await waitFor(() => {
      expect(screen.getByText("Upcoming Conf")).toBeInTheDocument();
    });

    const cancelButtons = screen.getAllByRole("button", { name: "Cancel" });
    expect(cancelButtons).toHaveLength(1);
  });
});
