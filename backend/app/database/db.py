import sqlite3
import os
from contextlib import contextmanager
from pathlib import Path
from backend.app.core.config import settings
from backend.app.core.logging import logger

def init_db():
    """Initializes SQLite database schema and creates tables if not present."""
    os.makedirs(settings.DB_DIR, exist_ok=True)
    conn = sqlite3.connect(settings.SQLITE_DB_PATH)
    try:
        # Enable WAL mode and foreign keys for concurrency
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")

        cursor = conn.cursor()

        # 1. Processing Jobs Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS processing_jobs (
            job_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            file_type TEXT NOT NULL,
            file_size_bytes INTEGER NOT NULL,
            language TEXT NOT NULL,
            status TEXT NOT NULL,
            confidence REAL,
            regions_count INTEGER DEFAULT 0,
            latency_ms REAL DEFAULT 0.0,
            error_message TEXT,
            metadata_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 2. Training Jobs Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS training_jobs (
            job_id TEXT PRIMARY KEY,
            language TEXT NOT NULL,
            architecture TEXT NOT NULL,
            epochs INTEGER NOT NULL,
            batch_size INTEGER NOT NULL,
            status TEXT NOT NULL,
            current_epoch INTEGER DEFAULT 0,
            loss REAL,
            output_dir TEXT,
            log_output TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        );
        """)

        # 3. Evaluation Runs Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluation_runs (
            run_id TEXT PRIMARY KEY,
            language TEXT NOT NULL,
            ground_truth_len INTEGER NOT NULL,
            hypothesis_len INTEGER NOT NULL,
            cer REAL NOT NULL,
            wer REAL NOT NULL,
            char_accuracy REAL NOT NULL,
            word_accuracy REAL NOT NULL,
            normalization_mode TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 4. Dataset Metadata Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS dataset_metadata (
            language TEXT PRIMARY KEY,
            script TEXT NOT NULL,
            sample_count INTEGER DEFAULT 0,
            manifest_exists INTEGER DEFAULT 0,
            categories_json TEXT,
            splits_json TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 5. Model Versions Table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS model_versions (
            language TEXT PRIMARY KEY,
            architecture TEXT NOT NULL,
            version TEXT NOT NULL,
            checkpoint_path TEXT,
            checkpoint_exists INTEGER DEFAULT 0,
            checksum TEXT,
            status TEXT NOT NULL,
            metrics_json TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        conn.commit()
        logger.info(f"Database initialized at {settings.SQLITE_DB_PATH}")
    finally:
        conn.close()

@contextmanager
def get_db_connection():
    """Context manager for SQLite connections with row_factory as sqlite3.Row."""
    conn = sqlite3.connect(settings.SQLITE_DB_PATH, timeout=20.0)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
