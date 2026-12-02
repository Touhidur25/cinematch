
import Navbar from "../components/Navbar.jsx";
import Recommendation from "../components/recommendation/recommendation.jsx";

function Recommendations() {
  return (
    <div className="app">
      <Navbar />

      <main className="recommendation-page">
        <Recommendation type="personalized" />
      </main>

      <footer className="footer">
        <div className="footer-brand">
          CineMatch
        </div>

        <p>Discover. Explore. Enjoy.</p>

        <span>Movie Recommendation System · 2026</span>
      </footer>
    </div>
  );
}

export default Recommendations;
