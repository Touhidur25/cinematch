
import { useState } from "react";

import {
  Film,
  Menu,
  X,
  LogIn,
  UserPlus,
  LogOut,
  LayoutDashboard,
} from "lucide-react";

import {
  Link,
  NavLink,
  useNavigate,
} from "react-router-dom";

import { useAuth } from "../context/AuthContext.jsx";

import "./NavbarAuth.css";


function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);

  const navigate = useNavigate();

  const { user, isAuthenticated, logout } = useAuth();


  const closeMenu = () => {
    setMenuOpen(false);
  };


  const handleLogout = async () => {
    closeMenu();

    try {
      await logout();
    } catch (error) {
      // Local token is removed by logoutUserApi.
    } finally {
      navigate("/", { replace: true });
    }
  };


  return (
    <header className="navbar">
      <div className="nav-container">

        {/* Brand */}

        <Link
          to="/"
          className="brand"
          onClick={closeMenu}
        >
          <span className="brand-icon">
            <Film size={24} />
          </span>

          <span>
            Cine<span className="brand-highlight">Match</span>
          </span>
        </Link>


        {/* Navigation Links */}

        <nav
          id="main-navigation"
          className={`nav-links ${menuOpen ? "mobile-open" : ""}`}
        >

          <NavLink
            to="/"
            end
            onClick={closeMenu}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            Home
          </NavLink>


          <a
            href="/#movies"
            className="nav-link"
            onClick={closeMenu}
          >
            Movies
          </a>


          <NavLink
            to="/popular"
            onClick={closeMenu}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            Popular
          </NavLink>


          <NavLink
            to="/recommendations"
            onClick={closeMenu}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            Recommendation
          </NavLink>


          {/* Admin Dashboard - Admin Only */}

          {user?.is_admin && (
            <NavLink
              to="/admin"
              onClick={closeMenu}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
            >
              <span className="nav-admin-link">
                <LayoutDashboard size={15} />
                Dashboard
              </span>
            </NavLink>
          )}


          {/* My Ratings - Normal Authenticated Users Only */}

          {isAuthenticated && !user?.is_admin && (
            <NavLink
              to="/my-ratings"
              onClick={closeMenu}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
            >
              My Ratings
            </NavLink>
          )}


          {/* My Collections - Normal Authenticated Users Only */}

          {isAuthenticated && !user?.is_admin && (
            <NavLink
              to="/my-collections"
              onClick={closeMenu}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
            >
              My Collections
            </NavLink>
          )}

        </nav>


        {/* Right Section */}

        <div className="nav-right">

          {isAuthenticated ? (

            <div className="nav-auth-user">

              {/* User Profile */}

              <Link
                to="/profile"
                className="nav-user-profile-link"
                onClick={closeMenu}
                title="View Profile"
              >
                <div className="nav-user-avatar">
                  {user?.full_name?.charAt(0)?.toUpperCase() || "U"}
                </div>

                <span className="nav-user-name">
                  {user?.full_name}
                </span>
              </Link>


              {/* Logout */}

              <button
                type="button"
                className="nav-auth-button nav-logout-button"
                onClick={handleLogout}
              >
                <LogOut size={16} />

                <span>Logout</span>
              </button>

            </div>

          ) : (

            <div className="nav-auth-links">

              <Link
                to="/login"
                className="nav-auth-button nav-login-button"
                onClick={closeMenu}
              >
                <LogIn size={16} />

                <span>Sign In</span>
              </Link>

              <Link
                to="/register"
                className="nav-auth-button nav-register-button"
                onClick={closeMenu}
              >
                <UserPlus size={16} />

                <span>Register</span>
              </Link>

            </div>

          )}

        </div>


        {/* Mobile Menu Toggle */}

        <button
          type="button"
          className="nav-menu-toggle"
          onClick={() => setMenuOpen((previous) => !previous)}
          aria-label={
            menuOpen
              ? "Close navigation menu"
              : "Open navigation menu"
          }
          aria-expanded={menuOpen}
          aria-controls="main-navigation"
        >
          {menuOpen ? <X size={25} /> : <Menu size={25} />}
        </button>

      </div>
    </header>
  );
}


export default Navbar;
