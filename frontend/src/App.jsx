
import { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [isAuthenticated, setIsAuthenticated] = useState(
    Boolean(localStorage.getItem("access_token"))
  );

  const [events, setEvents] = useState([]);
  const [search, setSearch] = useState("");
  const [eventLoading, setEventLoading] = useState(false);

  const [selectedEvent, setSelectedEvent] = useState(null);
  const [ticketCount, setTicketCount] = useState(1);
  const [bookingLoading, setBookingLoading] = useState(false);

  const [bookings, setBookings] = useState([]);
  const [bookingsLoading, setBookingsLoading] = useState(false);
  const [cancellingId, setCancellingId] = useState(null);

  const getAuthHeaders = () => ({
    Authorization: `Bearer ${localStorage.getItem("access_token")}`
  });

  useEffect(() => {
    if (isAuthenticated) {
      fetchEvents();
      fetchMyBookings();
    }
  }, [isAuthenticated]);

  const fetchEvents = async (searchTerm = "") => {
    setEventLoading(true);

    try {
      const response = await axios.get(`${API_URL}/api/events/`, {
        params: searchTerm ? { search: searchTerm } : {}
      });

      setEvents(response.data);
      setError("");
    } catch (err) {
      setError("Unable to load events. Please try again.");
    } finally {
      setEventLoading(false);
    }
  };

  const fetchMyBookings = async () => {
    setBookingsLoading(true);

    try {
      const response = await axios.get(
        `${API_URL}/api/bookings/me`,
        { headers: getAuthHeaders() }
      );

      setBookings(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load your bookings."
      );
    } finally {
      setBookingsLoading(false);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setMessage("");
    setError("");
    setLoading(true);

    try {
      if (isLogin) {
        const formData = new URLSearchParams();
        formData.append("username", email);
        formData.append("password", password);

        const response = await axios.post(
          `${API_URL}/api/auth/login`,
          formData
        );

        localStorage.setItem("access_token", response.data.access_token);
        setIsAuthenticated(true);
        setMessage("Login successful!");
        setEmail("");
        setPassword("");
      } else {
        await axios.post(`${API_URL}/api/auth/register`, {
          name,
          email,
          password
        });

        setMessage("Registration successful! Please login.");
        setIsLogin(true);
        setName("");
        setEmail("");
        setPassword("");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    setIsAuthenticated(false);
    setEvents([]);
    setBookings([]);
    setSearch("");
    setSelectedEvent(null);
    setMessage("You have logged out successfully.");
    setError("");
  };

  const handleSearch = (event) => {
    event.preventDefault();
    fetchEvents(search);
  };

  const handleBookTickets = async () => {
    if (!selectedEvent) return;

    if (
      !Number.isInteger(Number(ticketCount)) ||
      Number(ticketCount) < 1 ||
      Number(ticketCount) > selectedEvent.available_seats
    ) {
      setError("Please enter a valid number of tickets.");
      return;
    }

    setBookingLoading(true);
    setError("");
    setMessage("");

    try {
      const response = await axios.post(
        `${API_URL}/api/bookings/`,
        {
          event_id: selectedEvent.id,
          ticket_count: Number(ticketCount)
        },
        { headers: getAuthHeaders() }
      );

      setMessage(
        `Booking successful! Booking ID: ${response.data.id}. Total: ₹${response.data.total_price}`
      );

      setSelectedEvent(null);
      setTicketCount(1);

      await fetchEvents(search);
      await fetchMyBookings();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to book tickets. Please try again."
      );
    } finally {
      setBookingLoading(false);
    }
  };

  const handleCancelBooking = async (bookingId) => {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    setCancellingId(bookingId);
    setError("");
    setMessage("");

    try {
      const response = await axios.delete(
        `${API_URL}/api/bookings/${bookingId}`,
        { headers: getAuthHeaders() }
      );

      setMessage(response.data.message);
      await fetchMyBookings();
      await fetchEvents(search);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to cancel booking. Please try again."
      );
    } finally {
      setCancellingId(null);
    }
  };

  if (isAuthenticated) {
    return (
      <div className="dashboard-container">
        <header className="dashboard-header">
          <h1>Event<span>Hub</span></h1>
          <button onClick={handleLogout} className="logout-btn">
            Logout
          </button>
        </header>

        <main className="dashboard-content">
          <section className="welcome-section">
            <h2>Discover Upcoming Events</h2>
            <p>Find your next experience and book your tickets.</p>
          </section>

          {message && <div className="success-message">{message}</div>}
          {error && <div className="error-message">{error}</div>}

          <form className="search-form" onSubmit={handleSearch}>
            <input
              type="text"
              placeholder="Search events, venues or categories..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <button type="submit">Search</button>
          </form>

          {eventLoading ? (
            <p className="loading-text">Loading events...</p>
          ) : events.length === 0 ? (
            <p className="loading-text">No upcoming events found.</p>
          ) : (
            <div className="events-grid">
              {events.map((event) => (
                <div className="event-card" key={event.id}>
                  <div className="event-category">{event.category}</div>

                  <h3>{event.name}</h3>
                  <p>📍 {event.venue}</p>
                  <p>
                    📅 {new Date(event.event_datetime).toLocaleString()}
                  </p>

                  <div className="event-details">
                    <span>₹{event.ticket_price}</span>
                    <span>{event.available_seats} seats available</span>
                  </div>

                  <button
                    className="book-btn"
                    disabled={event.available_seats === 0}
                    onClick={() => {
                      setSelectedEvent(event);
                      setTicketCount(1);
                      setError("");
                      setMessage("");
                    }}
                  >
                    {event.available_seats === 0
                      ? "Sold Out"
                      : "View Event"}
                  </button>
                </div>
              ))}
            </div>
          )}

          <section style={{ marginTop: "50px" }}>
            <h2>My Bookings</h2>
            <p>View and manage your ticket bookings.</p>

            {bookingsLoading ? (
              <p className="loading-text">Loading your bookings...</p>
            ) : bookings.length === 0 ? (
              <p className="loading-text">You have no bookings yet.</p>
            ) : (
              <div className="events-grid">
                {bookings.map((booking) => {
                  const bookedEvent = events.find(
                    (event) => event.id === booking.event_id
                  );

                  return (
                    <div className="event-card" key={booking.id}>
                      <div className="event-category">
                        Booking #{booking.id}
                      </div>

                      <h3>
                        {bookedEvent
                          ? bookedEvent.name
                          : `Event ID: ${booking.event_id}`}
                      </h3>

                      <p>
                        <strong>Tickets:</strong> {booking.ticket_count}
                      </p>

                      <p>
                        <strong>Total:</strong> ₹{booking.total_price}
                      </p>

                      <p>
                        <strong>Booking Date:</strong>{" "}
                        {new Date(
                          booking.booking_datetime
                        ).toLocaleString()}
                      </p>

                      <p>
                        <strong>Status:</strong>{" "}
                        <span
                          style={{
                            color: booking.status === "booked"
                              ? "green"
                              : "red",
                            fontWeight: "bold"
                          }}
                        >
                          {booking.status.toUpperCase()}
                        </span>
                      </p>

                      {booking.status === "booked" && (
                        <button
                          className="book-btn"
                          disabled={cancellingId === booking.id}
                          onClick={() => handleCancelBooking(booking.id)}
                          style={{ backgroundColor: "#dc2626" }}
                        >
                          {cancellingId === booking.id
                            ? "Cancelling..."
                            : "Cancel Booking"}
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </section>
        </main>

        {selectedEvent && (
          <div
            style={{
              position: "fixed",
              inset: 0,
              backgroundColor: "rgba(0,0,0,0.65)",
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              padding: "20px",
              zIndex: 1000
            }}
          >
            <div
              style={{
                backgroundColor: "#ffffff",
                color: "#222222",
                padding: "30px",
                borderRadius: "14px",
                width: "100%",
                maxWidth: "450px",
                boxShadow: "0 10px 35px rgba(0,0,0,0.25)"
              }}
            >
              <h2>{selectedEvent.name}</h2>

              <p><strong>Venue:</strong> {selectedEvent.venue}</p>
              <p><strong>Category:</strong> {selectedEvent.category}</p>
              <p>
                <strong>Date:</strong>{" "}
                {new Date(selectedEvent.event_datetime).toLocaleString()}
              </p>
              <p>
                <strong>Ticket Price:</strong> ₹{selectedEvent.ticket_price}
              </p>
              <p>
                <strong>Available Seats:</strong>{" "}
                {selectedEvent.available_seats}
              </p>

              <hr />

              <label htmlFor="ticketCount">
                <strong>Number of Tickets</strong>
              </label>

              <input
                id="ticketCount"
                type="number"
                min="1"
                max={selectedEvent.available_seats}
                value={ticketCount}
                onChange={(e) => setTicketCount(e.target.value)}
                style={{
                  display: "block",
                  width: "100%",
                  padding: "12px",
                  marginTop: "10px",
                  marginBottom: "15px",
                  boxSizing: "border-box"
                }}
              />

              <h3>
                Total Amount: ₹
                {selectedEvent.ticket_price *
                  (Number(ticketCount) || 0)}
              </h3>

              <button
                onClick={handleBookTickets}
                disabled={bookingLoading}
                style={{
                  width: "100%",
                  padding: "12px",
                  backgroundColor: "#2563eb",
                  color: "white",
                  border: "none",
                  borderRadius: "7px",
                  cursor: "pointer",
                  marginTop: "10px"
                }}
              >
                {bookingLoading ? "Booking..." : "Confirm Booking"}
              </button>

              <button
                onClick={() => setSelectedEvent(null)}
                disabled={bookingLoading}
                style={{
                  width: "100%",
                  padding: "12px",
                  marginTop: "10px",
                  backgroundColor: "#e5e7eb",
                  color: "#222222",
                  border: "none",
                  borderRadius: "7px",
                  cursor: "pointer"
                }}
              >
                Close
              </button>
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="app-container">
      <div className="auth-card">
        <div className="brand">
          <h1>Event<span>Hub</span></h1>
          <p>Your events, your experiences.</p>
        </div>

        <div className="auth-heading">
          <h2>{isLogin ? "Welcome Back!" : "Create Account"}</h2>
          <p>
            {isLogin
              ? "Login to continue booking your tickets."
              : "Register to discover and book events."}
          </p>
        </div>

        {message && <div className="success-message">{message}</div>}
        {error && <div className="error-message">{error}</div>}

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <div className="form-group">
              <label>Full Name</label>
              <input
                type="text"
                placeholder="Enter your full name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>
          )}

          <div className="form-group">
            <label>Email Address</label>
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="submit-btn" disabled={loading}>
            {loading
              ? "Please wait..."
              : isLogin
                ? "Login"
                : "Create Account"}
          </button>
        </form>

        <div className="toggle-auth">
          {isLogin
            ? "Don't have an account?"
            : "Already have an account?"}

          <button
            type="button"
            onClick={() => {
              setIsLogin(!isLogin);
              setMessage("");
              setError("");
            }}
          >
            {isLogin ? " Register" : " Login"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;
