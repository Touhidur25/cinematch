
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  Users,
  UserCheck,
  Film,
  Star,
  Heart,
  Clock,
  Eye,
  TrendingUp,
  Activity,
  ShieldCheck,
  Search,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
  AlertCircle,
  CheckCircle,
  XCircle,
  CalendarDays,
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";

import {
  getAdminDashboard,
  getAdminPopularMovies,
  getAdminMostRatedMovies,
  getAdminRecentUsers,
  getAdminRecentRatings,
  getAdminUsers,
  updateAdminUserStatus,
} from "../api/adminService.js";

import "./AdminDashboard.css";


function formatDate(dateValue) {
  if (!dateValue) return "N/A";

  const date = new Date(dateValue);

  if (Number.isNaN(date.getTime())) return "N/A";

  return date.toLocaleString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}


function StatCard({ title, value, icon: Icon, color, subtitle }) {
  return (
    <div className="admin-stat-card">
      <div className={`admin-stat-icon ${color}`}>
        <Icon size={23} />
      </div>

      <div className="admin-stat-content">
        <p>{title}</p>

        <h2>{value ?? 0}</h2>

        {subtitle && (
          <span>{subtitle}</span>
        )}
      </div>
    </div>
  );
}


function AdminDashboard() {
  const [dashboard, setDashboard] = useState(null);

  const [popularMovies, setPopularMovies] = useState([]);
  const [mostRatedMovies, setMostRatedMovies] = useState([]);

  const [recentUsers, setRecentUsers] = useState([]);
  const [recentRatings, setRecentRatings] = useState([]);

  const [users, setUsers] = useState([]);
  const [totalUsers, setTotalUsers] = useState(0);

  const [search, setSearch] = useState("");
  const [activeSearch, setActiveSearch] = useState("");

  const [page, setPage] = useState(0);
  const pageSize = 10;

  const [loading, setLoading] = useState(true);
  const [usersLoading, setUsersLoading] = useState(false);

  const [error, setError] = useState("");
  const [userError, setUserError] = useState("");

  const [updatingUserId, setUpdatingUserId] = useState(null);
  const [successMessage, setSuccessMessage] = useState("");


  // ==========================================
  // LOAD DASHBOARD ANALYTICS
  // ==========================================

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [
        dashboardData,
        popularData,
        mostRatedData,
        recentUsersData,
        recentRatingsData,
      ] = await Promise.all([
        getAdminDashboard(),
        getAdminPopularMovies(10),
        getAdminMostRatedMovies(10),
        getAdminRecentUsers(10),
        getAdminRecentRatings(10),
      ]);

      setDashboard(dashboardData);
      setPopularMovies(popularData.movies || []);
      setMostRatedMovies(mostRatedData.movies || []);
      setRecentUsers(recentUsersData.users || []);
      setRecentRatings(recentRatingsData.ratings || []);

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load dashboard analytics."
      );
    } finally {
      setLoading(false);
    }
  }, []);


  // ==========================================
  // LOAD USER MANAGEMENT DATA
  // ==========================================

  const loadUsers = useCallback(async () => {
    setUsersLoading(true);
    setUserError("");

    try {
      const response = await getAdminUsers({
        search: activeSearch || undefined,
        limit: pageSize,
        offset: page * pageSize,
      });

      setUsers(response.users || []);
      setTotalUsers(response.total || 0);

    } catch (err) {
      setUserError(
        err.response?.data?.detail ||
        "Unable to load users."
      );
    } finally {
      setUsersLoading(false);
    }
  }, [activeSearch, page]);


  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);


  useEffect(() => {
    loadUsers();
  }, [loadUsers]);


  // ==========================================
  // USER SEARCH
  // ==========================================

  const handleSearch = (event) => {
    event.preventDefault();

    setPage(0);
    setActiveSearch(search.trim());
  };


  const clearSearch = () => {
    setSearch("");
    setPage(0);
    setActiveSearch("");
  };


  // ==========================================
  // ACTIVATE / DEACTIVATE USER
  // ==========================================

  const handleUserStatus = async (user) => {
    const nextStatus = !user.is_active;

    const action = nextStatus
      ? "activate"
      : "deactivate";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} ${user.full_name}?`
    );

    if (!confirmed) return;

    setUpdatingUserId(user.id);
    setSuccessMessage("");
    setUserError("");

    try {
      const response = await updateAdminUserStatus(
        user.id,
        nextStatus
      );

      setSuccessMessage(response.message);

      await loadUsers();

      const dashboardData = await getAdminDashboard();
      setDashboard(dashboardData);

    } catch (err) {
      setUserError(
        err.response?.data?.detail ||
        "Unable to update user status."
      );
    } finally {
      setUpdatingUserId(null);
    }
  };


  // ==========================================
  // PAGINATION
  // ==========================================

  const totalPages = Math.ceil(totalUsers / pageSize);

  const previousPage = () => {
    setPage((current) => Math.max(0, current - 1));
  };

  const nextPage = () => {
    setPage((current) =>
      Math.min(totalPages - 1, current + 1)
    );
  };


  // ==========================================
  // LOADING STATE
  // ==========================================

  if (loading && !dashboard) {
    return (
      <>
        <Navbar />

        <div className="admin-loading-page">
          <RefreshCw className="admin-loading-icon" size={32} />

          <p>Loading Admin Dashboard...</p>
        </div>
      </>
    );
  }


  return (
    <div className="admin-page">

      <Navbar />


      <main className="admin-container">

        {/* ==================================
            PAGE HEADER
        ================================== */}

        <section className="admin-page-header">

          <div>
            <div className="admin-heading-label">
              <ShieldCheck size={16} />
              ADMINISTRATION
            </div>

            <h1>
              Admin <span>Dashboard</span>
            </h1>

            <p>
              Monitor CineMatch platform activity, analytics and users.
            </p>
          </div>


          <button
            type="button"
            className="admin-refresh-button"
            onClick={loadDashboard}
            disabled={loading}
          >
            <RefreshCw
              size={17}
              className={loading ? "admin-spinning" : ""}
            />

            Refresh Data
          </button>

        </section>


        {/* ==================================
            ERROR MESSAGE
        ================================== */}

        {error && (
          <div className="admin-alert admin-alert-error">
            <AlertCircle size={19} />
            <span>{error}</span>

            <button
              type="button"
              onClick={loadDashboard}
            >
              Retry
            </button>
          </div>
        )}


        {/* ==================================
            OVERVIEW STATISTICS
        ================================== */}

        <section className="admin-section">

          <div className="admin-section-heading">
            <div>
              <h2>Platform Overview</h2>
              <p>Overall platform statistics</p>
            </div>

            <Activity size={21} />
          </div>


          <div className="admin-stats-grid">

            <StatCard
              title="Total Users"
              value={dashboard?.total_users?.toLocaleString() ?? 0}
              icon={Users}
              color="purple"
              subtitle="Registered accounts"
            />

            <StatCard
              title="Active Users"
              value={dashboard?.active_users?.toLocaleString() ?? 0}
              icon={UserCheck}
              color="green"
              subtitle="Currently active accounts"
            />

            <StatCard
              title="Total Movies"
              value={dashboard?.total_movies?.toLocaleString() ?? 0}
              icon={Film}
              color="blue"
              subtitle="Movies in dataset"
            />

            <StatCard
              title="Total Ratings"
              value={dashboard?.total_ratings?.toLocaleString() ?? 0}
              icon={Star}
              color="orange"
              subtitle="User submitted ratings"
            />

          </div>

        </section>


        {/* ==================================
            RATING AND COLLECTION ANALYTICS
        ================================== */}

        <section className="admin-section">

          <div className="admin-section-heading">
            <div>
              <h2>Rating & Collection Analytics</h2>
              <p>User engagement and collection statistics</p>
            </div>

            <TrendingUp size={21} />
          </div>


          <div className="admin-analytics-grid">

            <div className="admin-average-card">

              <div className="admin-average-icon">
                <Star size={25} />
              </div>

              <div>
                <p>Platform Average Rating</p>

                <h2>
                  {Number(
                    dashboard?.average_rating || 0
                  ).toFixed(2)}
                  <span> / 5</span>
                </h2>

                <div className="admin-average-stars">
                  {"★".repeat(
                    Math.max(
                      0,
                      Math.min(
                        5,
                        Math.round(
                          dashboard?.average_rating || 0
                        )
                      )
                    )
                  )}
                </div>
              </div>

            </div>


            <div className="admin-collection-card">

              <div className="admin-collection-header">
                <h3>Movie Collections</h3>

                <span>
                  {dashboard?.total_collections ?? 0} Total
                </span>
              </div>


              <Link
                to="/admin/collections/watch_later"
                className="admin-collection-item"
                style={{
                  color: "inherit",
                  textDecoration: "none",
                  cursor: "pointer",
                }}
              >
                <div className="admin-collection-label">
                  <Clock size={18} />
                  <span>Watch Later</span>
                </div>

                <strong>
                  {dashboard?.collections?.watch_later ?? 0}
                </strong>
              </Link>


              <Link
                to="/admin/collections/favorite"
                className="admin-collection-item"
                style={{
                  color: "inherit",
                  textDecoration: "none",
                  cursor: "pointer",
                }}
              >
                <div className="admin-collection-label">
                  <Heart size={18} />
                  <span>Favorites</span>
                </div>

                <strong>
                  {dashboard?.collections?.favorite ?? 0}
                </strong>
              </Link>


              <Link
                to="/admin/collections/watched"
                className="admin-collection-item"
                style={{
                  color: "inherit",
                  textDecoration: "none",
                  cursor: "pointer",
                }}
              >
                <div className="admin-collection-label">
                  <Eye size={18} />
                  <span>Watched</span>
                </div>

                <strong>
                  {dashboard?.collections?.watched ?? 0}
                </strong>
              </Link>

            </div>

          </div>

        </section>


        {/* ==================================
            MOVIE ANALYTICS
        ================================== */}

        <section className="admin-section">

          <div className="admin-section-heading">
            <div>
              <h2>Movie Analytics</h2>
              <p>Popular and highly rated movies</p>
            </div>

            <Film size={21} />
          </div>


          <div className="admin-movie-grid">

            {/* Popular Movies */}

            <div className="admin-panel">

              <div className="admin-panel-header">
                <div>
                  <h3>Most Popular Movies</h3>
                  <p>Based on weighted popularity</p>
                </div>

                <TrendingUp size={19} />
              </div>


              <div className="admin-table-wrapper">
                <table className="admin-table">

                  <thead>
                    <tr>
                      <th>#</th>
                      <th>Movie</th>
                      <th>Ratings</th>
                      <th>Average</th>
                      <th>Weighted</th>
                    </tr>
                  </thead>

                  <tbody>
                    {popularMovies.length > 0 ? (
                      popularMovies.map((movie, index) => (
                        <tr key={movie.movie_id}>
                          <td>{index + 1}</td>

                          <td>
                            <div className="admin-movie-title">
                              {movie.title || "Unknown"}
                            </div>

                            <span className="admin-movie-year">
                              {movie.year || "N/A"}
                            </span>
                          </td>

                          <td>
                            {Number(
                              movie.rating_count || 0
                            ).toLocaleString()}
                          </td>

                          <td>
                            <span className="admin-rating-value">
                              <Star size={13} />
                              {Number(
                                movie.average_rating || 0
                              ).toFixed(2)}
                            </span>
                          </td>

                          <td>
                            {Number(
                              movie.weighted_rating || 0
                            ).toFixed(2)}
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="5" className="admin-empty-cell">
                          No popular movies available.
                        </td>
                      </tr>
                    )}
                  </tbody>

                </table>
              </div>

            </div>


            {/* Most Rated Movies */}

            <div className="admin-panel">

              <div className="admin-panel-header">
                <div>
                  <h3>Most Rated Movies</h3>
                  <p>Movies with highest rating counts</p>
                </div>

                <Star size={19} />
              </div>


              <div className="admin-table-wrapper">
                <table className="admin-table">

                  <thead>
                    <tr>
                      <th>#</th>
                      <th>Movie</th>
                      <th>Ratings</th>
                      <th>Average</th>
                    </tr>
                  </thead>

                  <tbody>
                    {mostRatedMovies.length > 0 ? (
                      mostRatedMovies.map((movie, index) => (
                        <tr key={movie.movie_id}>
                          <td>{index + 1}</td>

                          <td>
                            <div className="admin-movie-title">
                              {movie.title || "Unknown"}
                            </div>

                            <span className="admin-movie-year">
                              {movie.year || "N/A"}
                            </span>
                          </td>

                          <td>
                            {Number(
                              movie.rating_count || 0
                            ).toLocaleString()}
                          </td>

                          <td>
                            <span className="admin-rating-value">
                              <Star size={13} />
                              {Number(
                                movie.average_rating || 0
                              ).toFixed(2)}
                            </span>
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan="4" className="admin-empty-cell">
                          No rated movies available.
                        </td>
                      </tr>
                    )}
                  </tbody>

                </table>
              </div>

            </div>

          </div>

        </section>


        {/* ==================================
            RECENT ACTIVITY
        ================================== */}

        <section className="admin-section">

          <div className="admin-section-heading">
            <div>
              <h2>Recent Activity</h2>
              <p>Latest registrations and movie ratings</p>
            </div>

            <CalendarDays size={21} />
          </div>


          <div className="admin-activity-grid">

            {/* Recent Users */}

            <div className="admin-panel">

              <div className="admin-panel-header">
                <div>
                  <h3>Recent Registered Users</h3>
                  <p>Latest platform registrations</p>
                </div>

                <Users size={19} />
              </div>


              <div className="admin-recent-list">

                {recentUsers.length > 0 ? (
                  recentUsers.map((user) => (
                    <div
                      className="admin-recent-item"
                      key={user.id}
                    >
                      <div className="admin-user-avatar">
                        {user.full_name?.charAt(0)?.toUpperCase() || "U"}
                      </div>

                      <div className="admin-recent-info">
                        <strong>{user.full_name}</strong>
                        <span>{user.email}</span>
                        <small>{formatDate(user.created_at)}</small>
                      </div>

                      <span
                        className={`admin-status-badge ${
                          user.is_active ? "active" : "inactive"
                        }`}
                      >
                        {user.is_active ? "Active" : "Inactive"}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="admin-empty-message">
                    No recent users found.
                  </div>
                )}

              </div>

            </div>


            {/* Recent Ratings */}

            <div className="admin-panel">

              <div className="admin-panel-header">
                <div>
                  <h3>Recent Ratings</h3>
                  <p>Latest movie rating activity</p>
                </div>

                <Star size={19} />
              </div>


              <div className="admin-recent-list">

                {recentRatings.length > 0 ? (
                  recentRatings.map((item) => (
                    <div
                      className="admin-rating-item"
                      key={item.id}
                    >
                      <div className="admin-rating-user-icon">
                        <Star size={17} />
                      </div>

                      <div className="admin-rating-info">
                        <strong>
                          {item.user?.full_name || "Unknown User"}
                        </strong>

                        <span>
                          {item.movie?.title || "Unknown Movie"}
                        </span>

                        {item.review && (
                          <small>{item.review}</small>
                        )}

                        <small>
                          {formatDate(item.created_at)}
                        </small>
                      </div>

                      <div className="admin-rating-score">
                        <Star size={14} />
                        {Number(item.rating).toFixed(1)}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="admin-empty-message">
                    No recent ratings found.
                  </div>
                )}

              </div>

            </div>

          </div>

        </section>


        {/* ==================================
            USER MANAGEMENT
        ================================== */}

        <section className="admin-section admin-user-management">

          <div className="admin-section-heading">
            <div>
              <h2>User Management</h2>
              <p>Search, monitor and manage registered users</p>
            </div>

            <ShieldCheck size={21} />
          </div>


          {successMessage && (
            <div className="admin-alert admin-alert-success">
              <CheckCircle size={18} />
              {successMessage}
            </div>
          )}


          {userError && (
            <div className="admin-alert admin-alert-error">
              <AlertCircle size={18} />
              {userError}
            </div>
          )}


          <div className="admin-panel">

            <form
              className="admin-search-form"
              onSubmit={handleSearch}
            >
              <div className="admin-search-input-wrapper">
                <Search size={18} />

                <input
                  type="text"
                  placeholder="Search by name or email..."
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                />
              </div>

              <button type="submit">
                Search
              </button>

              {activeSearch && (
                <button
                  type="button"
                  className="admin-clear-search"
                  onClick={clearSearch}
                >
                  Clear
                </button>
              )}

            </form>


            <div className="admin-users-summary">
              <span>
                Total matching users: <strong>{totalUsers}</strong>
              </span>

              <span>
                Page {totalPages === 0 ? 0 : page + 1} of {totalPages}
              </span>
            </div>


            <div className="admin-table-wrapper">
              <table className="admin-table admin-users-table">

                <thead>
                  <tr>
                    <th>User</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Joined</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>


                <tbody>

                  {usersLoading ? (
                    <tr>
                      <td colSpan="6" className="admin-empty-cell">
                        Loading users...
                      </td>
                    </tr>
                  ) : users.length > 0 ? (

                    users.map((user) => (
                      <tr key={user.id}>

                        <td>
                          <div className="admin-user-name-cell">
                            <div className="admin-user-avatar">
                              {user.full_name?.charAt(0)?.toUpperCase() || "U"}
                            </div>

                            <strong>{user.full_name}</strong>
                          </div>
                        </td>


                        <td>{user.email}</td>


                        <td>
                          {user.is_admin ? (
                            <span className="admin-role-badge">
                              <ShieldCheck size={13} />
                              Admin
                            </span>
                          ) : (
                            <span className="admin-role-user">
                              User
                            </span>
                          )}
                        </td>


                        <td>
                          {formatDate(user.created_at)}
                        </td>


                        <td>
                          <span
                            className={`admin-status-badge ${
                              user.is_active ? "active" : "inactive"
                            }`}
                          >
                            {user.is_active ? "Active" : "Inactive"}
                          </span>
                        </td>


                        <td>
                          {user.is_admin ? (
                            <span className="admin-protected-label">
                              <ShieldCheck size={14} />
                              Protected
                            </span>
                          ) : (
                            <button
                              type="button"
                              className={`admin-user-action ${
                                user.is_active
                                  ? "deactivate"
                                  : "activate"
                              }`}
                              onClick={() => handleUserStatus(user)}
                              disabled={updatingUserId === user.id}
                            >
                              {updatingUserId === user.id
                                ? "Updating..."
                                : user.is_active
                                  ? "Deactivate"
                                  : "Activate"}
                            </button>
                          )}
                        </td>

                      </tr>
                    ))

                  ) : (
                    <tr>
                      <td colSpan="6" className="admin-empty-cell">
                        <XCircle size={18} />
                        No users found.
                      </td>
                    </tr>
                  )}

                </tbody>

              </table>
            </div>


            {/* Pagination */}

            <div className="admin-pagination">

              <button
                type="button"
                onClick={previousPage}
                disabled={page === 0 || usersLoading}
              >
                <ChevronLeft size={17} />
                Previous
              </button>


              <span>
                {totalUsers === 0
                  ? "0 users"
                  : `${page * pageSize + 1}–${Math.min(
                      (page + 1) * pageSize,
                      totalUsers
                    )} of ${totalUsers}`}
              </span>


              <button
                type="button"
                onClick={nextPage}
                disabled={
                  totalPages === 0 ||
                  page >= totalPages - 1 ||
                  usersLoading
                }
              >
                Next
                <ChevronRight size={17} />
              </button>

            </div>

          </div>

        </section>


        {/* ==================================
            FOOTER
        ================================== */}

        <footer className="admin-footer">
          <ShieldCheck size={16} />

          CineMatch Admin Dashboard

          <span>•</span>

          Platform Management
        </footer>

      </main>

    </div>
  );
}


export default AdminDashboard;
