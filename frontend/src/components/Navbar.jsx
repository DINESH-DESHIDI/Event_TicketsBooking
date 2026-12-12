export default function Navbar({ user, activeTab, onTabChange, onLogout }) {
  const navItems = [
    { id: "events", label: "Upcoming Events" },
    { id: "bookings", label: "My Bookings" },
  ];

  if (user?.role === "admin") {
    navItems.push({ id: "admin", label: "Admin Panel" });
  }

  return (
    <header className="bg-white/90 backdrop-blur border-b border-slate-200 sticky top-0 z-20">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <span className="h-8 w-8 rounded-xl bg-indigo-600 text-white font-bold text-sm flex items-center justify-center shadow-sm">
              EP
            </span>
            <span className="text-lg font-bold tracking-tight text-slate-900">
              EventPass
            </span>
          </div>

          <nav className="flex items-center gap-1" aria-label="Primary">
            {navItems.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => onTabChange(item.id)}
                className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
                  activeTab === item.id
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden sm:flex items-center gap-2 text-sm text-slate-600">
            <span className="font-medium text-slate-800">{user?.name}</span>
            <span className="px-2.5 py-0.5 text-xs font-semibold uppercase rounded-full bg-slate-100 text-slate-700">
              {user?.role}
            </span>
          </div>
          <button
            type="button"
            onClick={onLogout}
            className="px-3.5 py-1.5 rounded-xl text-sm font-medium border border-slate-300 text-slate-700 hover:bg-slate-100 transition"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}
