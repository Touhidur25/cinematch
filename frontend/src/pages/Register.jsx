
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Film,
  UserPlus,
  Eye,
  EyeOff,
} from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";
import "./Auth.css";


function Register() {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [formData, setFormData] = useState({
    full_name: "",
    email: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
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
    setSuccess("");

    setSubmitting(true);

    try {
      await register(formData);

      setSuccess("Account created successfully! Redirecting to login...");

      navigate("/login", {
        replace: true,
        state: {
          registeredEmail: formData.email,
        },
      });

    } catch (error) {
      setError(
        error.response?.data?.detail ||
        "Unable to create account. Please try again."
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
            <UserPlus size={25} />
          </div>

          <h1>Create Account</h1>

          <p>
            Join CineMatch and discover your next favorite movie.
          </p>
        </div>


        {error && (
          <div className="auth-error" role="alert">
            {error}
          </div>
        )}

        {success && (
          <div className="auth-success" role="status">
            {success}
          </div>
        )}


        <form onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="full_name">Full Name</label>

            <input
              id="full_name"
              type="text"
              name="full_name"
              placeholder="Enter your full name"
              value={formData.full_name}
              onChange={handleChange}
              minLength={2}
              maxLength={100}
              autoComplete="name"
              required
            />
          </div>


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
                placeholder="Create a password (8-128 characters)"
                value={formData.password}
                onChange={handleChange}
                minLength={8}
                maxLength={128}
                autoComplete="new-password"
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
            {submitting ? "Creating Account..." : "Create Account"}
          </button>
        </form>


        <p className="auth-switch">
          Already have an account?
          {" "}
          <Link to="/login">Sign In</Link>
        </p>
      </section>


      <p className="auth-footer">
        Discover. Explore. Enjoy.
      </p>
    </main>
  );
}


export default Register;
