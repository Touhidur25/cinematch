
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import {
  Film,
  Bookmark,
  Heart,
  Eye,
  ArrowLeft,
  Clapperboard,
  Trash2,
  Layers,
  CalendarDays,
} from "lucide-react";

import {
  getMyCollections,
  removeFromCollection,
} from "../api/collectionService.js";

import Navbar from "../components/Navbar.jsx";

import "./MyCollections.css";


const collectionTabs = [
  {
    type: "all",
    label: "All Movies",
    icon: Layers,
  },
  {
    type: "watch_later",
    label: "Watch Later",
    icon: Bookmark,
  },
  {
    type: "favorite",
    label: "Favorites",
    icon: Heart,
  },
  {
    type: "watched",
    label: "Watched",
    icon: Eye,
  },
];


const collectionLabels = {
  watch_later: "Watch Later",
  favorite: "Favorite",
  watched: "Watched",
};


const collectionIcons = {
  watch_later: Bookmark,
  favorite: Heart,
  watched: Eye,
};


function formatDate(date) {
  if (!date) return "Date unavailable";

  return new Date(date).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
}


function MyCollections() {
  const [collections, setCollections] = useState([]);

  const [activeTab, setActiveTab] = useState("all");

  const [loading, setLoading] = useState(true);

  const [removingId, setRemovingId] = useState(null);

  const [error, setError] = useState("");

  const [message, setMessage] = useState("");


  // ==========================================
  // FETCH USER COLLECTIONS
  // ==========================================

  useEffect(() => {
    let isActive = true;

    const fetchCollections = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await getMyCollections();

        const movieList = Array.isArray(response.movies)
          ? response.movies
          : [];

        if (isActive) {
          setCollections(movieList);
        }

      } catch (err) {
        console.error("My collections fetching error:", err);

        if (isActive) {
          setError(
            err.response?.data?.detail ||
              "Unable to load your collections. Please try again."
          );
        }

      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    fetchCollections();

    return () => {
      isActive = false;
    };
  }, []);


  // ==========================================
  // FILTER COLLECTIONS
  // ==========================================

  const filteredMovies = useMemo(() => {
    if (activeTab === "all") {
      return collections;
    }

    return collections.filter(
      (movie) => movie.collection_type === activeTab
    );

  }, [collections, activeTab]);


  // ==========================================
  // COLLECTION COUNTS
  // ==========================================

  const collectionCounts = useMemo(() => {
    return {
      all: collections.length,

      watch_later: collections.filter(
        (movie) => movie.collection_type === "watch_later"
      ).length,

      favorite: collections.filter(
        (movie) => movie.collection_type === "favorite"
      ).length,

      watched: collections.filter(
        (movie) => movie.collection_type === "watched"
      ).length,
    };

  }, [collections]);


  // ==========================================
  // REMOVE MOVIE FROM COLLECTION
  // ==========================================

  const handleRemove = async (movie) => {
    const collectionType = movie.collection_type;

    const movieId = movie.movieId;

    const collectionId = movie.collection_id;

    try {
      setRemovingId(collectionId);
      setError("");
      setMessage("");

      await removeFromCollection(
        collectionType,
        movieId
      );

      setCollections((previous) =>
        previous.filter(
          (item) => item.collection_id !== collectionId
        )
      );

      setMessage(
        `${movie.clean_title} removed from ${collectionLabels[collectionType]}.`
      );

    } catch (err) {
      console.error("Collection removal error:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to remove this movie. Please try again."
      );

    } finally {
      setRemovingId(null);
    }
  };


  // ==========================================
  // LOADING STATE
  // ==========================================

  if (loading) {
    return (
      <div className="my-collections-page">

        <Navbar />

        <div className="my-collections-loading">
          <div className="loader"></div>

          <p>Loading your movie collections...</p>
        </div>

      </div>
    );
  }


  return (
    <div className="my-collections-page">

      <Navbar />

      <main className="my-collections-container">

        {/* BACK LINK */}

        <Link to="/profile" className="my-collections-back-link">
          <ArrowLeft size={17} />
          Back to Profile
        </Link>


        {/* PAGE HEADING */}

        <div className="my-collections-heading">

          <span className="my-collections-eyebrow">
            YOUR PERSONAL LIBRARY
          </span>

          <h1>My Collections</h1>

          <p>
            Keep track of your favorite movies, watchlist,
            and movies you have already watched.
          </p>

        </div>


        {/* COLLECTION SUMMARY */}

        <div className="my-collections-summary">

          <div className="my-collections-summary-icon">
            <Film size={25} />
          </div>

          <div>
            <strong>{collectionCounts.all}</strong>
            <span>Collection Items</span>
          </div>

        </div>


        {/* COLLECTION TABS */}

        <div className="my-collections-tabs">

          {collectionTabs.map((tab) => {
            const Icon = tab.icon;

            return (
              <button
                key={tab.type}
                type="button"
                className={`my-collections-tab ${
                  activeTab === tab.type ? "active" : ""
                }`}
                onClick={() => {
                  setActiveTab(tab.type);
                  setError("");
                  setMessage("");
                }}
              >

                <Icon size={17} />

                <span>{tab.label}</span>

                <strong>
                  {collectionCounts[tab.type]}
                </strong>

              </button>
            );
          })}

        </div>


        {/* ERROR MESSAGE */}

        {error && (
          <div className="my-collections-error">
            {error}
          </div>
        )}


        {/* SUCCESS MESSAGE */}

        {message && (
          <div className="my-collections-success">
            {message}
          </div>
        )}


        {/* EMPTY STATE */}

        {filteredMovies.length === 0 && !error ? (

          <div className="my-collections-empty">

            <Film size={50} />

            <h2>
              {activeTab === "all"
                ? "Your Collection Is Empty"
                : `No ${collectionTabs.find(
                    (tab) => tab.type === activeTab
                  )?.label} Movies`}
            </h2>

            <p>
              {activeTab === "all"
                ? "Start building your personal movie library by adding movies to your collections."
                : "You haven't added any movies to this collection yet."}
            </p>

            <Link
              to="/"
              className="my-collections-explore-button"
            >
              <Clapperboard size={17} />
              Explore Movies
            </Link>

          </div>

        ) : (

          /* COLLECTION MOVIES GRID */

          <div className="my-collections-grid">

            {filteredMovies.map((movie) => {

              const Icon =
                collectionIcons[movie.collection_type] || Film;

              return (
                <article
                  className="my-collection-card"
                  key={movie.collection_id}
                >

                  {/* POSTER */}

                  <Link
                    to={`/movies/${movie.movieId}`}
                    className="my-collection-poster"
                  >

                    {movie.poster_url ? (

                      <img
                        src={movie.poster_url}
                        alt={`${movie.clean_title} poster`}
                        loading="lazy"
                      />

                    ) : (

                      <div className="my-collection-poster-fallback">
                        <Film size={45} />
                      </div>

                    )}

                  </Link>


                  {/* MOVIE CONTENT */}

                  <div className="my-collection-content">

                    <div className="my-collection-movie-heading">

                      <Link
                        to={`/movies/${movie.movieId}`}
                        className="my-collection-movie-title"
                      >
                        {movie.clean_title}
                      </Link>

                      <span className="my-collection-year">
                        {movie.year || "Unknown year"}
                      </span>

                    </div>


                    {/* COLLECTION TYPE */}

                    <div className={`my-collection-type ${movie.collection_type}`}>

                      <Icon size={14} />

                      <span>
                        {collectionLabels[movie.collection_type]}
                      </span>

                    </div>


                    {/* ADDED DATE */}

                    <div className="my-collection-date">

                      <CalendarDays size={14} />

                      <span>
                        Added on {formatDate(movie.created_at)}
                      </span>

                    </div>


                    {/* ACTIONS */}

                    <div className="my-collection-actions">

                      <Link
                        to={`/movies/${movie.movieId}`}
                        className="my-collection-view-link"
                      >
                        View Details
                      </Link>

                      <button
                        type="button"
                        className="my-collection-remove-button"
                        onClick={() => handleRemove(movie)}
                        disabled={removingId === movie.collection_id}
                        title="Remove from collection"
                      >

                        <Trash2 size={15} />

                        <span>
                          {removingId === movie.collection_id
                            ? "Removing..."
                            : "Remove"}
                        </span>

                      </button>

                    </div>

                  </div>

                </article>
              );
            })}

          </div>

        )}

      </main>


      {/* FOOTER */}

      <footer className="my-collections-footer">

        <Film size={15} />

        CineMatch — Discover. Explore. Enjoy.

      </footer>

    </div>
  );
}


export default MyCollections;
