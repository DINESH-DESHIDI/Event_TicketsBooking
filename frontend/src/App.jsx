import { useState } from "react";
import AdminPanel from "./components/AdminPanel";
import AuthPage from "./components/AuthPage";
import EventsDashboard from "./components/EventsDashboard";
import MyBookingsPage from "./components/MyBookingsPage";
import Navbar from "./components/Navbar";
import { AuthProvider, useAuth } from "./context/AuthContext";

function MainShell() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState("events");

  if (!user) {
    return <AuthPage />;
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar
        user={user}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        onLogout={logout}
      />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
        {activeTab === "events" && <EventsDashboard />}
        {activeTab === "bookings" && <MyBookingsPage />}
        {activeTab === "admin" && user.role === "admin" && <AdminPanel />}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <MainShell />
    </AuthProvider>
  );
}
