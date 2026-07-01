import { NavLink } from "react-router-dom";
import { useAuth } from "../../hooks/useAuth";

const navItems = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/products", label: "Products" },
  { to: "/inventory", label: "Inventory" },
  { to: "/sales", label: "Point of Sale" },
  { to: "/ai-assistant", label: "AI Assistant" },
];

export function Sidebar() {
  const { logout, role } = useAuth();

  return (
    <aside className="sidebar">
      <h2 className="sidebar-title">AI Retail Assistant</h2>
      <nav>
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) => `sidebar-link${isActive ? " active" : ""}`}
          >
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="sidebar-footer">
        <span className="sidebar-role">Role: {role}</span>
        <button onClick={logout} className="btn btn-secondary">
          Log out
        </button>
      </div>
    </aside>
  );
}
