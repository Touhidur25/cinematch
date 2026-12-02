
import movieApi from "./movieApi.js";

// ==========================================
// ADD MOVIE TO COLLECTION
// ==========================================

export const addToCollection = async (movieId, collectionType) => {
  const response = await movieApi.post("/collections", {
    movie_id: Number(movieId),
    collection_type: collectionType,
  });

  return response.data;
};


// ==========================================
// GET ALL USER COLLECTIONS
// ==========================================

export const getMyCollections = async () => {
  const response = await movieApi.get("/collections");

  return response.data;
};


// ==========================================
// GET SPECIFIC COLLECTION
// ==========================================

export const getMyCollectionByType = async (collectionType) => {
  const response = await movieApi.get(
    `/collections/${collectionType}`
  );

  return response.data;
};


// ==========================================
// REMOVE MOVIE FROM COLLECTION
// ==========================================

export const removeFromCollection = async (
  collectionType,
  movieId
) => {
  const response = await movieApi.delete(
    `/collections/${collectionType}/${movieId}`
  );

  return response.data;
};
