
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  Film,
  Search,
  SlidersHorizontal,
  ChevronLeft,
  ChevronRight,
  Clapperboard,
  Star,
  CalendarDays,
  X,
} from "lucide-react";

import { getMovies } from "./api/movieService.js";
import Navbar from "./components/Navbar.jsx";

import "./App.css";

const PAGE_SIZE = 20;

const genres = [
  "Action",
  "Adventure",
  "Animation",
  "Comedy",
  "Crime",
  "Documentary",
  "Drama",
  "Fantasy",
  "Horror",
  "Romance",
  "Sci-Fi",
  "Thriller",
];

function MoviePoster({ movie, hue }) {
  const [imageLoaded, setImageLoaded] = useState(
    Boolean(movie.poster_url)
  );

  useEffect(() => {
    setImageLoaded(Boolean(movie.poster_url));
  }, [movie.poster_url]);

  return (
    <div
      className="movie-poster"
      style={{ "--poster-hue": hue }}
    >
      {movie.poster_url && imageLoaded && (
        <img
          src={movie.poster_url}
          alt={`${movie.clean_title} poster`}
          loading="lazy"
          onError={() => setImageLoaded(false)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            display: "block",
          }}
        />
      )}

      {!imageLoaded && (
        <>
          <div className="poster-overlay"></div>
          <div className="poster-icon">
            <Film size={48} strokeWidth={1.2} />
          </div>
        </>
      )}

      <span className="poster-year">
        {movie.year || "Unknown"}
      </span>

      <span className="poster-id">
        #{movie.movieId}
      </span>
    </div>
  );
}

