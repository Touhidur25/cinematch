
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Film,
  UserRound,
  Mail,
  CalendarDays,
  Save,
  ArrowLeft,
  CheckCircle,
} from "lucide-react";

import { useAuth } from "../context/AuthContext.jsx";
import Navbar from "../components/Navbar.jsx";
import "./Profile.css";


function formatDateTime(date) {
  if (!date) {
    return "Not updated yet";
  }

  return new Date(date).toLocaleString("en-GB", {
    day: "2-digit",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
  });
}


function Profile() {
  const { user, updateProfile } = useAuth();

  const [formData, setFormData] = useState({
    full_name: "",
    email: "",
  });

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);


  // Load current user information
  useEffect(() => {
    if (user) {
      setFormData({
        full_name: user.full_name || "",
        email: user.email || "",
      });
    }
  }, [user]);


  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));

    setError("");
    setSuccess("");
  };


  // Update profile
  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSuccess("");
    setSubmitting(true);

    try {
      const updatedName = formData.full_name.trim();
      const updatedEmail = formData.email.trim();

      const nameChanged = updatedName !== user?.full_name;
      const emailChanged = updatedEmail !== user?.email;

      if (!nameChanged && !emailChanged) {
        setSuccess("No changes to update.");
        return;
      }

      await updateProfile({
        full_name: updatedName,
        email: updatedEmail,
      });

      if (nameChanged && emailChanged) {
        setSuccess(
          "Your name and email have been updated successfully!"
        );
      } else if (nameChanged) {
        setSuccess(
          "Your name has been updated successfully!"
        );
      } else if (emailChanged) {
        setSuccess(
          "Your email has been updated successfully!"
        );
      }

    } catch (error) {
      const detail = error.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Unable to update profile. Please try again."
      );

    } finally {
      setSubmitting(false);
    }
  };


  const initials = user?.full_name
    ?.trim()
    ?.charAt(0)
    ?.toUpperCase() || "U";


  return (
    <div className="profile-page">

      <Navbar />

      <main className="profile-container">

        <Link to="/" className="profile-back-link">
          <ArrowLeft size={17} />
          Back to Home
        </Link>


        <div className="profile-heading">
          <span className="profile-eyebrow">
            ACCOUNT SETTINGS
          </span>

          <h1>My Profile</h1>

          <p>
            Manage your personal information and account details.
          </p>
        </div>


        <section className="profile-card">

          {/* User Information */}
          <div className="profile-card-header">

            <div className="profile-avatar">
              {initials}
            </div>

            <div className="profile-user-info">
              <h2>{user?.full_name}</h2>
              <p>{user?.email}</p>

              <span className="profile-status">
                <span></span>
                Active Account
              </span>
            </div>

          </div>


          <div className="profile-divider"></div>


          {/* Personal Information Heading */}
          <div className="profile-section-heading">
            <UserRound size={19} />

            <div>
              <h3>Personal Information</h3>
              <p>Update your account information below.</p>
            </div>
          </div>


          {/* Error Message */}
          {error && (
            <div className="profile-message profile-error">
              {error}
            </div>
          )}


          {/* Success Message */}
          {success && (
            <div className="profile-message profile-success">
              <CheckCircle size={17} />
              {success}
            </div>
          )}


          <form onSubmit={handleSubmit}>

            <div className="profile-form-grid">

              {/* Full Name */}
              <div className="profile-field">
                <label htmlFor="full_name">
                  Full Name
                </label>

                <div className="profile-input-wrapper">
                  <UserRound size={18} />

                  <input
                    id="full_name"
                    type="text"
                    name="full_name"
                    value={formData.full_name}
                    onChange={handleChange}
                    minLength={2}
                    maxLength={100}
                    required
                  />
                </div>
              </div>


              {/* Email */}
              <div className="profile-field">
                <label htmlFor="email">
                  Email Address
                </label>

                <div className="profile-input-wrapper">
                  <Mail size={18} />

                  <input
                    id="email"
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    required
                  />
                </div>
              </div>

            </div>


            {/* Account Created */}
            <div className="profile-account-info">
              <CalendarDays size={17} />

              <div>
                <span>Account Created</span>

                <strong>
                  {formatDateTime(user?.created_at)}
                </strong>
              </div>
            </div>


            {/* Name Last Updated */}
            <div className="profile-account-info">
              <UserRound size={17} />

              <div>
                <span>Name Last Updated</span>

                <strong>
                  {formatDateTime(user?.name_updated_at)}
                </strong>
              </div>
            </div>


            {/* Email Last Updated */}
            <div className="profile-account-info">
              <Mail size={17} />

              <div>
                <span>Email Last Updated</span>

                <strong>
                  {formatDateTime(user?.email_updated_at)}
                </strong>
              </div>
            </div>


            {/* Save Button */}
            <div className="profile-actions">

              <button
                type="submit"
                className="profile-save-button"
                disabled={submitting}
              >
                <Save size={17} />

                {submitting
                  ? "Saving Changes..."
                  : "Save Changes"}
              </button>

            </div>

          </form>

        </section>


        <p className="profile-footer">
          <Film size={15} />
          CineMatch — Discover. Explore. Enjoy.
        </p>

      </main>

    </div>
  );
}


export default Profile;
