"""Check the packages of `studio generate` against an in-memory queue."""

import hashlib
import json
from types import SimpleNamespace

import httpx
import pytest

from studio_sdk import StudioClient, StudioError, cli, generate

SHOTS = [
    {"id": "shot-1", "code": "S01", "overlap_start_s": 0, "overlap_end_s": 0},
    {
        "id": "shot-2",
        "code": "S02",
        "start_s": 1.0,
        "end_s": 2.0,
        "overlap_start_s": 0.5,
        "overlap_end_s": 0.25,
    },
]
TASK = {
    "id": "task-1",
    "state": "queued",
    "backend": "browser",
    "progress": 0,
    "frames_done": None,
    "worker_frames": True,
    "error": "",
}


@pytest.fixture
def queue(monkeypatch):
    """A client whose uploads and requests are recorded. `states` ends the task."""

    fake = SimpleNamespace(sent=[], uploads=[], known={}, states=[], answer=None)

    def handle(request):
        assert request.method == "POST" and request.url.path == "/api/v1/gpu/queue"
        fake.sent.append(json.loads(request.content))
        return fake.answer or httpx.Response(201, json={"created": True, "task": TASK})

    def upload(self, path, *, media_role):
        fake.uploads.append((path.name, media_role, path.read_bytes()))
        known = hashlib.sha256(path.read_bytes()).hexdigest() in fake.known
        return "known" if known else f"media-{len(fake.uploads)}"

    def client():
        return StudioClient(
            "https://studio.example.org",
            "example",
            transport=httpx.MockTransport(handle),
            sleep=lambda _: None,
        )

    monkeypatch.setattr(StudioClient, "from_env", client)
    monkeypatch.setattr(StudioClient, "upload_media_id", upload)
    monkeypatch.setattr(
        StudioClient,
        "project_detail",
        lambda *_: {"project": {"id": "project-1"}, "shots": SHOTS},
    )
    monkeypatch.setattr(
        StudioClient,
        "find_media",
        lambda _, sha256: SimpleNamespace(
            items=[
                SimpleNamespace(id="known", media_role=role)
                for role in fake.known.get(sha256, [])
            ]
        ),
    )

    def read(self, task_id):
        state = fake.states.pop(0)
        if isinstance(state, Exception):
            raise state
        task = generate.GpuTaskOut.model_construct(**{**TASK, "state": state})
        return SimpleNamespace(task=task)

    monkeypatch.setattr(StudioClient, "read_gpu_task", read)
    monkeypatch.setattr(
        generate.EnqueueResponse,
        "model_validate",
        lambda data: generate.EnqueueResponse.model_construct(
            created=data["created"],
            task=generate.GpuTaskOut.model_construct(**data["task"]),
        ),
    )
    fake.client = client()
    return fake


