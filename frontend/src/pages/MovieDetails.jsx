
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  Film,
  Star,
  Clock3,
  CalendarDays,
  Globe,
  ArrowLeft,
  Play,
  Clapperboard,
  Send,
  Trash2,
  Bookmark,
  Heart,
  Eye,
  Check,
} from "lucide-react";

import {
  getMovieDetails,
  getSimilarMovies,
} from "../api/movieService.js";

import {
  getMovieRating,
  createMovieRating,
  updateMovieRating,
  deleteMovieRating,
} from "../api/ratingService.js";

import {
  getMyCollectionByType,
  addToCollection,
  removeFromCollection,
} from "../api/collectionService.js";

import { useAuth } from "../context/AuthContext.jsx";

import Navbar from "../components/Navbar.jsx";

import "./MovieDetails.css";


const collectionOptions = [
  {
    type: "watch_later",
    label: "Watch Later",
    icon: Bookmark,
  },
  {
    type: "favorite",
    label: "Favorite",
    icon: Heart,
  },
  {
    type: "watched",
    label: "Watched",
    icon: Eye,
  },
];


function formatRuntime(runtime) {
  if (!runtime) return "N/A";

  const hours = Math.floor(runtime / 60);
  const minutes = runtime % 60;

  if (hours === 0) return `${minutes} min`;

  return `${hours}h ${minutes}m`;
}


function formatReleaseDate(date) {
  if (!date) return "Release date unavailable";

  const parsedDate = new Date(`${date}T00:00:00`);

  if (Number.isNaN(parsedDate.getTime())) {
    return date;
  }

  return parsedDate.toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}


