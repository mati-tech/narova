import pytest

from app.jobs import (
    EphemeralJobStore,
    InvalidJobTransitionError,
    JobNotFoundError,
)


class Clock:
    def __init__(self) -> None:
        self.value = 1000.0

    def __call__(self) -> float:
        return self.value

    def advance(self, seconds: float) -> None:
        self.value += seconds


def test_job_prompt_is_removed_when_job_completes() -> None:
    store = EphemeralJobStore()
    job = store.create("A cinematic mountain sunrise")
    store.update(job.job_id, status="processing", progress=35)
    completed = store.update(
        job.job_id, status="completed", progress=100
    )
    assert completed.prompt is None
    assert completed.status == "completed"


def test_failed_job_does_not_retain_prompt() -> None:
    store = EphemeralJobStore()
    job = store.create("A short film")
    failed = store.update(
        job.job_id, status="failed", progress=20, error_code="provider_error"
    )
    assert failed.prompt is None


def test_cancel_removes_prompt_and_prevents_further_updates() -> None:
    store = EphemeralJobStore()
    job = store.create("A short film")
    cancelled = store.cancel(job.job_id)
    assert cancelled.status == "cancelled"
    assert cancelled.prompt is None
    with pytest.raises(InvalidJobTransitionError):
        store.update(job.job_id, status="processing", progress=10)


def test_job_expires_and_is_removed() -> None:
    clock = Clock()
    store = EphemeralJobStore(ttl_seconds=60, clock=clock)
    job = store.create("Temporary prompt")
    clock.advance(61)
    with pytest.raises(JobNotFoundError):
        store.get(job.job_id)
    assert store.cleanup_expired() == 0


def test_cleanup_removes_all_expired_jobs() -> None:
    clock = Clock()
    store = EphemeralJobStore(ttl_seconds=10, clock=clock)
    first = store.create("First")
    second = store.create("Second")
    clock.advance(10)
    assert store.cleanup_expired() == 2
    for job_id in (first.job_id, second.job_id):
        with pytest.raises(JobNotFoundError):
            store.get(job_id)


@pytest.mark.parametrize("prompt", ["", "   ", "x" * 4001])
def test_invalid_prompt_is_rejected(prompt: str) -> None:
    with pytest.raises(ValueError):
        EphemeralJobStore().create(prompt)


def test_completed_job_requires_full_progress() -> None:
    store = EphemeralJobStore()
    job = store.create("A short film")
    store.update(job.job_id, status="processing", progress=90)
    with pytest.raises(ValueError):
        store.update(job.job_id, status="completed", progress=90)


def test_invalid_status_transition_is_rejected() -> None:
    store = EphemeralJobStore()
    job = store.create("A short film")
    with pytest.raises(InvalidJobTransitionError):
        store.update(job.job_id, status="completed", progress=100)


def test_public_job_view_never_exposes_prompt() -> None:
    store = EphemeralJobStore()
    job = store.create("A private prompt that must not be returned")
    public = job.public_view()
    assert "prompt" not in public
    assert public["job_id"] == job.job_id
    assert public["status"] == "queued"



def test_processing_progress_can_be_updated_without_state_transition() -> None:
    store = EphemeralJobStore()
    job = store.create("prompt")
    store.update(job.job_id, status="processing", progress=10)
    updated = store.update(job.job_id, status="processing", progress=60)
    assert updated.status == "processing"
    assert updated.progress == 60


def test_terminal_job_cannot_receive_same_status_update() -> None:
    store = EphemeralJobStore()
    job = store.create("prompt")
    store.update(job.job_id, status="processing", progress=100)
    store.update(job.job_id, status="completed", progress=100)
    with pytest.raises(InvalidJobTransitionError):
        store.update(job.job_id, status="completed", progress=100)
