import os
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from database import create_table, get_connection

app = FastAPI(
    title="Movie API",
    version="1.0.0",
    description="Manage a personal list of movies you have watched or want to watch.",
)
create_table()


# Fields the client sends when creating or updating a movie
class Movie(BaseModel):
    title: str = Field(min_length=1, examples=["Inception"])
    director: str = Field(min_length=1, examples=["Christopher Nolan"])
    year: int = Field(ge=1888, le=2100, examples=[2010])
    status: Literal["to_watch", "watched"] = Field(examples=["watched"])
    rating: Optional[int] = Field(default=None, ge=1, le=5, examples=[5])


# Shapes of the responses, shown in Swagger
class MovieOut(Movie):
    id: int = Field(examples=[1])


class Message(BaseModel):
    message: str = Field(examples=["Movie deleted"])


class NotFound(BaseModel):
    detail: str = Field(examples=["Movie not found"])


class BadRequest(BaseModel):
    detail: list[str] = Field(examples=[["title: Field required"]])


BAD_INPUT = {400: {"model": BadRequest, "description": "Invalid input"}}
ID_ERRORS = {**BAD_INPUT, 404: {"model": NotFound, "description": "Movie not found"}}


# Return 400 (not the default 422) for bad input
@app.exception_handler(RequestValidationError)
def bad_input(request: Request, exc: RequestValidationError):
    errors = [f"{e['loc'][-1]}: {e['msg']}" for e in exc.errors()]
    return JSONResponse(status_code=400, content={"detail": errors})


# Find one movie, or return 404 if it does not exist
def find_movie(movie_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM movies WHERE id = ?", (movie_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return dict(row)


# Used by the pipeline to check that the new version is live
@app.get("/health", summary="Health check")
def health():
    return {"status": "ok", "version": os.getenv("APP_VERSION", "local")}


@app.post("/api/v1/movies", status_code=201, response_model=MovieOut,
          responses=BAD_INPUT, summary="Add a movie")
def create_movie(movie: Movie):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO movies (title, director, year, status, rating) "
        "VALUES (?, ?, ?, ?, ?)",
        (movie.title, movie.director, movie.year, movie.status, movie.rating),
    )
    conn.commit()
    movie_id = cursor.lastrowid
    conn.close()
    return {"id": movie_id, **movie.model_dump()}


@app.get("/api/v1/movies", response_model=list[MovieOut], summary="List all movies")
def get_movies():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM movies").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/api/v1/movies/{movie_id}", response_model=MovieOut,
         responses=ID_ERRORS, summary="Get one movie")
def get_movie(movie_id: int):
    return find_movie(movie_id)


@app.put("/api/v1/movies/{movie_id}", response_model=MovieOut,
         responses=ID_ERRORS, summary="Update a movie")
def update_movie(movie_id: int, movie: Movie):
    find_movie(movie_id)
    conn = get_connection()
    conn.execute(
        "UPDATE movies SET title = ?, director = ?, year = ?, status = ?, rating = ? "
        "WHERE id = ?",
        (movie.title, movie.director, movie.year, movie.status, movie.rating, movie_id),
    )
    conn.commit()
    conn.close()
    return {"id": movie_id, **movie.model_dump()}


@app.delete("/api/v1/movies/{movie_id}", response_model=Message,
            responses=ID_ERRORS, summary="Delete a movie")
def delete_movie(movie_id: int):
    find_movie(movie_id)
    conn = get_connection()
    conn.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
    conn.commit()
    conn.close()
    return {"message": "Movie deleted"}


# Remove the unused 422 response from the docs, since this API returns 400
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version,
                         description=app.description, routes=app.routes)
    for path in schema["paths"].values():
        for operation in path.values():
            operation["responses"].pop("422", None)
    for name in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(name, None)
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi