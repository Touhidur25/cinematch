
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

import "./index.css";

import App from "./App.jsx";
import MovieDetails from "./pages/MovieDetails.jsx";
import Popular from "./pages/Popular.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Profile from "./pages/Profile.jsx";
import MyRatings from "./pages/MyRatings.jsx";
import MyCollections from "./pages/MyCollections.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";
import AdminCollections from "./pages/AdminCollections.jsx";

import { AuthProvider } from "./context/AuthContext.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import AdminRoute from "./components/AdminRoute.jsx";


createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <Routes>

          <Route path="/" element={<App />} />

          <Route
            path="/movies/:movieId"
            element={<MovieDetails />}
          />

          <Route
            path="/popular"
            element={<Popular />}
          />

          <Route
            path="/recommendations"
            element={<Recommendations />}
          />

          <Route
            path="/login"
            element={<Login />}
          />

          <Route
            path="/register"
            element={<Register />}
          />

          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />

          <Route
            path="/my-ratings"
            element={
              <ProtectedRoute>
                <MyRatings />
              </ProtectedRoute>
            }
          />

          <Route
            path="/my-collections"
            element={
              <ProtectedRoute>
                <MyCollections />
              </ProtectedRoute>
            }
          />

          <Route
            path="/admin"
            element={
              <AdminRoute>
                <AdminDashboard />
              </AdminRoute>
            }
          />

          <Route
            path="/admin/collections/:collectionType"
            element={
              <AdminRoute>
                <AdminCollections />
              </AdminRoute>
            }
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />

        </Routes>
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>
);
