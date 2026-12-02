
import movieApi from "./movieApi.js";

// Dashboard analytics
export const getAdminDashboard = async () => {
  const response = await movieApi.get("/admin/dashboard");
  return response.data;
};

// Popular movies
export const getAdminPopularMovies = async (topN = 10) => {
  const response = await movieApi.get("/admin/popular-movies", {
    params: { top_n: topN },
  });
  return response.data;
};

// Most rated movies
export const getAdminMostRatedMovies = async (topN = 10) => {
  const response = await movieApi.get("/admin/most-rated-movies", {
    params: { top_n: topN },
  });
  return response.data;
};

// Recent registered users
export const getAdminRecentUsers = async (limit = 10) => {
  const response = await movieApi.get("/admin/recent-users", {
    params: { limit },
  });
  return response.data;
};

// Recent ratings
export const getAdminRecentRatings = async (limit = 10) => {
  const response = await movieApi.get("/admin/recent-ratings", {
    params: { limit },
  });
  return response.data;
};

// User list with search and pagination
export const getAdminUsers = async (params = {}) => {
  const response = await movieApi.get("/admin/users", { params });
  return response.data;
};

// Activate or deactivate user
export const updateAdminUserStatus = async (userId, isActive) => {
  const response = await movieApi.patch(
    `/admin/users/${userId}/status`,
    { is_active: isActive }
  );
  return response.data;
};

// Global collections - all users
export const getAdminGlobalCollections = async (
  collectionType,
  params = {}
) => {
  const response = await movieApi.get(
    `/admin/collections/${collectionType}`,
    { params }
  );

  return response.data;
};