function MovieDetails() {
  const { movieId } = useParams();
  const navigate = useNavigate();

  const { isAuthenticated, loading: authLoading } = useAuth();

  const [movie, setMovie] = useState(null);
  const [similarMovies, setSimilarMovies] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // User rating states
  const [existingRating, setExistingRating] = useState(null);
  const [selectedRating, setSelectedRating] = useState(0);
  const [review, setReview] = useState("");

  const [ratingLoading, setRatingLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [ratingError, setRatingError] = useState("");
  const [ratingMessage, setRatingMessage] = useState("");

  // Movie collection states
  const [movieCollections, setMovieCollections] = useState({
    watch_later: false,
    favorite: false,
    watched: false,
  });

  const [collectionLoading, setCollectionLoading] = useState("");
  const [collectionError, setCollectionError] = useState("");
  const [collectionMessage, setCollectionMessage] = useState("");


  // ==========================================
  // FETCH MOVIE DETAILS AND SIMILAR MOVIES
  // ==========================================

  useEffect(() => {
    let isActive = true;

    const fetchDetails = async () => {
      try {
        setLoading(true);
        setError("");

        setMovie(null);
        setSimilarMovies([]);

        const [movieResult, similarResult] =
          await Promise.allSettled([
            getMovieDetails(movieId),
            getSimilarMovies(movieId, 10),
          ]);

        if (!isActive) return;

        if (movieResult.status === "rejected") {
          throw movieResult.reason;
        }

        setMovie(movieResult.value);

        if (similarResult.status === "fulfilled") {
          setSimilarMovies(
            similarResult.value.similar_movies || []
          );
        } else {
          console.error(
            "Similar movies fetching error:",
            similarResult.reason
          );
        }
      } catch (err) {
        console.error("Movie details error:", err);

        if (isActive) {
          setError(
            err.response?.data?.detail ||
              "Unable to load movie details. Please try again."
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    fetchDetails();

    return () => {
      isActive = false;
    };
  }, [movieId]);


  // ==========================================
  // FETCH CURRENT USER'S MOVIE RATING
  // ==========================================

  useEffect(() => {
    let isActive = true;

    const fetchUserRating = async () => {
      setExistingRating(null);
      setSelectedRating(0);
      setReview("");
      setRatingError("");
      setRatingMessage("");

      if (authLoading) return;

      if (!isAuthenticated) {
        setRatingLoading(false);
        return;
      }

      try {
        setRatingLoading(true);

        const data = await getMovieRating(movieId);

        if (!isActive) return;

        setExistingRating(data);
        setSelectedRating(Number(data.rating));
        setReview(data.review || "");
      } catch (err) {
        if (!isActive) return;

        if (err.response?.status !== 404) {
          console.error("User rating fetching error:", err);

          setRatingError(
            err.response?.data?.detail ||
              "Unable to load your rating."
          );
        }
      } finally {
        if (isActive) {
          setRatingLoading(false);
        }
      }
    };

    fetchUserRating();

    return () => {
      isActive = false;
    };
  }, [movieId, isAuthenticated, authLoading]);


  // ==========================================
  // FETCH USER'S MOVIE COLLECTIONS
  // ==========================================

  useEffect(() => {
    let isActive = true;

    const fetchMovieCollections = async () => {
      setMovieCollections({
        watch_later: false,
        favorite: false,
        watched: false,
      });

      setCollectionError("");
      setCollectionMessage("");

      if (authLoading || !isAuthenticated) {
        return;
      }

      try {
        const results = await Promise.all(
          collectionOptions.map((option) =>
            getMyCollectionByType(option.type)
          )
        );

        if (!isActive) return;

        const updatedCollections = {
          watch_later: false,
          favorite: false,
          watched: false,
        };

        collectionOptions.forEach((option, index) => {
          const movies = results[index]?.movies || [];

          updatedCollections[option.type] = movies.some(
            (item) => Number(item.movieId) === Number(movieId)
          );
        });

        setMovieCollections(updatedCollections);

      } catch (err) {
        if (!isActive) return;

        console.error("Movie collections fetching error:", err);

        setCollectionError(
          err.response?.data?.detail ||
            "Unable to load your movie collections."
        );
      }
    };

    fetchMovieCollections();

    return () => {
      isActive = false;
    };
  }, [movieId, isAuthenticated, authLoading]);


  // ==========================================
  // ADD / REMOVE MOVIE FROM COLLECTION
  // ==========================================

  const handleCollectionToggle = async (collectionType) => {
    if (collectionLoading) return;

    const isAlreadyAdded = movieCollections[collectionType];

    try {
      setCollectionLoading(collectionType);
      setCollectionError("");
      setCollectionMessage("");

      if (isAlreadyAdded) {
        await removeFromCollection(
          collectionType,
          movieId
        );

        setMovieCollections((previous) => ({
          ...previous,
          [collectionType]: false,
        }));

        setCollectionMessage(
          "Movie removed from your collection."
        );

      } else {
        await addToCollection(
          movieId,
          collectionType
        );

        setMovieCollections((previous) => ({
          ...previous,
          [collectionType]: true,
        }));

        setCollectionMessage(
          "Movie added to your collection."
        );
      }

    } catch (err) {
      console.error("Collection update error:", err);

      setCollectionError(
        err.response?.data?.detail ||
          "Unable to update your collection. Please try again."
      );

    } finally {
      setCollectionLoading("");
    }
  };


  // ==========================================
  // SUBMIT / UPDATE RATING
  // ==========================================

  const handleRatingSubmit = async (event) => {
    event.preventDefault();

    if (!selectedRating) {
      setRatingError("Please select a star rating.");
      return;
    }

    try {
      setSubmitting(true);
      setRatingError("");
      setRatingMessage("");

      const ratingData = {
        movie_id: Number(movieId),
        rating: Number(selectedRating),
        review: review.trim() || null,
      };

      let response;

      if (existingRating) {
        response = await updateMovieRating(
          movieId,
          ratingData
        );

        setRatingMessage("Your rating has been updated.");
      } else {
        response = await createMovieRating(ratingData);

        setRatingMessage("Your rating has been submitted.");
      }

      setExistingRating(response);
      setSelectedRating(Number(response.rating));
      setReview(response.review || "");

    } catch (err) {
      console.error("Rating submission error:", err);

      setRatingError(
        err.response?.data?.detail ||
          "Unable to submit your rating. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  };


  // ==========================================
  // DELETE RATING
  // ==========================================

  const handleRatingDelete = async () => {
    const confirmed = window.confirm(
      "Are you sure you want to delete your rating and review?"
    );

    if (!confirmed) return;

    try {
      setSubmitting(true);
      setRatingError("");
      setRatingMessage("");

      await deleteMovieRating(movieId);

      setExistingRating(null);
      setSelectedRating(0);
      setReview("");

      setRatingMessage("Your rating has been deleted.");

    } catch (err) {
      console.error("Rating deletion error:", err);

      setRatingError(
        err.response?.data?.detail ||
          "Unable to delete your rating."
      );
    } finally {
      setSubmitting(false);
    }
  };


  // ==========================================
  // LOADING STATE
  // ==========================================

  if (loading) {
    return (
      <div className="details-page">

        <Navbar />

        <div className="details-loading">
          <div className="loader"></div>
          <p>Loading movie details...</p>
        </div>

      </div>
    );
  }


  // ==========================================
  // ERROR STATE
  // ==========================================

  if (error || !movie) {
    return (
      <div className="details-page">

        <Navbar />

        <div className="details-error">
          <Film size={48} />

          <h2>Movie not available</h2>

          <p>
            {error || "The requested movie could not be found."}
          </p>

          <button
            className="details-back-button"
            onClick={() => navigate("/")}
          >
            <ArrowLeft size={17} />
            Back to Movies
          </button>
        </div>

      </div>
    );
  }


  // ==========================================
  // MOVIE INFORMATION
  // ==========================================

  const genres =
    movie.tmdb_genres?.length > 0
      ? movie.tmdb_genres
      : (movie.genres || "")
          .split("|")
          .filter(
            (genre) =>
              genre && genre !== "(no genres listed)"
          );


  return (
    <div className="details-page">

      <Navbar />

      <main>

        {/* MOVIE HERO */}

        <section
          className="details-hero"
          style={
            movie.backdrop_url
              ? {
                  backgroundImage: `
                    linear-gradient(
                      90deg,
                      rgba(12, 15, 26, 0.98) 0%,
                      rgba(12, 15, 26, 0.86) 48%,
                      rgba(12, 15, 26, 0.55) 100%
                    ),
                    linear-gradient(
                      0deg,
                      #0c0f1a 0%,
                      transparent 45%
                    ),
                    url("${movie.backdrop_url}")
                  `,
                }
              : undefined
          }
        >

          <div className="details-hero-content">

            <button
              className="details-back-button"
              onClick={() => navigate("/")}
            >
              <ArrowLeft size={17} />
              Back to Movies
            </button>

            <div className="details-label">
              <Clapperboard size={15} />
              MOVIE DETAILS
            </div>

            <h1>{movie.clean_title}</h1>

            {movie.tagline && (
              <p className="details-tagline">
                {movie.tagline}
              </p>
            )}

            <div className="details-meta">

              {movie.year && (
                <span>
                  <CalendarDays size={16} />
                  {movie.year}
                </span>
              )}

              {movie.runtime && (
                <span>
                  <Clock3 size={16} />
                  {formatRuntime(movie.runtime)}
                </span>
              )}

              {movie.vote_average > 0 && (
                <span className="details-rating">
                  <Star size={17} fill="currentColor" />
                  {Number(movie.vote_average).toFixed(1)}
                  <small>/ 10</small>
                </span>
              )}

            </div>

            <div className="details-genres">

              {genres.map((genre) => (
                <span
                  className="details-genre"
                  key={genre}
                >
                  {genre}
                </span>
              ))}

            </div>

            {movie.overview && (
              <p className="details-overview">
                {movie.overview}
              </p>
            )}

          </div>

        </section>


        {/* MOVIE INFORMATION */}

        <section className="details-content">

          <div className="details-main">

            <div className="details-poster">

              {movie.poster_url ? (
                <img
                  src={movie.poster_url}
                  alt={`${movie.clean_title} poster`}
                  onError={(event) => {
                    event.currentTarget.style.display = "none";
                  }}
                />
              ) : (
                <div className="details-poster-fallback">
                  <Film size={55} />
                </div>
              )}

            </div>


            <div className="details-information">

              <span className="section-eyebrow">
                ABOUT THE MOVIE
              </span>

              <h2>{movie.clean_title}</h2>

              {movie.overview ? (
                <p>{movie.overview}</p>
              ) : (
                <p className="details-muted">
                  No overview is currently available for this movie.
                </p>
              )}


              <div className="details-facts">

                <div className="details-fact">
                  <CalendarDays size={19} />

                  <div>
                    <span>Release Date</span>

                    <strong>
                      {formatReleaseDate(movie.release_date)}
                    </strong>
                  </div>
                </div>


                <div className="details-fact">
                  <Clock3 size={19} />

                  <div>
                    <span>Runtime</span>

                    <strong>
                      {formatRuntime(movie.runtime)}
                    </strong>
                  </div>
                </div>


                <div className="details-fact">
                  <Star size={19} />

                  <div>
                    <span>TMDB Rating</span>

                    <strong>
                      {movie.vote_average
                        ? `${Number(movie.vote_average).toFixed(1)} / 10`
                        : "Not rated"}
                    </strong>
                  </div>
                </div>


                <div className="details-fact">
                  <Globe size={19} />

                  <div>
                    <span>Original Language</span>

                    <strong>
                      {movie.original_language?.toUpperCase() || "N/A"}
                    </strong>
                  </div>
                </div>

              </div>


              {movie.vote_count > 0 && (
                <div className="details-votes">
                  Based on{" "}
                  {Number(movie.vote_count).toLocaleString()} TMDB votes
                </div>
              )}

            </div>

          </div>

        </section>


        {/* PERSONAL MOVIE COLLECTION */}

        <section className="movie-collection-section">

          <div className="section-heading">

            <div>
              <span className="section-eyebrow">
                YOUR PERSONAL COLLECTION
              </span>

              <h2>Save This Movie</h2>

              <p>
                Keep track of movies you want to watch, love, or have already watched.
              </p>
            </div>

          </div>


          {!isAuthenticated ? (

            <div className="collection-login-prompt">

              <Bookmark size={30} />

              <h3>Create Your Movie Collection</h3>

              <p>
                Sign in to save movies to your personal collection.
              </p>

              <Link to="/login" className="rating-login-link">
                Sign In
              </Link>

            </div>

          ) : (

            <div className="collection-card">

              <div className="collection-buttons">

                {collectionOptions.map((option) => {
                  const Icon = option.icon;
                  const isAdded = movieCollections[option.type];
                  const isProcessing =
                    collectionLoading === option.type;

                  return (
                    <button
                      key={option.type}
                      type="button"
                      className={`collection-action-button ${
                        isAdded ? "active" : ""
                      }`}
                      onClick={() =>
                        handleCollectionToggle(option.type)
                      }
                      disabled={
                        Boolean(collectionLoading) ||
                        authLoading
                      }
                      aria-pressed={isAdded}
                    >

                      {isAdded ? (
                        <Check size={18} />
                      ) : (
                        <Icon size={18} />
                      )}

                      <span>
                        {isProcessing
                          ? "Updating..."
                          : isAdded
                            ? `${option.label} Added`
                            : option.label}
                      </span>

                    </button>
                  );
                })}

              </div>


              {collectionError && (
                <p className="collection-error-message">
                  {collectionError}
                </p>
              )}

              {collectionMessage && (
                <p className="collection-success-message">
                  {collectionMessage}
                </p>
              )}

            </div>

          )}

        </section>


        {/* USER RATING AND REVIEW */}

        <section className="user-rating-section">

          <div className="section-heading">

            <div>
              <span className="section-eyebrow">
                YOUR OPINION MATTERS
              </span>

              <h2>Rate This Movie</h2>

              <p>
                Share your rating and let us know what you think.
              </p>
            </div>

          </div>


          {!isAuthenticated ? (

            <div className="rating-login-prompt">
              <Star size={30} />

              <h3>Want to rate this movie?</h3>

              <p>
                Sign in to submit your rating and review.
              </p>

              <Link to="/login" className="rating-login-link">
                Sign In
              </Link>
            </div>

          ) : (

            <div className="rating-form-card">

              {ratingLoading ? (

                <p className="rating-loading">
                  Loading your rating...
                </p>

              ) : (

                <form onSubmit={handleRatingSubmit}>

                  <div className="rating-form-header">

                    <div>
                      <h3>
                        {existingRating
                          ? "Edit Your Rating"
                          : "Your Rating"}
                      </h3>

                      <p>Select between 1 and 5 stars.</p>
                    </div>

                    {existingRating && (
                      <span className="rating-existing-label">
                        Already Rated
                      </span>
                    )}

                  </div>


                  {/* STAR SELECTION */}

                  <div className="rating-star-selection">

                    {[1, 2, 3, 4, 5].map((star) => (

                      <button
                        key={star}
                        type="button"
                        className={`rating-star-button ${
                          star <= selectedRating ? "selected" : ""
                        }`}
                        onClick={() => setSelectedRating(star)}
                        aria-label={`Rate ${star} out of 5 stars`}
                        aria-pressed={selectedRating === star}
                      >
                        <Star
                          size={34}
                          fill={
                            star <= selectedRating
                              ? "currentColor"
                              : "none"
                          }
                        />
                      </button>

                    ))}

                    <span className="rating-star-value">
                      {selectedRating > 0
                        ? `${selectedRating} / 5`
                        : "Not selected"}
                    </span>

                  </div>


                  {/* REVIEW */}

                  <div className="rating-review-field">

                    <label htmlFor="movie-review">
                      Write Your Review
                    </label>

                    <textarea
                      id="movie-review"
                      value={review}
                      onChange={(event) =>
                        setReview(event.target.value)
                      }
                      placeholder="What did you think about this movie?"
                      maxLength={5000}
                      rows={5}
                    />

                    <span className="rating-character-count">
                      {review.length} / 5000 characters
                    </span>

                  </div>


                  {ratingError && (
                    <p className="rating-error-message">
                      {ratingError}
                    </p>
                  )}

                  {ratingMessage && (
                    <p className="rating-success-message">
                      {ratingMessage}
                    </p>
                  )}


                  {/* FORM ACTIONS */}

                  <div className="rating-form-actions">

                    <button
                      type="submit"
                      className="rating-submit-button"
                      disabled={submitting || ratingLoading}
                    >
                      <Send size={17} />

                      {submitting
                        ? "Saving..."
                        : existingRating
                          ? "Update Rating"
                          : "Submit Rating"}
                    </button>


                    {existingRating && (
                      <button
                        type="button"
                        className="rating-delete-button"
                        onClick={handleRatingDelete}
                        disabled={submitting}
                      >
                        <Trash2 size={17} />
                        Delete Rating
                      </button>
                    )}

                  </div>

                </form>

              )}

            </div>

          )}

        </section>


        {/* SIMILAR MOVIES */}

        <section className="similar-section">

          <div className="section-heading">

            <div>
              <span className="section-eyebrow">
                YOU MAY ALSO LIKE
              </span>

              <h2>Similar Movies</h2>

              <p>
                Discover movies with similar genres and content.
              </p>
            </div>

          </div>


          {similarMovies.length > 0 ? (

            <div className="similar-grid">

              {similarMovies.map((similarMovie) => (

                <Link
                  to={`/movies/${similarMovie.movieId}`}
                  className="similar-card"
                  key={similarMovie.movieId}
                >

                  <div className="similar-poster">

                    {similarMovie.poster_url ? (
                      <img
                        src={similarMovie.poster_url}
                        alt={`${similarMovie.clean_title} poster`}
                      />
                    ) : (
                      <div className="similar-poster-fallback">
                        <Film size={38} />
                      </div>
                    )}

                  </div>


                  <div className="similar-info">

                    <h3>{similarMovie.clean_title}</h3>

                    <span>
                      {similarMovie.year || "Unknown year"}
                    </span>

                  </div>

                </Link>

              ))}

            </div>

          ) : (

            <div className="similar-empty">
              <Play size={30} />
              <p>No similar movies available right now.</p>
            </div>

          )}

        </section>

      </main>


      {/* FOOTER */}

      <footer className="footer">

        <Link to="/" className="footer-brand">
          <Film size={19} />
          CineMatch
        </Link>

        <p>Discover. Explore. Enjoy.</p>

        <span>Movie Recommendation System · 2026</span>

      </footer>

    </div>
  );
}

export default MovieDetails;
