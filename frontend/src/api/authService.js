
import movieApi from "./movieApi.js";

// Register a new user
export const registerUser = async (userData) => {
  const response = await movieApi.post(
    "/auth/register",
    userData
  );

  return response.data;
};

// Login user
export const loginUser = async (credentials) => {
  const response = await movieApi.post(
    "/auth/login",
    credentials
  );

  const { access_token } = response.data;

  localStorage.setItem("access_token", access_token);

  return response.data;
};

// Get logged-in user's profile
export const getCurrentUser = async () => {
  const response = await movieApi.get("/auth/me");

  return response.data;
};

// Update user profile
export const updateUserProfile = async (userData) => {
  const response = await movieApi.put(
    "/auth/me",
    userData
  );

  return response.data;
};

// Logout user
export const logoutUser = async () => {
  try {
    await movieApi.post("/auth/logout");
  } finally {
    localStorage.removeItem("access_token");
  }
};
