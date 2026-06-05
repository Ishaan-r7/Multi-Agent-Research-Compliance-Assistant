import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";

export default function Navbar() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <nav className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between shadow">
      <div className="flex items-center gap-6">
        <Link to="/dashboard" className="font-semibold text-lg tracking-tight">
          Compliance Assistant
        </Link>
        <Link to="/dashboard" className="text-sm text-slate-300 hover:text-white">
          Dashboard
        </Link>
        {user && (user.role === "reviewer" || user.role === "admin") && (
          <Link to="/reviews" className="text-sm text-slate-300 hover:text-white">
            Reviews
          </Link>
        )}
      </div>
      <div className="flex items-center gap-4 text-sm">
        {user && <span className="text-slate-400">{user.username}</span>}
        <button
          onClick={handleLogout}
          className="bg-slate-700 hover:bg-slate-600 px-3 py-1.5 rounded text-sm"
        >
          Logout
        </button>
      </div>
    </nav>
  );
}