def server_hash(payload):
    """The hash rule of the server, written out."""
    task = {k: v for k, v in payload.items() if k not in ("package_sha256", "review")}
    text = json.dumps(
        task, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return hashlib.sha256(text.encode()).hexdigest()


def test_zip_is_reproducible_and_refuses_links(tmp_path):
    def page(name, order):
        root = tmp_path / name
        (root / "css").mkdir(parents=True)
        (root / ".git").mkdir()
        for item in order:
            (root / item).write_text(item)
        (root / ".git/config").write_text(name)
        (root / ".DS_Store").write_text(name)
        return root

    names = ["index.html", "css/a.css", "b.js"]
    first = generate.zip_folder(page("one", names), tmp_path / "1.zip")
    other = page("two", names[::-1])
    second = generate.zip_folder(other, tmp_path / "2.zip")
    assert first.read_bytes() == second.read_bytes()
    with generate.zipfile.ZipFile(first) as archive:
        assert archive.namelist() == ["b.js", "css/a.css", "index.html"]
        assert archive.testzip() is None
    (other / "link").symlink_to(tmp_path)
    with pytest.raises(ValueError, match="symbolic link"):
        generate.zip_folder(other, tmp_path / "3.zip")
    with pytest.raises(ValueError, match="index.html"):
        generate.zip_folder(other / "css", tmp_path / "4.zip")


def test_video_names_each_file_once_and_keeps_the_review_out_of_the_hash(
    queue, tmp_path
):
    for name in ("a.PNG", "b.png", "clip.mp4", "guide.wav"):
        (tmp_path / name).write_text(name)
    make = {
        "shot": "s02",
        "prompt": "é",
        "start_frame": tmp_path / "a.PNG",
        "references": [tmp_path / n for n in ("a.PNG", "clip.mp4", "b.png")],
        "audio": tmp_path / "guide.wav",
        "seconds": 5.0,
    }
    generate.video(queue.client, "demo", **make, override="A test")
    request = queue.sent[0]
    payload = request["payload"]
    assert payload["h3"] == {
        "prompt": "é",
        "start_frame": "start_frame.png",
        "audio": "audio.wav",
        "references": ["start_frame.png", "reference-1.png"],
        "ref_videos": ["ref_video-1.mp4"],
        "seconds": 5.0,
    }
    assert {name: file["role"] for name, file in payload["files"].items()} == {
        "start_frame.png": "start_frame",
        "audio.wav": "audio",
        "ref_video-1.mp4": "ref_video",
        "reference-1.png": "reference",
    }
    assert [role for _, role, _ in queue.uploads] == [
        "image",
        "audio",
        "video",
        "image",
    ]
    assert payload["clock"] == {"start": 0.5, "end": 5.5}
    assert payload["package_sha256"] == server_hash(payload)
    assert payload["review"]["package_sha256"] == payload["package_sha256"]
    # A review of another package stays as it is, so the server refuses it.
    review = {"reviewer": "R", "verdict": "pass", "package_sha256": "other", "at": "x"}
    generate.video(queue.client, "demo", **make, review=review)
    assert queue.sent[1]["payload"]["review"] == review


def test_dry_run_prints_the_request_that_would_be_sent(queue, tmp_path, capsys):
    scene = tmp_path / "scene.blend"
    scene.write_bytes(b"scene")
    command = ["generate", "render", str(scene), "--project", "demo", "--shot", "S01"]
    command += ["--frames", "1-8", "--fps", "24"]
    assert cli.run([*command, "--dry-run"]) == 0
    unknown = json.loads(capsys.readouterr().out)
    assert unknown["payload"]["files"]["scene.blend"]["media_id"] is None
    assert unknown["payload"]["package_sha256"] is None
    # The same bytes with another role are not reused.
    queue.known[hashlib.sha256(b"scene").hexdigest()] = ["image", "general"]
    assert cli.run([*command, "--dry-run"]) == 0
    known = json.loads(capsys.readouterr().out)
    assert queue.uploads == queue.sent == []
    assert cli.run(command) == 0
    assert queue.sent == [known]
    assert known["payload"]["render"] == {
        "mode": "private",
        "start": 1,
        "end": 8,
        "fps": 24,
    }


@pytest.mark.parametrize(
    ("states", "code"),
    [
        (["queued", StudioError("GET", "/", 503, "later"), "completed"], 0),
        (["running", "failed"], 1),
        (["cancelled"], 1),
        (["unconfirmed"], 1),
    ],
)
def test_wait_exit_codes(queue, tmp_path, capsys, states, code):
    (tmp_path / "index.html").write_text("page")
    queue.states = states
    command = ["generate", "browser", str(tmp_path), "--project", "demo"]
    command += ["--shot", "S01", "--size", "64x36", "--fps", "29.97"]
    assert cli.run([*command, "--frames", "0-9", "--wait"]) == code
    assert json.loads(capsys.readouterr().out)["task"]["id"] == "task-1"
    assert queue.sent[0]["payload"]["browser"]["fps"] == 29.97


def test_wait_timeout(queue, monkeypatch, capsys):
    clock = iter([0.0, 2.0, 9.0])
    monkeypatch.setattr(generate, "monotonic", lambda: next(clock))
    queue.states = ["queued", "queued"]
    command = ["generate", "image", "--project", "demo", "--shot", "S01"]
    command += ["--prompt", "x", "--size", "512x512", "--wait", "--timeout", "8"]
    assert cli.run(command) == 3
    assert json.loads(capsys.readouterr().out)["timed_out"] is True


def test_server_refusal_names_the_field(queue, capsys):
    loc = ["body", "payload", "image", "width"]
    detail = [{"loc": loc, "msg": "Input should be a multiple of 16"}]
    queue.answer = httpx.Response(422, json={"detail": detail})
    command = ["generate", "image", "--project", "demo", "--asset", "a1"]
    assert cli.run([*command, "--prompt", "x", "--size", "5x5"]) == 1
    assert "payload.image.width: Input should be a multiple" in capsys.readouterr().err
    # The client sent it: only the server judges a size.
    assert queue.sent[0]["payload"]["image"]["destination"] == "asset"
    assert queue.sent[0]["shot_id"] is None
