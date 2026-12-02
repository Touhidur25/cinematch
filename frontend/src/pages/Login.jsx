
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Film, Eye, EyeOff, LogIn } from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";
import "./Auth.css";


function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();

  const [formData, setFormData] = useState({
    email: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);


  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };


  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSubmitting(true);

    try {
      await login(formData);
      navigate("/", { replace: true });
    } catch (error) {
      setError(
        error.response?.data?.detail ||
        "Unable to login. Please check your credentials."
      );
    } finally {
      setSubmitting(false);
    }
  };


  return (
    <main className="auth-page">
      <Link to="/" className="auth-brand">
        <span className="auth-brand-icon">
          <Film size={25} />
        </span>

        <span>
          Cine<span>Match</span>
        </span>
      </Link>

      <section className="auth-card">
        <div className="auth-heading">
          <div className="auth-icon">
            <LogIn size={25} />
          </div>

          <h1>Welcome Back</h1>

          <p>
            Sign in to discover movies picked for you.
          </p>
        </div>


        {error && (
          <div className="auth-error" role="alert">
            {error}
          </div>
        )}


        <form onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="email">Email Address</label>

            <input
              id="email"
              type="email"
              name="email"
              placeholder="Enter your email"
              value={formData.email}
              onChange={handleChange}
              autoComplete="email"
              required
            />
          </div>


          <div className="auth-field">
            <label htmlFor="password">Password</label>

            <div className="auth-password-wrapper">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                name="password"
                placeholder="Enter your password"
                value={formData.password}
                onChange={handleChange}
                autoComplete="current-password"
                required
              />

              <button
                type="button"
                className="auth-password-toggle"
                onClick={() => setShowPassword((previous) => !previous)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? (
                  <EyeOff size={18} />
                ) : (
                  <Eye size={18} />
                )}
              </button>
            </div>
          </div>


          <button
            type="submit"
            className="auth-submit"
            disabled={submitting}
          >
            {submitting ? "Signing In..." : "Sign In"}
          </button>
        </form>


        <p className="auth-switch">
          Don't have an account?
          {" "}
          <Link to="/register">Create Account</Link>
        </p>
      </section>

      <p className="auth-footer">
        Discover. Explore. Enjoy.
      </p>
    </main>
  );
}


export default Login;
