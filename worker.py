
from pathlib import Path
import subprocess
import sys
import os
import re
import threading
from datetime import datetime
import json
from dotenv import load_dotenv
from ai_analyst import generate_daily_report, generate_anomaly_report
from analyst_storage import save_ai_report

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from telegram_bot.receiver import (
    start_telegram_bot,
    stop_telegram_bot
)

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# ==========================================
# ABSA BACKGROUND JOB MANAGER
# ==========================================

absa_lock = threading.Lock()

absa_state = {
    "status": "idle",
    "batch_id": None,
    "review_count": None,
    "total_reviews_processed": 0,
    "batches_completed": 0,
    "remaining_reviews": None,
    "started_at": None,
    "finished_at": None,
    "error": None,
    "stdout": None,
    "stderr": None,
}

# ==========================================
# ABSA STATUS PERSISTENCE
# ==========================================

ABSA_STATUS_FILE = BASE_DIR / "absa_job_status.json"


def save_absa_state():
    """Persist current ABSA job state to disk."""

    temp_file = ABSA_STATUS_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as f:
        json.dump(absa_state, f, ensure_ascii=False, indent=2)

    temp_file.replace(ABSA_STATUS_FILE)


def load_absa_state():
    """Restore ABSA job state after Worker restart."""

    if not ABSA_STATUS_FILE.exists():
        return

    try:
        with ABSA_STATUS_FILE.open("r", encoding="utf-8") as f:
            saved_state = json.load(f)

        if saved_state.get("status") == "running":
            saved_state["status"] = "failed"
            saved_state["error"] = (
                "Worker restarted while ABSA job was running. "
                "Please inspect the pipeline before retrying."
            )
            saved_state["finished_at"] = datetime.now().isoformat()

        absa_state.update(saved_state)

        save_absa_state()

    except (json.JSONDecodeError, OSError) as e:
        print("Cannot restore ABSA status:", str(e))

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start Telegram Bot
    await start_telegram_bot()

    try:
        yield
    finally:
        # Stop Telegram Bot
        await stop_telegram_bot()


app = FastAPI(
    title="Vexere Social Listening Worker",
    description="Python worker for Vexere Customer Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan,
)

load_absa_state()

if not ABSA_STATUS_FILE.exists():
    with absa_lock:
        save_absa_state()


def run_script(script_name: str, task_name: str):
    """Execute an approved Python script from the project directory."""

    script = BASE_DIR / script_name

    if not script.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Script not found: {script_name}",
        )

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=300,
            check=False,
        )

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail=f"{task_name} timed out after 300 seconds.",
        )

    if result.returncode != 0:
        raise HTTPException(
            status_code=500,
            detail={
                "message": f"{task_name} failed.",
                "stdout": result.stdout,
                "stderr": result.stderr,
            },
        )

    return {
        "status": "success",
        "task": task_name,
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }




def execute_absa_pipeline():

    script = BASE_DIR / "run_absa_pipeline.py"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=28800,
            check=False,
        )

        # Extract aggregate results from the multi-batch pipeline output.
        batch_match = re.search(r"LAST_BATCH_ID:\s*(\S+)", result.stdout)
        total_match = re.search(r"TOTAL_REVIEWS_PROCESSED:\s*(\d+)", result.stdout)
        batches_match = re.search(r"BATCHES_COMPLETED:\s*(\d+)", result.stdout)
        remaining_match = re.search(r"REMAINING_REVIEWS:\s*(\d+)", result.stdout)

        batch_id = batch_match.group(1) if batch_match else None
        total_reviews = int(total_match.group(1)) if total_match else 0
        batches_completed = int(batches_match.group(1)) if batches_match else 0
        remaining_reviews = int(remaining_match.group(1)) if remaining_match else None

        with absa_lock:
            absa_state["stdout"] = result.stdout
            absa_state["stderr"] = result.stderr
            absa_state["batch_id"] = batch_id
            absa_state["review_count"] = total_reviews
            absa_state["total_reviews_processed"] = total_reviews
            absa_state["batches_completed"] = batches_completed
            absa_state["remaining_reviews"] = remaining_reviews

            if result.returncode == 0 and remaining_reviews == 0:
                absa_state["status"] = "completed"
                absa_state["error"] = None
            elif result.returncode == 0:
                absa_state["status"] = "failed"
                absa_state["error"] = (
                    "Pipeline exited successfully but did not confirm zero remaining reviews."
                )
            else:
                absa_state["status"] = "failed"
                absa_state["error"] = (
                    f"Pipeline exited with code {result.returncode}"
                )

    except subprocess.TimeoutExpired:
        with absa_lock:
            absa_state["status"] = "failed"
            absa_state["error"] = (
                "ABSA pipeline timed out after 28800 seconds (8 hours)."
            )

    except Exception as e:
        with absa_lock:
            absa_state["status"] = "failed"
            absa_state["error"] = str(e)

    finally:
        with absa_lock:
            absa_state["finished_at"] = datetime.now().isoformat()
            save_absa_state()