function App() {
  const [movies, setMovies] = useState([]);
  const [total, setTotal] = useState(0);

  const [searchInput, setSearchInput] = useState("");
  const [genre, setGenre] = useState("");
  const [year, setYear] = useState("");

  const [activeSearch, setActiveSearch] = useState("");
  const [activeGenre, setActiveGenre] = useState("");
  const [activeYear, setActiveYear] = useState("");

  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // FETCH MOVIES

  const fetchMovies = async (
    search = "",
    selectedGenre = "",
    selectedYear = "",
    currentPage = 0
  ) => {
    try {
      setLoading(true);
      setError("");

      const params = {
        limit: PAGE_SIZE,
        offset: currentPage * PAGE_SIZE,
      };

      if (search.trim()) params.q = search.trim();
      if (selectedGenre) params.genre = selectedGenre;
      if (selectedYear) params.year = Number(selectedYear);

      const data = await getMovies(params);

      setMovies(data.movies);
      setTotal(data.total);
    } catch (err) {
      console.error("Movie fetching error:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to load movies. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMovies();
  }, []);

  // SEARCH

  const handleSearch = (event) => {
    event.preventDefault();

    setActiveSearch(searchInput);
    setActiveGenre(genre);
    setActiveYear(year);
    setPage(0);

    fetchMovies(searchInput, genre, year, 0);
  };

  // CLEAR FILTERS

  const handleClearFilters = () => {
    setSearchInput("");
    setGenre("");
    setYear("");

    setActiveSearch("");
    setActiveGenre("");
    setActiveYear("");

    setPage(0);

    fetchMovies("", "", "", 0);
  };

  // PAGINATION

  const handlePageChange = (newPage) => {
    if (
      newPage < 0 ||
      newPage >= Math.ceil(total / PAGE_SIZE)
    ) {
      return;
    }

    setPage(newPage);

    fetchMovies(
      activeSearch,
      activeGenre,
      activeYear,
      newPage
    );

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const totalPages = Math.ceil(total / PAGE_SIZE);

  return (
    <div className="app">
      <Navbar />

      <main>
        {/* HERO SECTION */}

        <section className="hero" id="home">
          <div className="hero-content">
            <div className="hero-label">
              <Clapperboard size={15} />
              YOUR PERSONAL MOVIE DISCOVERY
            </div>

            <h1>
              Discover your next
              <br />
              <span>favorite movie.</span>
            </h1>

            <p>
              Explore thousands of movies, discover hidden gems,
              and find something worth watching.
            </p>

            <a href="#movies" className="hero-button">
              Explore Movies
              <ChevronRight size={18} />
            </a>
          </div>

          <div className="hero-decoration">
            <div className="hero-circle circle-one"></div>
            <div className="hero-circle circle-two"></div>
            <Film size={150} strokeWidth={0.7} />
          </div>
        </section>

        {/* MOVIE CATALOG */}

        <section className="catalog-section" id="movies">
          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                EXPLORE COLLECTION
              </span>

              <h2>Discover Movies</h2>

              <p>
                Find the perfect movie for your next watch.
              </p>
            </div>

            <div className="movie-count">
              <Film size={17} />
              <span>{total.toLocaleString()} Movies</span>
            </div>
          </div>

          {/* FILTER PANEL */}

          <form
            className="filter-panel"
            onSubmit={handleSearch}
          >
            <div className="search-box">
              <Search size={20} />

              <input
                type="text"
                placeholder="Search movies..."
                value={searchInput}
                onChange={(event) =>
                  setSearchInput(event.target.value)
                }
              />

              {searchInput && (
                <button
                  type="button"
                  className="clear-search"
                  onClick={() => setSearchInput("")}
                  aria-label="Clear search"
                >
                  <X size={17} />
                </button>
              )}
            </div>

            <div className="filter-control">
              <SlidersHorizontal size={17} />

              <select
                value={genre}
                onChange={(event) =>
                  setGenre(event.target.value)
                }
              >
                <option value="">All Genres</option>

                {genres.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div className="filter-control year-control">
              <CalendarDays size={17} />

              <input
                type="number"
                placeholder="Year"
                min="1870"
                max="2100"
                value={year}
                onChange={(event) =>
                  setYear(event.target.value)
                }
              />
            </div>

            <button
              type="submit"
              className="search-button"
            >
              <Search size={17} />
              Search
            </button>

            <button
              type="button"
              className="reset-button"
              onClick={handleClearFilters}
              title="Clear filters"
            >
              <X size={17} />
            </button>
          </form>

          {/* RESULTS INFO */}

          <div className="results-info">
            <span>
              Showing{" "}
              <strong>
                {total === 0 ? 0 : page * PAGE_SIZE + 1}
                –
                {Math.min((page + 1) * PAGE_SIZE, total)}
              </strong>{" "}
              of{" "}
              <strong>{total.toLocaleString()}</strong> movies
            </span>

            {(activeSearch || activeGenre || activeYear) && (
              <span className="filter-active">
                Filters applied
              </span>
            )}
          </div>

          {/* LOADING / ERROR / MOVIES */}

          {loading ? (
            <div className="loading-state">
              <div className="loader"></div>
              <p>Discovering movies...</p>
            </div>
          ) : error ? (
            <div className="error-state">
              <Film size={36} />

              <h3>Something went wrong</h3>

              <p>{error}</p>

              <button
                className="search-button"
                onClick={() =>
                  fetchMovies(
                    activeSearch,
                    activeGenre,
                    activeYear,
                    page
                  )
                }
              >
                Try Again
              </button>
            </div>
          ) : movies.length === 0 ? (
            <div className="empty-state">
              <Search size={42} />

              <h3>No movies found</h3>

              <p>
                Try another search term or change your filters.
              </p>

              <button
                className="search-button"
                onClick={handleClearFilters}
              >
                Clear Filters
              </button>
            </div>
          ) : (
            <div className="movie-grid">
              {movies.map((movie) => {
                const hue = (movie.movieId * 47) % 360;

                return (
                  <Link
                    to={`/movies/${movie.movieId}`}
                    className="movie-card"
                    key={movie.movieId}
                    style={{
                      display: "block",
                      color: "inherit",
                      textDecoration: "none",
                    }}
                  >
                    <MoviePoster
                      movie={movie}
                      hue={hue}
                    />

                    <div className="movie-info">
                      <h3 title={movie.clean_title}>
                        {movie.clean_title}
                      </h3>

                      <div className="movie-meta">
                        <span>
                          <CalendarDays size={13} />
                          {movie.year || "N/A"}
                        </span>

                        <span>
                          <Star size={13} />
                          Movie
                        </span>
                      </div>

                      <div className="genre-list">
                        {(movie.genres || "Unknown")
                          .split("|")
                          .slice(0, 3)
                          .map((item) => (
                            <span
                              className="genre-tag"
                              key={item}
                            >
                              {item}
                            </span>
                          ))}
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          )}

          {/* PAGINATION */}

          {!loading && !error && totalPages > 1 && (
            <div className="pagination">
              <button
                className="page-button"
                disabled={page === 0}
                onClick={() => handlePageChange(page - 1)}
              >
                <ChevronLeft size={18} />
                Previous
              </button>

              <span className="page-indicator">
                Page <strong>{page + 1}</strong> of{" "}
                <strong>{totalPages}</strong>
              </span>

              <button
                className="page-button"
                disabled={page >= totalPages - 1}
                onClick={() => handlePageChange(page + 1)}
              >
                Next
                <ChevronRight size={18} />
              </button>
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

export default App;
