
import { Navigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext.jsx";


function AdminRoute({ children }) {
  const { user, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="auth-loading">
        Loading...
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        replace
      />
    );
  }

  if (!user?.is_admin) {
    return (
      <Navigate
        to="/"
        replace
      />
    );
  }

  return children;
}


export default AdminRoute;
