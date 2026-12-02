
import asyncio

import httpx

from backend.app.core.config import settings


class TMDBService:
    BASE_URL = "https://api.themoviedb.org/3/movie"

    def __init__(self):
        self.access_token = settings.tmdb_read_access_token
        self.image_base_url = settings.tmdb_image_base_url.rstrip("/")

        # In-memory caches
        self.poster_cache = {}
        self.details_cache = {}

    # ==========================================
    # COMMON IMAGE URL BUILDER
    # ==========================================

    def build_image_url(self, image_path, size="w500"):
        if not image_path:
            return None

        base_url = self.image_base_url.rsplit("/", 1)[0]

        return f"{base_url}/{size}{image_path}"

    # ==========================================
    # FETCH MOVIE POSTER
    # ==========================================

    async def fetch_poster(self, client, tmdb_id, semaphore):
        if tmdb_id is None:
            return None

        tmdb_id = int(tmdb_id)

        if tmdb_id in self.poster_cache:
            return self.poster_cache[tmdb_id]

        if not self.access_token:
            return None

        async with semaphore:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/{tmdb_id}",
                    headers={
                        "Authorization": f"Bearer {self.access_token}",
                        "accept": "application/json",
                    },
                )

                if response.status_code == 404:
                    self.poster_cache[tmdb_id] = None
                    return None

                response.raise_for_status()

                data = response.json()

                poster_url = self.build_image_url(
                    data.get("poster_path"),
                    "w500"
                )

                self.poster_cache[tmdb_id] = poster_url

                return poster_url

            except (httpx.HTTPError, ValueError) as error:
                print(f"TMDB error for ID {tmdb_id}: {error}")
                return None

    # ==========================================
    # GET MULTIPLE POSTER URLS
    # ==========================================

    async def get_poster_urls(self, tmdb_ids):
        if not self.access_token:
            return {}

        unique_ids = list({
            int(tmdb_id)
            for tmdb_id in tmdb_ids
            if tmdb_id is not None
        })

        if not unique_ids:
            return {}

        semaphore = asyncio.Semaphore(5)

        async with httpx.AsyncClient(timeout=15.0) as client:
            tasks = [
                self.fetch_poster(client, tmdb_id, semaphore)
                for tmdb_id in unique_ids
            ]

            results = await asyncio.gather(*tasks)

        return dict(zip(unique_ids, results))

    # ==========================================
    # FETCH COMPLETE MOVIE DETAILS
    # ==========================================

    async def fetch_movie_details(self, tmdb_id):

        if tmdb_id is None:
            return None

        tmdb_id = int(tmdb_id)

        if tmdb_id in self.details_cache:
            return self.details_cache[tmdb_id]

        if not self.access_token:
            return None

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:

                response = await client.get(
                    f"{self.BASE_URL}/{tmdb_id}",
                    headers={
                        "Authorization": f"Bearer {self.access_token}",
                        "accept": "application/json",
                    },
                )

                if response.status_code == 404:
                    self.details_cache[tmdb_id] = None
                    return None

                response.raise_for_status()

                data = response.json()

                movie_details = {
                    "tmdb_id": tmdb_id,
                    "overview": data.get("overview"),
                    "release_date": data.get("release_date"),
                    "runtime": data.get("runtime"),
                    "vote_average": data.get("vote_average"),
                    "vote_count": data.get("vote_count"),
                    "original_language": data.get("original_language"),
                    "status": data.get("status"),
                    "tagline": data.get("tagline"),
                    "poster_url": self.build_image_url(
                        data.get("poster_path"),
                        "w500"
                    ),
                    "backdrop_url": self.build_image_url(
                        data.get("backdrop_path"),
                        "w1280"
                    ),
                    "tmdb_genres": [
                        genre.get("name")
                        for genre in data.get("genres", [])
                    ],
                }

                self.details_cache[tmdb_id] = movie_details

                # Reuse the poster URL in the existing poster cache.
                self.poster_cache[tmdb_id] = movie_details["poster_url"]

                return movie_details

        except (httpx.HTTPError, ValueError) as error:
            print(f"TMDB details error for ID {tmdb_id}: {error}")
            return None


tmdb_service = TMDBService()
