
import { useCallback, useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";

import {
  ArrowLeft,
  Clock,
  Heart,
  Eye,
  Film,
  RefreshCw,
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  CalendarDays,
  User,
} from "lucide-react";

import Navbar from "../components/Navbar.jsx";

import {
  getAdminGlobalCollections,
} from "../api/adminService.js";

import "./AdminCollections.css";


const COLLECTION_CONFIG = {
  watch_later: {
    title: "Watch Later",
    description: "Movies saved by all users to watch later.",
    icon: Clock,
    className: "watch-later",
  },

  favorite: {
    title: "Favorites",
    description: "Movies marked as favorites by all users.",
    icon: Heart,
    className: "favorite",
  },

  watched: {
    title: "Watched",
    description: "Movies marked as watched by all users.",
    icon: Eye,
    className: "watched",
  },
};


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


function AdminCollections() {
  const { collectionType } = useParams();

  const config = COLLECTION_CONFIG[collectionType];

  const [movies, setMovies] = useState([]);
  const [total, setTotal] = useState(0);

  const [page, setPage] = useState(0);
  const pageSize = 20;

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  const loadCollections = useCallback(async () => {
    if (!config) return;

    setLoading(true);
    setError("");

    try {
      const response = await getAdminGlobalCollections(
        collectionType,
        {
          limit: pageSize,
          offset: page * pageSize,
        }
      );

      setMovies(response.movies || []);
      setTotal(response.total || 0);

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load collection data."
      );
    } finally {
      setLoading(false);
    }
  }, [collectionType, config, page]);


  useEffect(() => {
    loadCollections();
  }, [loadCollections]);


  if (!config) {
    return (
      <>
        <Navbar />

        <main className="admin-collections-container">
          <div className="admin-collections-error">
            <AlertCircle size={22} />
            Invalid collection type.
          </div>

          <Link to="/admin" className="admin-collections-back">
            <ArrowLeft size={17} />
            Back to Dashboard
          </Link>
        </main>
      </>
    );
  }


  const Icon = config.icon;
  const totalPages = Math.ceil(total / pageSize);


  return (
    <div className="admin-collections-page">

      <Navbar />


      <main className="admin-collections-container">

        {/* Header */}

        <section className="admin-collections-header">

          <div>

            <Link
              to="/admin"
              className="admin-collections-back"
            >
              <ArrowLeft size={17} />
              Back to Dashboard
            </Link>

            <div className={`admin-collections-title-icon ${config.className}`}>
              <Icon size={25} />
            </div>

            <h1>
              {config.title}
              <span> Collection</span>
            </h1>

            <p>{config.description}</p>

          </div>


          <button
            type="button"
            className="admin-collections-refresh"
            onClick={loadCollections}
            disabled={loading}
          >
            <RefreshCw
              size={17}
              className={loading ? "admin-collections-spinning" : ""}
            />
            Refresh
          </button>

        </section>


        {/* Summary */}

        <section className="admin-collections-summary">

          <div>
            <Film size={22} />

            <div>
              <span>Total Collection Entries</span>
              <strong>{total.toLocaleString()}</strong>
            </div>
          </div>

          <span className="admin-collections-summary-note">
            Across all registered users
          </span>

        </section>


        {/* Error */}

        {error && (
          <div className="admin-collections-error">
            <AlertCircle size={19} />
            <span>{error}</span>

            <button
              type="button"
              onClick={loadCollections}
            >
              Retry
            </button>
          </div>
        )}


        {/* Movie List */}

        {loading ? (

          <div className="admin-collections-loading">
            <RefreshCw
              size={30}
              className="admin-collections-spinning"
            />
            <p>Loading collection movies...</p>
          </div>

        ) : movies.length > 0 ? (

          <>

            <section className="admin-global-movie-grid">

              {movies.map((movie) => (

                <article
                  className="admin-global-movie-card"
                  key={movie.collection_id}
                >

                  <div className="admin-global-movie-poster">

                    {movie.poster_url ? (
                      <img
                        src={movie.poster_url}
                        alt={movie.title}
                        loading="lazy"
                      />
                    ) : (
                      <div className="admin-global-poster-placeholder">
                        <Film size={35} />
                        <span>No Poster</span>
                      </div>
                    )}

                  </div>


                  <div className="admin-global-movie-content">

                    <h3>{movie.title || "Unknown Movie"}</h3>

                    <div className="admin-global-movie-meta">
                      <span>{movie.year || "Year N/A"}</span>

                      {movie.genres && (
                        <span>{movie.genres}</span>
                      )}
                    </div>


                    <div className="admin-global-movie-user">

                      <User size={16} />

                      <div>
                        <strong>
                          {movie.user?.full_name || "Unknown User"}
                        </strong>

                        <span>
                          {movie.user?.email || "No email"}
                        </span>
                      </div>

                    </div>


                    <div className="admin-global-movie-date">
                      <CalendarDays size={14} />
                      Added: {formatDate(movie.created_at)}
                    </div>

                  </div>

                </article>

              ))}

            </section>


            {/* Pagination */}

            <div className="admin-global-pagination">

              <button
                type="button"
                onClick={() => setPage((current) => Math.max(0, current - 1))}
                disabled={page === 0}
              >
                <ChevronLeft size={17} />
                Previous
              </button>


              <span>
                Page {page + 1} of {totalPages}
                {" · "}
                {total.toLocaleString()} entries
              </span>


              <button
                type="button"
                onClick={() =>
                  setPage((current) =>
                    Math.min(totalPages - 1, current + 1)
                  )
                }
                disabled={page >= totalPages - 1}
              >
                Next
                <ChevronRight size={17} />
              </button>

            </div>

          </>

        ) : (

          <div className="admin-collections-empty">
            <Icon size={38} />

            <h3>No Movies Found</h3>

            <p>
              No users have added movies to this collection yet.
            </p>

          </div>

        )}

      </main>

    </div>
  );
}


export default AdminCollections;
