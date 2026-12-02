
import movieApi from "./movieApi.js";

// ==========================================
// GET CURRENT USER'S RATINGS
// ==========================================

export const getMyRatings = async () => {
  const response = await movieApi.get("/ratings/me");
  return response.data;
};


// ==========================================
// GET USER'S RATING FOR A MOVIE
// ==========================================

export const getMovieRating = async (movieId) => {
  const response = await movieApi.get(`/ratings/${movieId}`);
  return response.data;
};


// ==========================================
// CREATE MOVIE RATING
// ==========================================

export const createMovieRating = async (ratingData) => {
  const response = await movieApi.post("/ratings", ratingData);
  return response.data;
};


// ==========================================
// UPDATE MOVIE RATING
// ==========================================

export const updateMovieRating = async (movieId, ratingData) => {
  const response = await movieApi.put(
    `/ratings/${movieId}`,
    ratingData
  );

  return response.data;
};


// ==========================================
// DELETE MOVIE RATING
// ==========================================

export const deleteMovieRating = async (movieId) => {
  const response = await movieApi.delete(`/ratings/${movieId}`);
  return response.data;
};