@app.get("/")
def root():
    return {
        "service": "Vexere Social Listening Worker",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project_directory": str(BASE_DIR),
    }


@app.post("/crawl/google-play")
def crawl_google_play():
    return run_script(
        "crawler_google_play.py",
        "google_play_crawler",
    )


@app.post("/crawl/app-store")
def crawl_app_store():
    return run_script(
        "crawler_app_store.py",
        "app_store_crawler",
    )


@app.post("/load/google-play")
def load_google_play():
    return run_script(
        "load_google_play_to_db.py",
        "google_play_database_loader",
    )


@app.post("/load/app-store")
def load_app_store():
    return run_script(
        "load_app_store_to_db.py",
        "app_store_database_loader",
    )


@app.post("/process")
def process_social_data():
    return run_script(
        "preprocess_social_data.py",
        "social_data_preprocessing"
    )


@app.post("/normalize")
def normalize_social_data():
    return run_script(
        "normalize_vietnamese.py",
        "vietnamese_normalization"
    )


@app.post("/classify/rule-based")
def classify_rule_based():
    return run_script(
        "classify_social_content.py",
        "rule_based_classification"
    )


@app.post("/classify/ml-fallback")
def classify_ml_fallback():
    return run_script(
        "predict_real_reviews.py",
        "ml_content_classification"
    )


@app.post("/sentiment/phobert")
def predict_phobert_sentiment():
    return run_script(
        "predict_phobert_sentiment.py",
        "phobert_sentiment_analysis"
    )




@app.post("/absa/run-batch")
def run_absa_batch():

    with absa_lock:

        if absa_state["status"] == "running":
            raise HTTPException(
                status_code=409,
                detail="An ABSA batch is already running."
            )

        started_at = datetime.now().isoformat()

        absa_state.update({
            "status": "running",
            "batch_id": None,
            "review_count": None,
            "total_reviews_processed": 0,
            "batches_completed": 0,
            "remaining_reviews": None,
            "started_at": started_at,
            "finished_at": None,
            "error": None,
            "stdout": None,
            "stderr": None,
        })

        save_absa_state()

    thread = threading.Thread(
        target=execute_absa_pipeline,
        daemon=False,
    )

    try:
        thread.start()
    except Exception as e:
        with absa_lock:
            absa_state["status"] = "failed"
            absa_state["error"] = str(e)
            absa_state["finished_at"] = datetime.now().isoformat()
            save_absa_state()

        raise HTTPException(
            status_code=500,
            detail="Could not start ABSA background job."
        )

    return {
        "status": "running",
        "message": "ABSA pipeline started successfully.",
        "started_at": started_at,
    }




@app.get("/absa/status")
def get_absa_status():

    with absa_lock:
        return dict(absa_state)


from fastapi import Query
from typing import Optional
import psycopg2
import os

@app.get("/analytics/anomalies")
def get_anomalies(
    status: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200)
):
    conn = None

    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5433,
            dbname=os.getenv("DB_NAME", "vexere"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD")
        )

        with conn.cursor() as cur:
            query = """
                SELECT
                    anomaly_id,
                    detected_at,
                    metric_date,
                    data_source,
                    metric_name,
                    metric_value,
                    baseline_value,
                    deviation_pct,
                    severity,
                    description,
                    status
                FROM analytics.anomaly_events
                WHERE (%s IS NULL OR status = %s)
                  AND (%s IS NULL OR severity = %s)
                ORDER BY detected_at DESC
                LIMIT %s;
            """

            cur.execute(
                query,
                (status, status, severity, severity, limit)
            )

            columns = [desc[0] for desc in cur.description]

            return [
                dict(zip(columns, row))
                for row in cur.fetchall()
            ]

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database query failed: {str(e)}"
        )

    finally:
        if conn:
            conn.close()




@app.post("/analyst/daily-report")
def create_daily_report():

    try:
        result = generate_daily_report()

        if result.get("status") != "success":
            raise HTTPException(
                status_code=500,
                detail="AI report generation failed"
            )

        report_id = save_ai_report(
            report_type="daily_intelligence",
            report=result["report"],
            model=result["model"]
        )

        return {
            "status": "success",
            "report_id": report_id,
            "report_type": "daily_intelligence",
            "delivery_status": "pending"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyst/anomaly-alert/{anomaly_id}")
def create_anomaly_alert(anomaly_id: int):

    try:
        result = generate_anomaly_report(anomaly_id)

        if result.get("status") != "success":
            raise HTTPException(
                status_code=500,
                detail="AI anomaly report generation failed"
            )

        report_id = save_ai_report(
            report_type="anomaly_alert",
            report=result["report"],
            model=result["model"],
            anomaly_id=anomaly_id
        )

        return {
            "status": "success",
            "report_id": report_id,
            "report_type": "anomaly_alert",
            "anomaly_id": anomaly_id,
            "delivery_status": "pending"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
