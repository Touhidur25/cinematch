
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Film,
  Star,
  ArrowLeft,
  CalendarDays,
  MessageSquare,
  Clapperboard,
} from "lucide-react";

import { getMyRatings, } from "../api/ratingService.js";
import { getMovieDetails } from "../api/movieService.js";

import Navbar from "../components/Navbar.jsx";

import "./MyRatings.css";


function formatDate(date) {
  if (!date) return "Date unavailable";

  return new Date(date).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
}


function MyRatings() {
  const [ratings, setRatings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");


  // ==========================================
  // FETCH USER RATINGS AND MOVIE DETAILS
  // ==========================================

  useEffect(() => {
    let isActive = true;

    const fetchRatings = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await getMyRatings();

        const ratingList = Array.isArray(response)
          ? response
          : response.ratings || [];

        const results = await Promise.allSettled(
          ratingList.map(async (rating) => {
            const movie = await getMovieDetails(rating.movie_id);

            return {
              ...rating,
              movie,
            };
          })
        );

        if (!isActive) return;

        const formattedRatings = results
          .filter((result) => result.status === "fulfilled")
          .map((result) => result.value);

        setRatings(formattedRatings);

        if (formattedRatings.length < ratingList.length) {
          setError(
            "Some movie information could not be loaded."
          );
        }

      } catch (err) {
        console.error("My ratings fetching error:", err);

        if (isActive) {
          setError(
            err.response?.data?.detail ||
              "Unable to load your ratings. Please try again."
          );
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    fetchRatings();

    return () => {
      isActive = false;
    };
  }, []);


  // ==========================================
  // LOADING STATE
  // ==========================================

  if (loading) {
    return (
      <div className="my-ratings-page">

        <Navbar />

        <div className="my-ratings-loading">
          <div className="loader"></div>
          <p>Loading your ratings...</p>
        </div>

      </div>
    );
  }


  return (
    <div className="my-ratings-page">

      <Navbar />

      <main className="my-ratings-container">

        <Link to="/profile" className="my-ratings-back-link">
          <ArrowLeft size={17} />
          Back to Profile
        </Link>


        {/* PAGE HEADING */}

        <div className="my-ratings-heading">

          <span className="my-ratings-eyebrow">
            YOUR MOVIE COLLECTION
          </span>

          <h1>My Ratings</h1>

          <p>
            All the movies you have rated and reviewed in one place.
          </p>

        </div>


        {/* RATING SUMMARY */}

        <div className="my-ratings-summary">

          <div className="my-ratings-summary-icon">
            <Star size={24} fill="currentColor" />
          </div>

          <div>
            <strong>{ratings.length}</strong>
            <span>Movies Rated</span>
          </div>

        </div>


        {/* ERROR MESSAGE */}

        {error && (
          <div className="my-ratings-error">
            {error}
          </div>
        )}


        {/* EMPTY STATE */}

        {ratings.length === 0 && !error ? (

          <div className="my-ratings-empty">

            <Film size={48} />

            <h2>No Ratings Yet</h2>

            <p>
              You haven't rated any movies yet.
              Explore movies and share your opinions.
            </p>

            <Link to="/" className="my-ratings-explore-button">
              <Clapperboard size={17} />
              Explore Movies
            </Link>

          </div>

        ) : (

          /* RATINGS GRID */

          <div className="my-ratings-grid">

            {ratings.map((item) => (

              <article
                className="my-rating-card"
                key={item.id}
              >

                <Link
                  to={`/movies/${item.movie_id}`}
                  className="my-rating-poster"
                >

                  {item.movie.poster_url ? (
                    <img
                      src={item.movie.poster_url}
                      alt={`${item.movie.clean_title} poster`}
                    />
                  ) : (
                    <div className="my-rating-poster-fallback">
                      <Film size={45} />
                    </div>
                  )}

                </Link>


                <div className="my-rating-content">

                  <div className="my-rating-movie-heading">

                    <div>
                      <Link
                        to={`/movies/${item.movie_id}`}
                        className="my-rating-movie-title"
                      >
                        {item.movie.clean_title}
                      </Link>

                      <span className="my-rating-year">
                        {item.movie.year || "Unknown year"}
                      </span>
                    </div>

                  </div>


                  {/* USER STAR RATING */}

                  <div className="my-rating-stars">

                    {[1, 2, 3, 4, 5].map((star) => (
                      <Star
                        key={star}
                        size={17}
                        fill={
                          star <= Number(item.rating)
                            ? "currentColor"
                            : "none"
                        }
                      />
                    ))}

                    <strong>
                      {Number(item.rating).toFixed(1)} / 5
                    </strong>

                  </div>


                  {/* REVIEW */}

                  {item.review ? (

                    <div className="my-rating-review">

                      <MessageSquare size={15} />

                      <p>{item.review}</p>

                    </div>

                  ) : (

                    <p className="my-rating-no-review">
                      No written review.
                    </p>

                  )}


                  {/* DATE */}

                  <div className="my-rating-date">
                    <CalendarDays size={14} />

                    <span>
                      Rated on {formatDate(item.created_at)}
                    </span>
                  </div>


                  {/* ACTION */}

                  <Link
                    to={`/movies/${item.movie_id}`}
                    className="my-rating-edit-link"
                  >
                    Edit Rating
                  </Link>

                </div>

              </article>

            ))}

          </div>

        )}

      </main>


      <footer className="my-ratings-footer">
        <Film size={15} />
        CineMatch — Discover. Explore. Enjoy.
      </footer>

    </div>
  );
}


export default MyRatings;
