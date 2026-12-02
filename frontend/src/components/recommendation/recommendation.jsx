
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getPopularMovies,
  getMyRecommendations,
} from "../../api/movieService.js";

import { useAuth } from "../../context/AuthContext.jsx";

import "./recommendation.css";


function MovieCard({ movie, type }) {
  const movieId = movie.movieId ?? movie.movie_id;
  const title = movie.clean_title ?? movie.title ?? "Unknown Movie";

  return (
    <Link
      to={`/movies/${movieId}`}
      className="recommendation-card"
    >
      <div className="recommendation-poster">

        {movie.poster_url ? (
          <img
            src={movie.poster_url}
            alt={title}
            loading="lazy"
          />
        ) : (
          <div className="recommendation-no-poster">
            No Poster Available
          </div>
        )}

        {type === "personalized" && (
          <span className="recommendation-score">
            {Number(movie.recommendation_score ?? 0).toFixed(1)}
          </span>
        )}

      </div>


      <div className="recommendation-card-info">

        <h3>{title}</h3>

        <p className="recommendation-year">
          {movie.year || "Year unavailable"}
        </p>


        {type === "popular" && (
          <div className="recommendation-rating">
            <span>★</span>

            {Number(movie.average_rating ?? 0).toFixed(1)}

            <span className="recommendation-rating-count">
              ({movie.rating_count ?? 0} ratings)
            </span>
          </div>
        )}


        <p className="recommendation-genres">
          {movie.genres
            ? movie.genres.split("|").slice(0, 3).join(" • ")
            : "Genre unavailable"}
        </p>

      </div>

    </Link>
  );
}


function Recommendation({ type = "personalized" }) {
  const { isAuthenticated, loading: authLoading } = useAuth();

  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  // ==========================================
  // FETCH POPULAR MOVIES
  // ==========================================

  const fetchPopularMovies = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getPopularMovies(20);

      setMovies(response.movies ?? []);

    } catch (error) {
      console.error("Failed to load popular movies:", error);

      setMovies([]);
      setError("Unable to load popular movies.");

    } finally {
      setLoading(false);
    }
  }, []);


  // ==========================================
  // FETCH PERSONALIZED RECOMMENDATIONS
  // ==========================================

  const fetchPersonalizedMovies = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getMyRecommendations(20);

      setMovies(response.recommendations ?? []);

    } catch (error) {
      console.error(
        "Failed to load personalized recommendations:",
        error
      );

      setMovies([]);

      setError(
        error.response?.data?.detail ||
          "Unable to load personalized recommendations."
      );

    } finally {
      setLoading(false);
    }
  }, []);


  // ==========================================
  // LOAD DATA
  // ==========================================

  useEffect(() => {
    if (type === "popular") {
      fetchPopularMovies();
      return;
    }

    // Wait until authentication restoration completes
    if (authLoading) {
      return;
    }

    if (!isAuthenticated) {
      setMovies([]);
      setError("");
      setLoading(false);
      return;
    }

    fetchPersonalizedMovies();

  }, [
    type,
    authLoading,
    isAuthenticated,
    fetchPopularMovies,
    fetchPersonalizedMovies,
  ]);


  const isPopular = type === "popular";


  // ==========================================
  // RENDER
  // ==========================================

  return (
    <section className="recommendation-container">

      <div className="recommendation-section">

        <div className="recommendation-heading">

          <div>

            <span className="recommendation-label">
              {isPopular ? "TRENDING NOW" : "MADE FOR YOU"}
            </span>

            <h2>
              {isPopular
                ? "Popular Movies"
                : "Personalized Recommendations"}
            </h2>

            <p>
              {isPopular
                ? "Discover the most popular movies based on user ratings."
                : "Discover movies selected based on your rating history."}
            </p>

          </div>

        </div>


        {/* AUTHENTICATION LOADING */}

        {!isPopular && authLoading ? (

          <div className="recommendation-message">
            Checking your account...
          </div>

        ) : !isPopular && !isAuthenticated ? (

          /* LOGIN REQUIRED */

          <div className="recommendation-message recommendation-login-message">

            <h3>Sign in to get personalized recommendations</h3>

            <p>
              Rate movies and CineMatch will recommend movies
              based on your preferences.
            </p>

            <Link
              to="/login"
              className="recommendation-login-button"
            >
              Sign In
            </Link>

          </div>

        ) : loading ? (

          <div className="recommendation-message">
            {isPopular
              ? "Loading popular movies..."
              : "Finding movies for you..."}
          </div>

        ) : error ? (

          <div className="recommendation-message recommendation-error">
            {error}
          </div>

        ) : movies.length === 0 ? (

          <div className="recommendation-message">
            {isPopular
              ? "No popular movies available."
              : "No recommendations available yet. Try rating some movies first."}
          </div>

        ) : (

          /* MOVIE GRID */

          <div className="recommendation-grid">

            {movies.map((movie) => (

              <MovieCard
                key={movie.movieId ?? movie.movie_id}
                movie={movie}
                type={type}
              />

            ))}

          </div>

        )}

      </div>

    </section>
  );
}


export default Recommendation;
