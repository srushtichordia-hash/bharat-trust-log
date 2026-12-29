"""Vercel serverless entrypoint for Bharat Trust Log FastAPI app."""

from log_server.app import app

__all__ = ["app"]
