
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import {
  getCurrentUser,
  loginUser as loginUserApi,
  logoutUser as logoutUserApi,
  registerUser as registerUserApi,
  updateUserProfile as updateUserProfileApi,
} from "../api/authService.js";


const AuthContext = createContext(null);


export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);


  // Restore authentication after page refresh
  useEffect(() => {
    const restoreSession = async () => {
      const token = localStorage.getItem("access_token");

      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const currentUser = await getCurrentUser();
        setUser(currentUser);
      } catch (error) {
        localStorage.removeItem("access_token");
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    restoreSession();
  }, []);


  // Login
  const login = async (credentials) => {
    await loginUserApi(credentials);

    const currentUser = await getCurrentUser();

    setUser(currentUser);

    return currentUser;
  };


  // Register
  const register = async (userData) => {
    return await registerUserApi(userData);
  };


  // Update profile
  const updateProfile = async (userData) => {
    const updatedUser = await updateUserProfileApi(userData);

    setUser(updatedUser);

    return updatedUser;
  };


  // Logout
  const logout = async () => {
    try {
      await logoutUserApi();
    } finally {
      setUser(null);
    }
  };


  const value = {
    user,
    loading,
    isAuthenticated: Boolean(user),
    login,
    register,
    updateProfile,
    logout,
  };


  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}


// Custom hook
export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider"
    );
  }

  return context;
}
