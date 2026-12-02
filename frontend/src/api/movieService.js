
import movieApi from "./movieApi.js";

export const getMovies = async (params = {}) => {
  const response = await movieApi.get("/movies", { params });
  return response.data;
};

export const searchMovies = async (params) => {
  const response = await movieApi.get("/movies/search", { params });
  return response.data;
};

export const getMovieDetails = async (movieId) => {
  const response = await movieApi.get(`/movies/${movieId}`);
  return response.data;
};

export const getPopularMovies = async (topN = 10) => {
  const response = await movieApi.get("/movies/popular", {
    params: { top_n: topN },
  });
  return response.data;
};

export const getUserRecommendations = async (userId, topN = 10) => {
  const response = await movieApi.get(`/recommendations/${userId}`, {
    params: { top_n: topN },
  });
  return response.data;
};

// Personalized recommendations for the authenticated user
export const getMyRecommendations = async (topN = 10) => {
  const response = await movieApi.get("/recommendations/me", {
    params: { top_n: topN },
  });

  return response.data;
};

export const getSimilarMovies = async (movieId, topN = 10) => {
  const response = await movieApi.get(`/movies/${movieId}/similar`, {
    params: { top_n: topN },
  });
  return response.data;
};
