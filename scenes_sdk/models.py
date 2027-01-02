"""Generated from the Scenes OpenAPI document. Do not edit."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from scenes_sdk.gpu_targets import (
    CloudrunTarget,
    ColabTarget,
    HiggsfieldTarget,
    HyperaiTarget,
    SimulatedTarget,
    VastTarget,
    VeoTarget,
)


class _Model(BaseModel):
    """A response body, or a request body that allows more fields."""

    model_config = ConfigDict(
        extra="allow",
        validate_by_name=True,
        validate_by_alias=True,
        defer_build=True,
    )


class _Request(BaseModel):
    """A request body. Unknown fields are an error."""

    model_config = ConfigDict(
        extra="forbid",
        validate_by_name=True,
        validate_by_alias=True,
        defer_build=True,
    )


class ActiveWorkOut(_Model):
    """A generation, or one frame range of a render."""

    end: int | None
    frame: int | None
    id: str
    progress: float
    project_id: str | None
    shot_code: str
    shot_id: str | None
    slot: int
    variant: str


class AddDomainRequest(_Request):
    """Connect a domain."""

    domain: Annotated[str, Field(max_length=253)]


class AlignOptions(_Request):
    """Times of known words. The media is one recording, or an uncompressed tar of several."""

    passages: Annotated[list[AlignPassage], Field(min_length=1, max_length=10000)]
    sources: Annotated[
        dict[str, Annotated[str, Field(max_length=255)]], Field(max_length=64)
    ]


class AlignPassage(_Request):
    """Known words between two times of a recording."""

    begin: Annotated[float, Field(ge=0, le=86400)]
    end: Annotated[float, Field(ge=0, le=86400)]
    pieces: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=1000)]],
        Field(min_length=1, max_length=10000),
    ]
    source: Annotated[str, Field(max_length=255)]


class ArtistAccountsRequest(_Request):
    """Set the account handles of an artist, by network.

    A handle is stored without `@`, in the case of the request. `null` or
    `""` removes the handle of the network. A network that the request does
    not name stays.
    """

    accounts: Annotated[dict[str, str | None], Field(max_length=20)]


class AssemblyCamera(_Request):
    """A saved camera in assembly coordinates."""

    aspect: Annotated[float, Field(ge=0.2, le=5)] | None = None
    focal_mm: Annotated[float, Field(ge=8, le=400)] = 35
    focus_part: str | None = None
    fov: Annotated[float, Field(ge=5, le=140)] | None = None
    id: Annotated[str, Field(min_length=1, max_length=100)]
    label: Annotated[str, Field(max_length=120)] | None = None
    lighting: Literal["daylight", "studio", "stage", "warm", "night"] | None = None
    model_item_id: None = None
    position: Annotated[list[Any], Field(min_length=3, max_length=3)]
    roll_deg: Annotated[float, Field(ge=-180, le=180)] = 0
    sensor_width_mm: Annotated[float, Field(le=120, gt=0)] = 36
    target: Annotated[list[Any], Field(min_length=3, max_length=3)]


class AssemblyComponent(_Request):
    """Stable occurrence key and placement in parent GLB metres and XYZ degrees."""

    asset_id: Annotated[str, Field(min_length=1, max_length=128)]
    detail: Literal["full", "proxy"] = "full"
    key: Annotated[str, Field(pattern="^[a-zA-Z0-9_-]{1,80}$")]
    kind: Literal["model", "assembly"] = "model"
    line: AssemblyLine | None = None
    position: Annotated[list[Any], Field(min_length=3, max_length=3)] = [0.0, 0.0, 0.0]
    rotation: Annotated[list[Any], Field(min_length=3, max_length=3)] = [0.0, 0.0, 0.0]
    visible: bool = True


class AssemblyConnection(_Request):
    """Two path:anchor references which must meet in world space."""

    a: Annotated[str, Field(max_length=1100, pattern="^[a-zA-Z0-9_/-]+:[^:]+$")]
    b: Annotated[str, Field(max_length=1100, pattern="^[a-zA-Z0-9_/-]+:[^:]+$")]
    tolerance_m: Annotated[float, Field(ge=0, le=100)] = 0.01


class AssemblyDefinition(_Request):
    """An ordered, nested set of model and assembly occurrences."""

    cameras: Annotated[list[AssemblyCamera], Field(max_length=256)] = Field(
        default_factory=list
    )
    components: Annotated[list[AssemblyComponent], Field(max_length=128)]
    connections: Annotated[list[AssemblyConnection], Field(max_length=256)] = Field(
        default_factory=list
    )
    environment: AssemblyEnvironment | None = None


class AssemblyEnvironment(_Request):
    """Shared light and optional native stage for the whole scene."""

    guide_vertical_offset_m: float = 0
    lighting: Literal["daylight", "studio", "warm", "stage", "night"] = "daylight"
    render_scene_media_id: Annotated[str, Field(min_length=1)] | None = None


class AssemblyLine(_Request):
    """Select a specific line if the asset contains several models."""

    model_id: str
    subgroup_id: str | None = None
    view: str


class AssetDetailResponse(_Model):
    """An asset with its subgroups, items, links, uses, and feedback."""

    asset: dict[str, Any]
    feedback: list[dict[str, Any]]
    items: list[AssetItemOut]
    links: list[dict[str, Any]]
    subgroups: list[dict[str, Any]]
    usages: list[AssetUsageOut]


class AssetItemOut(_Model):
    """An asset item with the events available to the caller."""

    allowed_transitions: list[str]
    effective_phase: Literal[
        "eligible", "ineligible_status", "do_not_use", "soft_deleted"
    ]
    id: str
    status: Literal["review", "approved", "rejected"]


class AssetItemResponse(_Model):
    """One asset item, with what the caller must correct on a 3D model."""

    item: AssetItemOut
    warnings: list[str] | None = None


class AssetUsageOut(_Model):
    """One project or shot binding returned by `read_asset`."""

    asset_id: str
    created_at: datetime
    id: str
    pinned_item_ids: list[str] | None = None
    project_cover_url: str | None = None
    project_id: str
    project_slug: str
    project_title: str
    role_note: str = ""
    shot_code: str | None = None
    shot_frame_media_id: str | None = None
    shot_frame_revision_id: str | None = None
    shot_frame_url: str | None = None
    shot_id: str | None = None
    subgroup_id: str | None = None
    workspace_id: str


class AudioClipListResponse(_Model):
    """Independent audio clips of a project."""

    items: list[AudioClipOut]


class AudioClipOut(_Model):
    """One independent movable audio clip placed on a project Timeline track."""

    color: str = ""
    created_at: datetime
    duration_s: float
    end_s: float
    fade_in_s: float = 0
    fade_out_s: float = 0
    gain_db: float = 0
    group_label: str = ""
    id: str
    label: str
    line_id: str = ""
    locked: bool = False
    media: MediaOut | None = None
    media_id: str
    muted: bool = False
    notes: str = ""
    project_id: str
    revision_id: str | None = None
    revision_label: str | None = None
    revision_selected: bool | None = None
    revision_status: Literal["draft", "review", "approved", "rejected"] | None = None
    revision_version: int | None = None
    row_version: int
    sort_order: int = 0
    source_offset_s: float = 0
    speaker: str = ""
    start_s: float
    text: str = ""
    track: str
    updated_at: datetime


class AudioClipResponse(_Model):
    """One audio clip."""

    audio_clip: AudioClipOut


class BalanceRefreshReceipt(_Model):
    """gpugen will read and report every balance of this workspace."""

    requested: Literal[True]


class BindProjectAssetRequest(_Request):
    """Bind an asset (and optional subgroup + pinned items) to a project or specific shot."""

    asset_id: str
    pinned_item_ids: list[str] = Field(default_factory=list)
    role_note: Annotated[str, Field(max_length=1000)] = ""
    shot_id: str | None = None
    subgroup_id: str | None = None


class BlenderRender(_Request):
    """Inclusive Cycles frame range in one self-contained scene."""

    end: Annotated[int, Field(ge=1, le=1048574)]
    fps: Annotated[int, Field(ge=1, le=120)]
    mode: Literal["cloud", "hybrid", "private"]
    start: Annotated[int, Field(ge=1, le=1048574)]


class BrowserRender(_Request):
    """Inclusive frame range of a web animation. Frame N shows N / fps seconds."""

    end: Annotated[int, Field(ge=0, le=1048574)]
    fps: int | float
    height: Annotated[int, Field(ge=16, le=4096)]
    start: Annotated[int, Field(ge=0, le=1048574)]
    transparent: bool = False
    width: Annotated[int, Field(ge=16, le=4096)]


class BrowserView(_Request):
    """How a private worker shows the page of a web animation."""

    fps: int | float
    height: Annotated[int, Field(ge=16, le=4096)]
    transparent: bool = False
    width: Annotated[int, Field(ge=16, le=4096)]


class BulkAudioClipItem(_Request):
    """One clip to create (when `id` is omitted) or update (when `id` is given)."""

    clear_revision: bool = False
    color: Annotated[str, Field(max_length=32)] | None = None
    duration_s: Annotated[float, Field(gt=0)] | None = None
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    fade_in_s: Annotated[float, Field(ge=0)] | None = None
    fade_out_s: Annotated[float, Field(ge=0)] | None = None
    gain_db: Annotated[float, Field(ge=-60, le=24)] | None = None
    group_label: Annotated[str, Field(max_length=160)] | None = None
    id: str | None = None
    label: Annotated[str, Field(max_length=160)] | None = None
    line_id: Annotated[str, Field(max_length=64)] | None = None
    locked: bool | None = None
    media_id: str | None = None
    muted: bool | None = None
    notes: Annotated[str, Field(max_length=2000)] | None = None
    revision_id: str | None = None
    sort_order: int | None = None
    source_offset_s: Annotated[float, Field(ge=0)] | None = None
    speaker: Annotated[str, Field(max_length=120)] | None = None
    start_s: Annotated[float, Field(ge=0)] | None = None
    text: Annotated[str, Field(max_length=4000)] | None = None
    track: Annotated[str, Field(min_length=1, max_length=64)] | None = None


class BulkAudioClipsRequest(_Request):
    """Create, move, edit, or delete up to 500 audio clips in one atomic transaction."""

    clips: Annotated[list[BulkAudioClipItem], Field(max_length=500)] = Field(
        default_factory=list
    )
    delete_ids: Annotated[list[str], Field(max_length=500)] = Field(
        default_factory=list
    )


class BulkAudioClipsResponse(_Model):
    """All audio clips of the project after an atomic bulk edit."""

    created: int
    deleted: int
    items: list[AudioClipOut]
    updated: int


class BulkShotsRequest(_Request):
    """Shots to create or change, by code. Each shot changes only its sent fields."""

    shots: Annotated[list[UpsertShotRequest], Field(min_length=1, max_length=500)]


class BulkShotsResponse(_Model):
    """Shots in request order and the counts for a bulk upsert."""

    created: int
    shots: list[ShotOut]
    updated: int


class CalendarResponse(_Model):
    """Projects with dates, Popster publications, timed release slots, and checklists."""

    checklists: list[ProjectChecklistOut] = []
    projects: list[ProjectSummaryOut]
    publications: list[dict[str, Any]]
    slots: list[CalendarSlotOut]
    unscheduled: list[ProjectSummaryOut]


class CalendarSlotOut(_Model):
    """One timed slot of a release plan, with its plan state."""

    id: str
    job_id: str | None = None
    popster_publication_id: str | None = None
    popster_stage: Literal["draft", "review", "rejected", "released"] | None = None
    position: int
    project_id: str
    project_slug: str
    project_title: str
    revision_id: str | None = None
    revision_label: str | None = None
    scheduled_at: datetime
    state: Literal["planned", "queued", "sent", "published", "failed"]
    target: Literal["main", "reel"]


class CameraPinIn(_Request):
    """Exact 3D camera viewpoint pinned to an image reference on the asset's 3D model.

    Coordinates are in GLB / Three.js metres: +X right, +Y up, +Z front (floor at y = 0).
    """

    aspect: Annotated[float, Field(ge=0.2, le=5)] | None = None
    focal_mm: Annotated[float, Field(ge=8, le=400)] = 35
    fov: Annotated[float, Field(ge=5, le=140)] | None = None
    label: Annotated[str, Field(max_length=120)] | None = None
    lighting: Literal["daylight", "studio", "stage", "warm", "night"] | None = None
    model_item_id: str | None = None
    position: Annotated[list[Any], Field(min_length=3, max_length=3)]
    roll_deg: Annotated[float, Field(ge=-180, le=180)] = 0
    sensor_width_mm: Annotated[float, Field(le=120, gt=0)] = 36
    target: Annotated[list[Any], Field(min_length=3, max_length=3)]


class CameraPinOut(_Model):
    """Exact 3D camera viewpoint pinned to an image reference on the asset's 3D model."""

    aspect: float = 1.7777777777777777
    focal_mm: float = 35
    fov: float = 32.27
    label: str | None = None
    lighting: str | None = None
    model_item_id: str | None = None
    position: list[float]
    roll_deg: float = 0
    sensor_width_mm: float = 36
    target: list[float]


class CaptionFile(_Request):
    """A caption file (SRT or WebVTT media) in one language."""

    format: Literal["srt", "vtt"]
    language: Annotated[
        str,
        Field(
            min_length=2, max_length=20, pattern="^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
        ),
    ]
    media_id: Annotated[str, Field(min_length=1, max_length=64)]


class CarriedRevisionOut(_Model):
    """A revision that a new version received from its source project."""

    revision_id: str
    source_revision_id: str
    stage: Literal["brief", "lyrics"]


class ChannelTagsOut(_Model):
    """The Popster channel tags of the workspace: full videos and Reels."""

    main: list[str]
    reel: list[str]


class ChannelTagsPatch(_Request):
    """The channel tags to change; an omitted list stays."""

    main: Annotated[list[str], Field(max_length=10)] | None = None
    reel: Annotated[list[str], Field(max_length=10)] | None = None


class ChecklistMainOut(_Model):
    """The state of the main release slot of a project and its Popster stage."""

    popster_stage: Literal["draft", "review", "rejected", "released"] | None = None
    state: Literal["planned", "queued", "sent", "published", "failed"]


class ChecklistStepOut(_Model):
    """One production step of a project: approved, in review, and expected items."""

    done: int
    pending: int
    step: Literal[
        "brief",
        "lyrics",
        "script",
        "music",
        "timing",
        "storyboard",
        "edit",
        "frames",
        "shots",
        "cover",
        "thumbnail",
        "reels",
        "package",
        "plan",
    ]
    total: int


class ClockMove(_Request):
    """A part of the current clock that a push puts at a new time."""

    from_end: Annotated[float, Field(ge=0)]
    from_start: Annotated[float, Field(ge=0)]
    to_start: Annotated[float, Field(ge=0)]


class ComputeJobOut(_Model):
    """One direct job. A render has one job for each frame."""

    assigned_machine_id: str | None
    attempt: int
    created_at: datetime
    error: (
        Literal["transfer", "execution", "timeout", "interrupted", "invalid_input"]
        | None
    )
    feature: str | None
    filename: str | None
    frame: int
    id: str
    kind: Literal[
        "transcode",
        "blender",
        "browser",
        "stems",
        "demucs",
        "stem_fission",
        "transcribe",
        "align",
        "matte_depth",
        "kimodo",
        "simplify",
        "assemble",
    ]
    machine_id: str | None
    media_id: str
    output_media_id: str | None
    params: dict[str, Any]
    progress: float | None
    public_worker: bool
    state: Literal["queued", "running", "completed", "failed", "cancelled"]
    waiting_reason: str | None = None


class ComputeRequest(_Request):
    """One operation on one file. Send the options of its own kind only."""

    align: AlignOptions | None = None
    browser: BrowserView | None = None
    demucs: DemucsOptions | None = None
    end_frame: Annotated[int, Field(ge=0, le=1048574)] | None = None
    frame: Annotated[int, Field(ge=0, le=1048574)] = 1
    kimodo: KimodoOptions | None = None
    kind: Literal[
        "transcode",
        "blender",
        "browser",
        "stems",
        "demucs",
        "stem_fission",
        "transcribe",
        "align",
        "matte_depth",
        "kimodo",
    ]
    machine_id: str | None = None
    matte_depth: MatteDepthOptions | None = None
    media_id: str
    stem_fission: StemFissionOptions | None = None
    stems: StemsOptions | None = None
    transcode: TranscodeOptions | None = None
    transcribe: TranscribeOptions | None = None


class ComputeResponse(_Model):
    """The private workers, their direct jobs and the compute settings."""

    can_share: bool
    jobs: list[ComputeJobOut]
    latest_docker_build: LatestDockerBuild | None = None
    machines: list[WorkerOut]
    offload_video_transcodes: bool
    preference: Literal["own", "hybrid", "cloud"]
    public_kinds: list[Literal["transcode", "demucs", "simplify", "assemble"]]


class ConfirmContactRequest(_Request):
    """Prove that the address is yours."""

    code: Annotated[str, Field(pattern="^\\d{6}$")]


class ContactAddressRequest(_Request):
    """Send the messages of the contact form to another address."""

    email: Annotated[str, Field(max_length=254)]


class CostGroupOut(_Model):
    """The totals of one group of the cost ledger."""

    credits: dict[str, float]
    entries: int
    key: str | None
    production_cost: ProductionCostOut | None = None
    run_overhead_usd: float
    total_usd: float
    usd_by_basis: dict[str, float]


class CostIn(_Request):
    """One cost. Give `amount_usd`, or `credits` with `credit_unit`, or both."""

    amount_usd: Annotated[float, Field(ge=0, le=1000000)] | None = None
    basis: Literal["computed", "billed", "credits", "included"]
    compute_seconds: Annotated[float, Field(ge=0)] | None = None
    credit_unit: Annotated[str, Field(min_length=1, max_length=40)] | None = None
    credits: Annotated[float, Field(ge=0, le=1000000000)] | None = None
    model: Annotated[str, Field(max_length=120)] = ""
    note: Annotated[str, Field(max_length=1000)] = ""
    occurred_at: datetime | None = None
    provider: Annotated[str, Field(max_length=80)] = ""


class CostSummaryResponse(_Model):
    """The cost totals, largest USD total first."""

    group_by: str
    items: list[CostGroupOut]
    total_usd: float


class CreateAgentRemarkRequest(_Request):
    """Attach an automated check or review remark from an external agent."""

    agent_name: Annotated[str, Field(max_length=80)] | None = None
    asset_item_id: str | None = None
    detail: Annotated[str, Field(max_length=4000)] = ""
    evidence_media_id: str | None = None
    label: Annotated[str, Field(min_length=1, max_length=200)]
    project_id: str | None = None
    region: dict[str, Any] | None = None
    revision_id: str | None = None
    severity: Literal["pass", "info", "flag", "error"] = "info"
    time_end_s: Annotated[float, Field(ge=0)] | None = None
    time_start_s: Annotated[float, Field(ge=0)] | None = None


class CreateAssetItemRequest(_Request):
    """Add a 2D image reference or 3D .glb model to an asset (optionally inside a subgroup)."""

    avoid_for: Annotated[str, Field(max_length=1000)] = ""
    camera_pin: CameraPinIn | None = None
    do_not_use: bool = False
    item_type: Literal["image", "model_3d"] = "image"
    label: Annotated[str, Field(min_length=1, max_length=200)]
    media_id: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    preview_media_id: str | None = None
    recipe: dict[str, Any] = Field(default_factory=dict)
    sort_order: int = 0
    subgroup_id: str | None = None
    use_for: Annotated[str, Field(max_length=1000)] = ""
    view: Annotated[str, Field(max_length=80)] = ""
    view_meta: dict[str, Any] = Field(default_factory=dict)


class CreateAssetLinkRequest(_Request):
    """Create a typed directed relationship between two assets or specific subgroups."""

    metadata: dict[str, Any] = Field(default_factory=dict)
    note: Annotated[str, Field(max_length=1000)] = ""
    relation: Literal[
        "located_in",
        "used_by",
        "held_by",
        "worn_by",
        "part_of",
        "performed_by",
        "styled_as",
        "variant_of",
        "related_to",
    ]
    source_asset_id: str
    source_subgroup_id: str | None = None
    target_asset_id: str
    target_subgroup_id: str | None = None


class CreateAssetRequest(_Request):
    """Create a reusable asset in the workspace."""

    artist_profile: dict[str, Any] | None = None
    cover_media_id: str | None = None
    dimensions: dict[str, Any] = Field(default_factory=dict)
    guidance: Annotated[str, Field(max_length=8000)] = ""
    history_log: list[dict[str, Any]] = Field(default_factory=list)
    kind: Literal[
        "artist", "character", "place", "prop", "vehicle", "animal", "style", "other"
    ]
    name: Annotated[str, Field(min_length=1, max_length=160)]
    slug: Annotated[str, Field(min_length=1, max_length=80)] | None = None
    subkind: Annotated[str, Field(max_length=64)] = ""
    summary: Annotated[str, Field(max_length=2000)] = ""
    tags: list[str] = Field(default_factory=list)


class CreateAudioClipRequest(_Request):
    """Place one independent audio clip on a project Timeline track."""

    color: Annotated[str, Field(max_length=32)] = ""
    duration_s: Annotated[float, Field(gt=0)] | None = None
    fade_in_s: Annotated[float, Field(ge=0)] = 0
    fade_out_s: Annotated[float, Field(ge=0)] = 0
    gain_db: Annotated[float, Field(ge=-60, le=24)] = 0
    group_label: Annotated[str, Field(max_length=160)] = ""
    label: Annotated[str, Field(max_length=160)] = ""
    line_id: Annotated[str, Field(max_length=64)] = ""
    locked: bool = False
    media_id: str | None = None
    muted: bool = False
    notes: Annotated[str, Field(max_length=2000)] = ""
    revision_id: str | None = None
    sort_order: int = 0
    source_offset_s: Annotated[float, Field(ge=0)] = 0
    speaker: Annotated[str, Field(max_length=120)] = ""
    start_s: Annotated[float, Field(ge=0)]
    text: Annotated[str, Field(max_length=4000)] = ""
    track: Annotated[str, Field(min_length=1, max_length=64)] = "voiceover"


class CreateFeedbackRequest(_Request):
    """Add owner feedback on a project, shot, revision, asset, or timeline range/region."""

    asset_id: str | None = None
    asset_item_id: str | None = None
    body_: Annotated[str, Field(min_length=1, max_length=4000)] = Field(alias="body")
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None
    project_id: str | None = None
    region: dict[str, Any] | None = None
    revision_id: str | None = None
    shot_id: str | None = None
    time_end_s: Annotated[float, Field(ge=0)] | None = None
    time_start_s: Annotated[float, Field(ge=0)] | None = None


class CreateProjectRequest(_Request):
    """Create a new project (music video, short film, movie, or custom)."""

    coming_soon: bool = False
    default_h3_preset: Literal["864p", "2k"] = "864p"
    default_video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    default_video_resolution: (
        Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None
    ) = None
    kind: Literal["music_video", "short_film", "movie", "custom"] = "music_video"
    language: Annotated[str, Field(max_length=16)] = "en"
    metadata: dict[str, Any] = Field(default_factory=dict)
    planned_release_date: date | None = None
    public_slug: Annotated[str, Field(max_length=200)] | None = None
    public_slug_aliases: Annotated[list[str], Field(max_length=200)] | None = None
    published_public: bool | None = None
    slug: Annotated[str, Field(min_length=1, max_length=80)] | None = None
    stages: list[str] | None = None
    status: Literal["idea", "in_progress", "ready", "completed", "discarded"] = (
        "in_progress"
    )
    summary: Annotated[str, Field(max_length=4000)] = ""
    tags: list[str] = Field(default_factory=list)
    title: Annotated[str, Field(min_length=1, max_length=200)]
    version_label: Annotated[str, Field(max_length=200)] = ""
    version_of_project_id: str | None = None


class CreateProjectVersionRequest(_Request):
    """Make a new version of a song from the project of the path (the source)."""

    carry: list[Literal["artists", "brief", "lyrics"]] = Field(default_factory=list)
    language: Annotated[str, Field(max_length=16)] | None = None
    planned_release_date: date | None = None
    slug: Annotated[str, Field(min_length=1, max_length=80)] | None = None
    status: Literal["idea", "in_progress"] = "in_progress"
    summary: Annotated[str, Field(max_length=4000)] = ""
    title: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    version_label: Annotated[str, Field(min_length=1, max_length=200)]


class CreateRevisionRequest(_Request):
    """Add a new revision to a project stage or shot."""

    cost: CostIn | None = None
    cost_usd: Annotated[float, Field(ge=0)] | None = None
    files: Annotated[list[RevisionFileIn], Field(max_length=64)] = Field(
        default_factory=list
    )
    idempotency_key: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    label: Annotated[str, Field(min_length=1, max_length=200)]
    media_id: str | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    recipe: dict[str, Any] = Field(default_factory=dict)
    revision_kind: Literal[
        "deliverable",
        "start_frame",
        "keyframe",
        "take",
        "draft_take",
        "board",
        "music_master",
        "audio_comparison",
        "reel",
        "script",
        "cover",
        "thumbnail",
    ] = "deliverable"
    secondary_media_id: str | None = None
    shot_id: str | None = None
    stage: Annotated[str, Field(min_length=1, max_length=64)]
    status: Literal["draft", "review"] = "review"
    text_content: str | None = None
    timing_version_id: str | None = None


class CreateRevisionResponse(_Model):
    """The new revision. `created` is false for a repeated idempotency key."""

    created: bool = True
    revision: RevisionOut


class CreateSiteRequest(_Request):
    """Create the website of the workspace, or of one of its assets."""

    asset_id: str | None = None
    name: Annotated[str, Field(max_length=80)]


class CreateSongDraftBatch(_Request):
    """Reserve a batch and its slots before making any paid call."""

    drafts: Annotated[list[SongDraftInput], Field(min_length=1, max_length=100)]
    key: Annotated[str, Field(pattern="^[a-zA-Z0-9_-]{1,100}$")]
    name: Annotated[str, Field(min_length=1, max_length=200)]


class CreateSubgroupRequest(_Request):
    """Create a hierarchical/faceted subgroup (state/variant) under an asset."""

    facets: dict[str, str] = Field(default_factory=dict)
    guidance: Annotated[str, Field(max_length=4000)] = ""
    name: Annotated[str, Field(min_length=1, max_length=160)]
    parent_subgroup_id: str | None = None
    slug: str | None = None
    sort_order: int = 0
    summary: Annotated[str, Field(max_length=2000)] = ""


class CutEditOut(_Model):
    """The source of a shot in a render."""

    final: bool
    problem: str | None
    revision_id: str | None
    source: Literal["take", "still", "placeholder"]
    status: Literal["draft", "review", "approved", "rejected"] | None


class CutProjectOut(_Model):
    """The project fields that a cut uses."""

    default_h3_preset: Literal["864p", "2k"]
    default_video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    )
    default_video_resolution: (
        Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None
    )
    id: str
    kind: str
    metadata: dict[str, Any]
    slug: str
    title: str


class CutResponse(_Model):
    """The cut read: shots with their takes, then the sections that `include` names.

    A section that the call does not name is not in the answer.
    """

    audio_clips: list[AudioClipOut] | None = None
    audio_ducking: dict[str, Any] | None
    audio_master: MediaOut | None
    audio_master_media_id: str | None
    current_revisions: list[RevisionItemOut] | None = None
    fps: int
    look: dict[str, Any] | None
    project: CutProjectOut
    project_id: str
    proxy_revision_id: str | None
    revisions: list[RevisionItemOut] | None = None
    revisions_next_cursor: str | None = None
    shots: list[CutShotOut]
    timing: ProjectTimingOut | None = None
    timing_summary: TimingSummaryOut | None


class CutShotOut(_Model):
    """One shot of the cut, in time order."""

    beat_label: str
    code: str
    edit: CutEditOut
    effects: dict[str, Any]
    end_s: float
    id: str
    overlap_end_s: float = 0
    overlap_start_s: float = 0
    reel_camera: list[dict[str, Any]]
    row_version: int
    sort_order: int
    start_s: float
    take: CutTakeOut | None = None
    title: str
    video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    video_resolution: Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None = None


class CutTakeOut(_Model):
    """The revision that the cut shows for a shot."""

    id: str
    label: str
    media_id: str | None
    revision_kind: str
    selected: bool
    status: Literal["draft", "review", "approved", "rejected"]
    version_number: int


class DailyWindow(_Model):
    """Allow new work between these UTC hours, including windows across midnight."""

    end: int
    start: int


class DecisionEventOut(_Model):
    """One owner decision or feedback event."""

    action: str
    actor_name: str | None
    actor_token_name: str | None
    actor_user_id: str | None
    actor_via: Literal["user", "token"]
    approval_id: str | None
    asset_id: str | None
    asset_item_id: str | None
    created_at: datetime
    cursor: str
    feedback_id: str | None
    feedback_status: Literal["open", "resolved"] | None
    kind: Literal[
        "revision",
        "asset_item",
        "feedback",
        "gpu_approval",
        "gpu_task",
        "gpu_run",
        "timing",
        "release",
        "workspace",
    ]
    notes: str
    project_id: str | None
    project_title: str | None
    revision_id: str | None
    revision_label: str | None
    revision_stage: str | None
    revision_status: Literal["draft", "review", "approved", "rejected"] | None
    revision_version: int | None
    run_id: str | None = None
    selected: bool
    seq: int
    shot_code: str | None
    shot_id: str | None
    task_id: str | None


class DecisionFeedResponse(_Model):
    """Events after the cursor, oldest first. Pass `next_cursor` next time."""

    has_more: bool
    items: list[DecisionEventOut]
    next_cursor: str


class DeleteAudioClipResponse(_Model):
    """One removed audio clip."""

    audio_clip_id: str
    deleted: bool


class DemucsOptions(_Request):
    """`vocals` gives the vocals and the rest. `drums` gives the drums."""

    stems: Literal["vocals", "drums"] = "vocals"


class DerivedPhaseSpec(_Model):
    """The rule that gives an effective phase."""

    name: str
    summary: str


class DistributionOut(_Model):
    """The distribution fields (a record of the store release)."""

    album_url: str | None = None
    distributor: str
    isrc: str | None = None
    live_on: date | None = None
    notes: str
    store_links: list[StoreLinkOut]
    store_release_date: date | None = None
    submitted_on: date | None = None
    upc: str | None = None


class DistributionRequest(_Request):
    """Change the distribution fields (a record of the store release; Scenes sends nothing)."""

    album_url: Annotated[str, Field(min_length=12, max_length=2048)] | None = None
    distributor: Annotated[str, Field(max_length=80)] | None = None
    isrc: Annotated[str, Field(max_length=20)] | None = None
    live_on: date | None = None
    notes: Annotated[str, Field(max_length=4000)] | None = None
    store_links: Annotated[list[StoreLink], Field(max_length=30)] | None = None
    store_release_date: date | None = None
    submitted_on: date | None = None
    upc: Annotated[str, Field(max_length=20)] | None = None


class DnsRecordOut(_Model):
    """A DNS record that the owner of the domain creates."""

    name: str
    type: str
    value: str


class DraftModeOut(_Model):
    """What a draft of a task is. `full_label` is the size of the full version."""

    credits_per_second: float | None = None
    full_label: str
    kind: Literal["native", "similar"]
    label: str
    summary: str
    work: float | None = None


class DraftSourceOut(_Model):
    """The approved draft of a full version.

    With kind `native`, `account` of `provider` finishes `job_id` before
    `expires_at`. After that date the task is a new generation.
    """

    account: str | None = None
    expires_at: datetime | None = None
    job_id: str | None = None
    kind: Literal["native", "similar"]
    label: str
    provider: str | None = None
    revision_id: str
    task_id: str
    version: int


class DraftTakeOut(_Model):
    """The draft facts of a `draft_take` revision and its full version."""

    expires_at: datetime | None = None
    full_label: str
    full_task: FullVersionOut | None = None
    kind: Literal["native", "similar"]
    label: str
    resolution: str | None = None
    resolution_options: list[str] | None = None
    summary: str
    task_id: str


class EnqueueGpuTaskRequest(_Request):
    """Add a generation task. `payload` is a `scenes.generation-task/v1` document."""

    draft: bool = False
    idempotency_key: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    initial_state: Literal["queued", "paused"] = "queued"
    label: Annotated[str, Field(min_length=1, max_length=200)]
    max_attempts: Annotated[int, Field(ge=1, le=10)] = 3
    model: Annotated[str, Field(max_length=80)] | None = None
    payload: GenerationTaskPayload
    priority: Annotated[int, Field(ge=-1000, le=1000)] = 0
    project_id: str
    shot_code: Annotated[str, Field(max_length=32)] = ""
    shot_id: str | None = None


class EnqueueResponse(_Model):
    """The queued task. `created` is false when Scenes returns an existing task."""

    created: bool
    task: GpuTaskOut


class ExportedAssets(_Model):
    """The assets of the workspace. A row with `deleted_at` is deleted."""

    artist_accounts: list[ExportedRow]
    assembly_media: list[ExportedRow]
    assembly_versions: list[ExportedRow]
    assets: list[ExportedRow]
    items: list[ExportedRow]
    links: list[ExportedRow]
    model_proxies: list[ExportedRow]
    shared_with_workspace: list[ExportedRow]
    shares: list[ExportedRow]
    subgroups: list[ExportedRow]


class ExportedGeneration(_Model):
    """The generation queue, its servers and all costs."""

    accounts: list[ExportedRow] | None
    approvals: list[ExportedRow]
    balances: list[ExportedRow]
    compute_jobs: list[ExportedRow]
    costs: list[ExportedRow]
    earlier_runs: list[ExportedRow]
    instances: list[ExportedRow]
    machines: list[ExportedRow]
    run_metrics: list[ExportedRow]
    runs: list[ExportedRow]
    task_inputs: list[ExportedRow]
    tasks: list[ExportedRow]


class ExportedInvitation(_Model):
    """An invitation, without its link."""

    accepted_at: datetime | None
    created_at: datetime
    email: str
    expires_at: datetime
    id: str
    role: Literal["reader", "writer", "admin"]


class ExportedMedia(_Model):
    """A stored file of the workspace."""

    content_type: str
    created_at: datetime
    download_path: str
    filename: str
    id: str
    media_role: str
    optional: bool
    protected: bool
    sha256: str
    size_bytes: int


class ExportedMember(_Model):
    """A member of the workspace."""

    created_at: datetime
    email: str | None
    id: str
    name: str
    role: Literal["reader", "writer", "admin"]


class ExportedProjects(_Model):
    """The projects and all that belongs to them. The rows name each other by ID."""

    agent_remarks: list[ExportedRow]
    asset_links: list[ExportedRow]
    audio_clips: list[ExportedRow]
    decisions: list[ExportedRow]
    feedback: list[ExportedRow]
    feedback_replies: list[ExportedRow]
    projects: list[ExportedRow]
    public_slug_aliases: list[ExportedRow]
    publication_metric_snapshots: list[ExportedRow]
    publications: list[ExportedRow]
    recipe_inputs: list[ExportedRow]
    release_slots: list[ExportedRow]
    releases: list[ExportedRow]
    revision_files: list[ExportedRow]
    revisions: list[ExportedRow]
    shots: list[ExportedRow]
    timing_versions: list[ExportedRow]
    timings: list[ExportedRow]


class ExportedRow(_Model):
    """One row of a table, with the exported columns."""


class ExportedSiteVersion(_Model):
    """One upload of a website."""

    archive_download_path: str | None
    id: str
    number: int
    site_id: str


class ExportedSites(_Model):
    """The websites of the workspace and of its artists."""

    domains: list[ExportedRow]
    names: list[ExportedRow]
    releases: list[ExportedRow]
    sites: list[ExportedRow]
    versions: list[ExportedSiteVersion]


class ExportedSongDrafts(_Model):
    """The song drafts in batches, with their takes."""

    batches: list[ExportedRow]
    clips: list[ExportedRow]
    drafts: list[ExportedRow]


class ExportedWorkspace(_Model):
    """The settings of the workspace, without credentials."""

    avatar: dict[str, Any] | None
    avatar_download_path: str | None
    created_at: datetime
    id: str
    name: str
    slug: str


class FeedbackListResponse(_Model):
    """One page of feedback, newest first. Pass `next_cursor` as `cursor`."""

    items: list[FeedbackOut]
    next_cursor: str | None = None


class FeedbackOut(_Model):
    """One feedback item."""

    allowed_transitions: list[str] | None = None
    asset_id: str | None
    asset_item_id: str | None
    author_label: str
    author_via: str
    body_: str = Field(alias="body")
    created_at: datetime
    effective_phase: Literal["open", "resolved"] | None = None
    id: str
    project_id: str | None
    region: dict[str, Any] | None
    replies: list[FeedbackReplyOut] = []
    resolution_note: str
    resolved_at: datetime | None
    resolved_by_revision_id: str | None
    revision_id: str | None
    shot_code: str | None = None
    shot_id: str | None
    status: Literal["open", "resolved"]
    time_end_s: float | None
    time_start_s: float | None


class FeedbackReplyOut(_Model):
    """One reply to a feedback item."""

    author_label: str
    author_token_name: str | None
    author_via: str
    body_: str = Field(alias="body")
    created_at: datetime
    feedback_id: str
    id: str


class FeedbackReplyResponse(_Model):
    """One reply."""

    reply: FeedbackReplyOut


class FeedbackResponse(_Model):
    """One feedback item."""

    feedback: FeedbackOut


class FullVersionOut(_Model):
    """The task that makes the full version of a draft."""

    id: str
    label: str
    revision_id: str | None
    state: Literal[
        "queued",
        "paused",
        "claimed",
        "running",
        "cancel_requested",
        "unconfirmed",
        "completed",
        "failed",
        "cancelled",
    ]


class GenerationTaskPayload(_Model):
    """A `scenes.generation-task/v1` document.

    Fields that this model does not name (clock, seconds, frames, fps, size,
    preset, seed, language, pictures, videos, guide, and others) stay as sent.
    `providers` limits the providers that may run the task (gpugen).
    """

    backend: Literal["h3", "higgsfield", "veo", "blender", "image", "browser"]
    browser: BrowserRender | None = None
    files: Annotated[dict[str, TaskFile], Field(max_length=72)]
    h3: H3Section | None = None
    higgsfield: dict[str, Any] | None = None
    image: ImageSettings | None = None
    input_media_ids: Annotated[list[str], Field(max_length=80)] = Field(
        default_factory=list
    )
    input_revision_ids: Annotated[list[str], Field(max_length=80)] = Field(
        default_factory=list
    )
    model: Annotated[str, Field(min_length=1, max_length=80)]
    package_sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]
    prompt: Annotated[str, Field(min_length=1, max_length=60000)]
    providers: (
        Annotated[
            list[
                Literal[
                    "vast",
                    "hyperai",
                    "colab",
                    "cloudrun",
                    "higgsfield",
                    "veo",
                    "simulated",
                ]
            ],
            Field(min_length=1, max_length=7),
        ]
        | None
    ) = None
    render: BlenderRender | None = None
    review: TaskReview | TaskReviewOverride | None = None
    schema_: Literal["scenes.generation-task/v1", "studio.generation-task/v1"] = Field(
        alias="schema"
    )
    veo: dict[str, Any] | None = None


class GpuApprovalDetailResponse(_Model):
    """One approval with the runs and tasks that went through it."""

    approval: GpuApprovalOut
    runs: list[GpuRunOut] | None = None
    tasks: list[GpuTaskOut] | None = None


class GpuApprovalListResponse(_Model):
    """Approvals, newest first."""

    items: list[GpuApprovalOut]
    next_cursor: str | None = None


class GpuApprovalOut(_Model):
    """One owner approval: what may start, until when, and which shots it takes."""

    allowed_transitions: list[str]
    candidate_servers: int
    capability_tags: list[str]
    completed_task_count: int = 0
    created_at: datetime
    credit_unit: str | None = None
    dropped_cost_estimate_usd: float | None
    dropped_run_count: int = 0
    effective_phase: Literal[
        "open", "selected", "draining", "expired", "ended", "revoked"
    ]
    ends_at: datetime
    failed_run_count: int = 0
    failed_task_count: int = 0
    granted_by_name: str | None
    granted_token_name: str | None
    id: str
    kept_servers: int
    launch: GpuLaunchOut | None
    live_servers: int
    note: str = ""
    provider: Literal[
        "vast", "hyperai", "colab", "cloudrun", "higgsfield", "veo", "simulated"
    ]
    run_count: int = 0
    state: Literal["open", "selected", "draining", "ended", "revoked"]
    take_count: int = 0
    target: (
        VastTarget
        | HyperaiTarget
        | ColabTarget
        | CloudrunTarget
        | HiggsfieldTarget
        | VeoTarget
        | SimulatedTarget
    )
    task_count: int = 0
    total_cost_usd: float | None = None
    total_credits_used: float | None = None
    total_run_seconds: float | None = None


class GpuApprovalResponse(_Model):
    """One approval."""

    approval: GpuApprovalOut


class GpuInstanceOut(_Model):
    """One provider instance or session, with its last worker telemetry."""

    alerted_at: datetime | None
    current_project_id: str | None
    current_shot_code: str
    current_task_id: str | None
    ended_at: datetime | None
    gpu_count: int
    gpu_model: str
    hourly_usd: float | None
    id: str
    last_heartbeat_at: datetime
    message: str
    metadata: dict[str, Any]
    preview_media_id: str | None
    preview_url: str | None = None
    progress: float
    project_slug: str | None = None
    project_title: str | None = None
    provider: str
    run_id: str | None
    started_at: datetime
    state: Literal[
        "queued", "starting", "running", "draining", "stopped", "failed", "unknown"
    ]


class GpuLaunchOut(_Model):
    """The last launch report of the executor. It gives no permission."""

    message: str
    next_retry_at: datetime | None
    phase: Literal[
        "waiting", "staging", "planning", "starting", "running", "backoff", "error"
    ]
    retry_count: int
    updated_at: datetime


class GpuRunDetailResponse(_Model):
    """One run with its tasks and instances."""

    instances: list[GpuInstanceOut]
    run: GpuRunOut
    tasks: list[GpuTaskOut]


class GpuRunListResponse(_Model):
    """Runs, newest first."""

    items: list[GpuRunOut]
    next_cursor: str | None = None


class GpuRunOut(_Model):
    """One paid run or hosted job batch."""

    allowed_transitions: list[str] | None = None
    approval_id: str | None
    backend: str
    capability_tags: list[str] | None = None
    close_reason: str
    cost_basis: str | None
    cost_billed_usd: float | None
    cost_computed_usd: float | None
    cost_so_far_usd: float | None = None
    created_at: datetime
    created_by: str
    credit_unit: str | None = None
    credits_so_far: float | None = None
    credits_used: float | None
    deadline_at: datetime | None
    dropped_at: datetime | None = None
    effective_phase: (
        Literal[
            "creating", "create_uncertain", "running", "closing", "closed", "failed"
        ]
        | None
    ) = None
    ended_at: datetime | None
    estimated_cost_usd: float | None = None
    gpu_count: int
    gpu_model: str
    host_id: int | None = None
    hourly_credits: float | None = None
    hourly_usd: float | None
    id: str
    idle_close_s: int | None
    kept_at: datetime | None = None
    label: str
    machine_id: int | None = None
    offer_id: str
    paid: bool
    provider: str
    provider_instance_id: str
    race_id: str | None = None
    race_reason: (
        Literal["lost", "startup_failed", "timed_out", "cancelled", "replaced"] | None
    ) = None
    race_role: Literal["candidate", "kept", "dropped"] | None = None
    ready_at: datetime | None = None
    runtime: dict[str, Any]
    started_at: datetime | None
    state: Literal[
        "creating", "create_uncertain", "running", "closing", "closed", "failed"
    ]
    stop_replace: bool = False
    stop_requested_at: datetime | None = None
    take_count: int = 0
    updated_at: datetime
    workspace_id: str


class GpuRunResponse(_Model):
    """One run. `created` is false when the run already existed."""

    created: bool = False
    run: GpuRunOut


class GpuStatusResponse(_Model):
    """The GPU page and the sidebar monitor."""

    approvals: list[GpuApprovalOut]
    balances: list[ProviderBalanceOut]
    instances: list[GpuInstanceOut]
    next_task_offset: int | None = None
    private_machines: list[PrivateMachineOut] | None = None
    runs: list[GpuRunOut]
    task_total: int = 0
    tasks: list[GpuTaskOut]


class GpuTaskListResponse(_Model):
    """Generation tasks."""

    items: list[GpuTaskOut]


class GpuTaskOut(_Model):
    """One generation task."""

    allowed_transitions: list[str] | None = None
    asset_item_id: str | None = None
    assigned_approval_id: str | None = None
    assigned_machine_id: str | None = None
    attempts: int
    backend: Literal["h3", "higgsfield", "veo", "blender", "image", "browser"]
    cancel_requested_at: datetime | None
    claim_owner: str | None
    claimed_approval_id: str | None = None
    claimed_at: datetime | None
    cost_basis: str | None
    cost_credits: float | None
    cost_usd: float | None
    created_at: datetime
    created_by: str
    draft: bool = False
    draft_blocker: str | None = None
    draft_mode: DraftModeOut | None = None
    draft_source: DraftSourceOut | None = None
    effective_phase: (
        Literal[
            "shared_waiting",
            "pinned",
            "paused",
            "claimed",
            "releasing",
            "running",
            "cancelling",
            "unconfirmed",
            "completed",
            "failed_usable",
            "failed",
            "cancelled",
        ]
        | None
    ) = None
    error: str
    error_detail: dict[str, Any] | None
    finished_at: datetime | None
    frames_done: int | None = None
    h3_preset: str | None = None
    h3_preset_override: Literal["864p", "2k"] | None = None
    higgsfield_model: str | None = None
    id: str
    idempotency_key: str | None
    import_key: str | None
    instance_id: str | None
    label: str
    lease_id: str | None
    lease_until: datetime | None
    live_preview_has_audio: bool = False
    live_preview_pass: int | None = None
    live_preview_updated_at: datetime | None = None
    live_preview_url: str | None = None
    max_attempts: int
    model: str
    payload: dict[str, Any]
    priority: int
    private_machine_id: str | None = None
    progress: float
    project_id: str
    project_slug: str | None = None
    project_title: str | None = None
    provider_override: list[str] | None = None
    queue_rank: float
    rebuild_reason: str | None = None
    release_requested_at: datetime | None = None
    requeued_as_task_id: str | None = None
    required_tags: list[str] | None = None
    resolution: str | None = None
    resolution_options: list[str] | None = None
    revision_id: str | None
    run_id: str | None
    shot_code: str
    shot_draft: ShotDraftOut | None = None
    shot_id: str | None
    started_at: datetime | None
    state: Literal[
        "queued",
        "paused",
        "claimed",
        "running",
        "cancel_requested",
        "unconfirmed",
        "completed",
        "failed",
        "cancelled",
    ]
    task_seconds: float | None
    updated_at: datetime
    worker_frames: bool = False
    workspace_id: str


class GpuTaskResponse(_Model):
    """One generation task."""

    task: GpuTaskOut


class GrantApprovalRequest(_Request):
    """Permit paid work on one provider target until an end time.

    A cancelled or failed shot in `task_ids` is requeued in the same
    transaction. There is no total-cost limit.
    """

    ends_at: datetime
    idempotency_key: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    mode: Literal["open", "selected"] = "open"
    note: Annotated[str, Field(max_length=2000)] = ""
    target: (
        VastTarget
        | HyperaiTarget
        | ColabTarget
        | CloudrunTarget
        | HiggsfieldTarget
        | VeoTarget
        | SimulatedTarget
    )
    task_ids: Annotated[list[str], Field(max_length=200)] = Field(default_factory=list)


class H3Clip(_Request):
    """A video that guides the take from one frame."""

    frame: Annotated[int, Field(ge=0, lt=362)]
    video: Annotated[str, Field(min_length=1, max_length=240)]


class H3Keyframe(_Request):
    """A picture that the take reaches at one frame. It is also in `references`."""

    frame: Annotated[int, Field(ge=1, lt=362)]
    image: Annotated[str, Field(min_length=1, max_length=240)]


class H3Section(_Request):
    """The inputs of one MiniMax H3 take. A hosted copy of a shot can have more.

    Send one soundtrack: `audio`, or `vocal_guide` with two voices in
    `ref_audios`, or `control_audio` with `control_kind`. Leave out unused fields.
    """

    audio: Annotated[str, Field(min_length=1, max_length=240)] | None = None
    control_audio: Annotated[str, Field(min_length=1, max_length=240)] | None = None
    control_kind: Literal["depth", "canny"] | None = None
    end_frame: Annotated[str, Field(min_length=1, max_length=240)] | None = None
    guide_clips: Annotated[list[H3Clip], Field(max_length=32)] = Field(
        default_factory=list
    )
    keyframes: Annotated[list[H3Keyframe], Field(max_length=32)] = Field(
        default_factory=list
    )
    preset: Literal["576p-draft", "864p", "864p-40", "2k"] | None = None
    prompt: Annotated[str, Field(min_length=1, max_length=60000)] | None = None
    ref_audios: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=240)]], Field(max_length=3)
    ] = Field(default_factory=list)
    ref_videos: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=240)]], Field(max_length=32)
    ] = Field(default_factory=list)
    references: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=240)]], Field(max_length=32)
    ] = Field(default_factory=list)
    seconds: int | float | None = None
    seed: Annotated[int, Field(ge=0, lt=18446744073709551616)] | None = None
    start_frame: Annotated[str, Field(min_length=1, max_length=240)] | None = None
    vocal_guide: Annotated[str, Field(min_length=1, max_length=240)] | None = None


class ImageSettings(_Request):
    """The output of an image model and its destination. It waits for a review."""

    asset_id: Annotated[str, Field(max_length=64)] | None = None
    asset_item_id: Annotated[str, Field(max_length=64)] | None = None
    destination: Literal["start_frame", "keyframe", "asset"] = "start_frame"
    height: Annotated[int, Field(ge=512, le=4096)]
    references: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=240)]], Field(max_length=9)
    ] = Field(default_factory=list)
    seed: Annotated[int, Field(ge=0, le=9007199254740991)]
    width: Annotated[int, Field(ge=512, le=4096)]


class InitUploadRequest(_Request):
    """Start a chunked or single-PUT large media upload."""

    content_type: str | None = None
    filename: Annotated[str, Field(min_length=1, max_length=255)]
    media_role: Literal[
        "general", "music", "audio", "video", "image", "model_3d", "document"
    ] = "general"
    total_bytes: Annotated[int, Field(ge=1, le=5368709120)] | None = None


class JobListResponse(_Model):
    """A page of jobs, newest first."""

    items: list[JobOut]
    next_cursor: str | None


class JobOut(_Model):
    """One durable job (Popster publication, media derivatives, audio preview)."""

    allowed_transitions: list[str] | None = None
    attempts: int
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    effective_phase: (
        Literal["queued", "running", "done", "failed", "cancelled"] | None
    ) = None
    finished_at: datetime | None = None
    id: str
    kind: str
    last_error: str = ""
    max_attempts: int
    media_id: str | None = None
    payload: dict[str, Any] = {}
    project_id: str | None = None
    result: dict[str, Any] | None = None
    revision_id: str | None = None
    run_after: datetime | None = None
    state: Literal["queued", "running", "done", "failed", "cancelled"]
    updated_at: datetime
    worker: JobWorkerOut | None = None


class JobResponse(_Model):
    """One job."""

    job: JobOut


class JobWorkerOut(_Model):
    """The worker that a durable job waits for."""

    progress: float | None = None
    since: datetime
    state: Literal["waiting", "running"]


class KimodoOptions(_Request):
    """3D human motion (`Kimodo-SOMA-RP-v1.2`) on a private NVIDIA GPU."""

    bvh: bool = False
    diffusion_steps: Annotated[int, Field(ge=10, le=250)] = 100
    duration: Annotated[str, Field(min_length=1, max_length=64)] = "5.0"
    model: Literal["soma-rp-v1.2"] = "soma-rp-v1.2"
    postprocess: bool = True
    prompt: Annotated[str, Field(min_length=1, max_length=2000)]
    seed: Annotated[int, Field(ge=0, le=2147483647)] | None = None


class LatestDockerBuild(_Model):
    """The newest published Docker worker image."""

    published_at: datetime
    revision: str


class LinkedAssetItemOut(_Model):
    """An item of a linked asset."""

    asset_id: str
    decision_notes: str
    do_not_use: bool
    feedback: list[FeedbackOut]
    id: str
    item_type: str
    label: str
    media: MediaOut | None
    metadata: dict[str, Any]
    preview_media: MediaOut | None
    status: Literal["review", "approved", "rejected"]
    subgroup_id: str | None
    superseded: bool
    use_for: str
    view: str
    view_meta: dict[str, Any]


class LinkedAssetOut(_Model):
    """An asset that a project or one of its shots uses."""

    aliases: list[str]
    cover_url: str | None
    id: str
    kind: str
    name: str
    slug: str


class LinkedVideoSummaryOut(_Model):
    """Summary of the video revision linked to a release text revision."""

    decision_notes: str
    feedback: list[FeedbackOut] = []
    id: str
    label: str
    media: MediaOut | None = None
    revision_kind: str
    row_version: int
    selected: bool
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    version_number: int


class MacSupport(_Model):
    """App information and the latest update check for this pairing."""

    blender: str | None
    build: int
    reported_at: datetime
    requested_at: datetime | None
    update_state: (
        Literal["queued", "checking", "ready", "current", "failed", "installed"] | None
    )


class MachineCatalog(_Model):
    """The state machines of Scenes, in group order."""

    machines: list[MachineCatalogEntry]


class MachineCatalogEntry(_Model):
    """The public description of one state machine."""

    derived_phases: list[DerivedPhaseSpec]
    group: int
    name: str
    states: list[StateSpec]
    transitions: list[TransitionSpec]


class MadeWithOut(_Model):
    """A live revision of the project whose recipe names the item media."""

    label: str
    revision_id: str
    revision_kind: str
    shot_code: str | None = None
    shot_id: str | None = None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    version_number: int


class MatteDepthOptions(_Request):
    """Subject matte and depth map of each frame."""

    feather: Annotated[float, Field(ge=0, le=32)] = 0
    frames: Annotated[int, Field(ge=1, le=10000)] | None = None
    grow: Annotated[int, Field(ge=-32, le=32)] = 0
    min_part: Annotated[float, Field(ge=0, lt=1)] = 0.05
    only: Literal["matte", "depth"] | None = None
    sheet: Annotated[int, Field(ge=1, le=24)] = 8
    smooth: Annotated[int, Field(ge=0, le=30)] = 2
    start: Annotated[float, Field(ge=0, le=86400)] = 0
    stride: Annotated[int, Field(ge=1, le=30)] = 1


class MeResponse(_Model):
    """Who calls, and what the caller may do in the active workspace."""

    agent_setup: Literal["open", "dismissed", "connected"] = "connected"
    can_read_sources: bool = True
    capabilities: list[
        Literal[
            "read",
            "produce",
            "decide",
            "publish",
            "delete",
            "cleanup",
            "approve_gpu",
            "administer",
        ]
    ]
    capability_roles: dict[str, Literal["reader", "writer", "admin"]]
    inspection_workspace: WorkspaceSummaryOut | None = None
    platform_admin: bool = False
    restricted: bool = False
    role: Literal["reader", "writer", "admin"]
    setting_roles: list[Literal["reader", "writer", "admin"]]
    token_roles: list[Literal["reader", "writer", "admin"]]
    user: MeUserOut
    workspace_id: str
    workspaces: list[WorkspaceSummaryOut]


class MeUserOut(_Model):
    """The signed-in user."""

    avatar_url: str | None = None
    created_at: datetime
    email: str | None
    id: str
    inbox_emails: bool | None = None
    name: str
    report_emails: bool = True


class MediaFrameOut(_Model):
    """One filmstrip frame of a video."""

    fraction: float
    position: int
    time_s: float
    url: str


class MediaFramesResponse(_Model):
    """The filmstrip of a video and the URL of its last frame."""

    duration_s: float | None = None
    frames: list[MediaFrameOut]
    last_frame_url: str
    media_id: str


class MediaListOut(_Model):
    """Media rows of the workspace."""

    items: list[MediaOut]


class MediaOut(_Model):
    """A stored file."""

    content_type: str
    created_at: datetime
    duration_s: float | None = None
    filename: str
    height: int | None = None
    id: str
    media_role: str
    sha256: str
    size_bytes: int
    thumbnail_url: str | None = None
    url: str
    width: int | None = None


class MetricsAtOut(_Model):
    """The metrics of one snapshot."""

    captured_at: datetime
    metrics: dict[str, float]


class MoveAssetImageRequest(_Request):
    """Move an image to an asset or to one of its subgroups."""

    asset_id: str
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    subgroup_id: str | None = None


class MoveGpuTasksRequest(_Request):
    """Move queued tasks, in the given order, to one place in the claim order.

    Send one of `before_task_id`, `after_task_id` (a queued or paused anchor),
    or `position` (`top` or `bottom` of the queue). Send
    `assigned_approval_id` to pin the tasks to one active approval (or `null`
    to return them to the shared waiting queue). An explicit assignment to
    Higgsfield routes a compatible package to its hosted model.
    """

    after_task_id: str | None = None
    assigned_approval_id: str | None = None
    before_task_id: str | None = None
    position: Literal["top", "bottom"] | None = None
    task_ids: Annotated[list[str], Field(min_length=1, max_length=200)]


class MusicMasterResponse(_Model):
    """The comparison of the selected song take, or the job that makes it."""

    comparison_id: str | None = None
    job: JobOut | None = None


class NetworkOverride(_Request):
    """Title, text, or tags for one network (`youtube`) or one channel ID."""

    tags: Annotated[list[str], Field(max_length=50)] | None = None
    text: Annotated[str, Field(max_length=65000)] | None = None
    title: Annotated[str, Field(max_length=500)] | None = None


class OverviewAssetOut(_Model):
    """A linked asset and the number of shots that bind it."""

    id: str
    kind: str
    name: str
    project_wide: bool
    shot_count: int


class OverviewFeedbackOut(_Model):
    """An open feedback item. A long `body` ends with an ellipsis."""

    author_via: str
    body_: str = Field(alias="body")
    created_at: datetime
    id: str
    reply_count: int
    revision_id: str | None
    shot_code: str | None
    time_start_s: float | None


class OverviewRevisionOut(_Model):
    """A revision by its ID and state. `read_revision` gives the rest."""

    id: str
    kind: str
    label: str
    selected: bool
    shot_code: str | None = None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    version: int


class OverviewShotOut(_Model):
    """One shot with the state of its shown take and of its start frame."""

    code: str
    end_s: float
    frame_id: str | None
    frame_status: Literal["draft", "review", "approved", "rejected"] | None
    id: str
    start_s: float
    take_id: str | None
    take_status: Literal["draft", "review", "approved", "rejected"] | None
    title: str


class OverviewStageOut(_Model):
    """The revisions of one stage: counts by status, and the current ones.

    `current` has the newest selected or approved revisions that belong to no
    shot, at most five.
    """

    counts: dict[str, int]
    current: list[OverviewRevisionOut]
    stage: str


class PackageSources(_Request):
    """The approved sources of the package. Scenes adds their hashes."""

    audio_media_id: Annotated[str, Field(max_length=64)] | None = None
    lyrics_revision_id: Annotated[str, Field(max_length=64)] | None = None
    lyrics_sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")] | None = None
    timing_version_id: Annotated[str, Field(max_length=64)] | None = None
    video_revision_id: Annotated[str, Field(max_length=64)] | None = None


class PendingItemOut(_Model):
    """One asset item awaiting owner approval (cannot be used until approved)."""

    id: str
    item_type: str
    label: str
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    view: str | None = None


class PerformanceResponse(_Model):
    """The audience results of published posts."""

    generated_at: datetime
    projects: list[ProjectPerformanceOut]


class PinRevisionCameraRequest(_Request):
    """Pin a shot frame to a camera of a 3D model, or remove the pin with null."""

    camera_pin: CameraPinIn | None
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None


class PlanReleaseRequest(_Request):
    """Plan the publications of a release from day 0.

    Without `release_date`, day 0 is the planned release date of the
    project. Without `reel_revision_ids`, the Reels are the approved Reels
    of the project in the order of their start in the master.

    `schedule` (the `publish` capability) also schedules the posts in
    Popster: each planned slot that passes the readiness check goes to
    Popster at its slot time, and each slot that Popster has but did not
    send moves to its new time. Without it, Scenes only writes the plan.
    """

    reel_revision_ids: (
        Annotated[
            list[Annotated[str, Field(min_length=1, max_length=64)]],
            Field(max_length=60),
        ]
        | None
    ) = None
    release_date: date | None = None
    schedule: bool = False


class PlanReleaseResponse(_Model):
    """The release plan, and with a schedule request, the result of each slot."""

    project_id: str
    release_date: date | None = None
    release_time: str
    release_time_end: str | None = None
    schedule: list[SlotScheduleOut] | None = None
    slots: list[ReleaseSlotOut]
    timezone: str


class PopsterChannelListResponse(_Model):
    """The channels of the connected Popster workspace."""

    items: list[PopsterChannelOut]


class PopsterChannelOut(_Model):
    """One channel of the connected Popster workspace."""

    account_name: str | None = None
    capabilities: dict[str, Any] | None = None
    handle: str | None = None
    id: str
    name: str = ""
    network: str
    options_schema: dict[str, Any] | None = None
    publish_enabled: bool = True
    status: str | None = None
    tags: list[str] = []


class PreviewSiteRequest(_Request):
    """Open a version before it is live."""

    version_id: str | None = None


class PrimaryAddressRequest(_Request):
    """Choose the main address."""

    domain_id: str | None = None


class PrivateDeviceOut(_Model):
    """A GPU or the CPU of a private machine, with the jobs that it runs."""

    cores: int | None = None
    features: list[str]
    id: str
    jobs: list[PrivateJobOut]
    kind: Literal["gpu", "cpu"]
    model: str | None = None
    vendor: str | None = None
    vram_mib: int | None = None


class PrivateJobOut(_Model):
    """The running job of a private machine."""

    attempt: int
    context: PrivateWorkerContext | None = None
    end: int | None
    frame: int | None
    kind: Literal[
        "blender",
        "browser",
        "transcode",
        "scenes-playback",
        "scenes-social",
        "scenes-vocals",
        "vocals",
        "stems",
        "demucs",
        "stem_fission",
        "transcribe",
        "align",
        "matte_depth",
        "kimodo",
        "simplify",
        "assemble",
    ]
    progress: float | None
    public: bool = False
    started_at: datetime


class PrivateMachineOut(_Model):
    """A private machine. Its load is under `private:ID` in the instance metrics."""

    devices: list[PrivateDeviceOut]
    drained: bool
    id: str
    last_seen_at: datetime | None
    local_pause: Literal["battery", "manual"] | None = None
    machine_id: str
    online: bool
    update_required: bool = False


class PrivateWorkerContext(_Model):
    """What a job of a private machine works on."""

    project_id: str
    project_title: str
    revision_id: str | None = None
    revision_label: str | None = None
    revision_stage: str | None = None
    shot_code: str | None
    shot_id: str | None
    thumbnail_url: str | None = None


class ProductIssue(_Model):
    """Maintainer-authored information about a shared issue."""

    component: str
    created_at: datetime
    github_number: int | None
    github_state: Literal["open", "closed"] | None = None
    id: str
    kind: Literal["bug", "feature", "improvement", "question"]
    priority: Literal["low", "normal", "high", "critical"]
    release_version: str
    status: Literal[
        "new", "reviewing", "planned", "in_progress", "fixed", "answered", "declined"
    ]
    summary: str
    title: str
    updated_at: datetime
    workaround: str


class ProductReport(_Model):
    """One private report, with public issue details only after publication.

    `history` starts with the status of the new report. `unread` tells that the
    team has news that the member did not open. `outcome` is the answer of the
    member to the last fix or answer.
    """

    body_: str = Field(alias="body")
    component: str
    created_at: datetime
    diagnostics: ReportDiagnosticsOut
    history: list[ReportStatusChange]
    id: str
    image_ids: list[str] | None = None
    issue: ProductIssue | None
    kind: Literal["bug", "feature", "improvement", "question", "security"]
    outcome: Literal["solved", "not_solved"] | None
    replies: list[ReportReply]
    status: Literal[
        "new", "reviewing", "planned", "in_progress", "fixed", "answered", "declined"
    ]
    suggestion: ReportDoc | None
    token_name: str | None
    unread: bool
    updated_at: datetime


class ProductionCostOut(_Model):
    """Recorded USD plus the estimated value of credits with a known rate."""

    credits_by_unit: dict[str, ProductionCreditOut]
    total_usd: float
    usd_without_credits_by_basis: dict[str, float]


class ProductionCreditOut(_Model):
    """The recorded and estimated parts of one credit unit."""

    estimate_usd_per_credit: float | None
    estimated_credits: float
    estimated_usd: float
    recorded_credits: float
    recorded_usd: float
    unpriced_credits: float


class ProjectAssetLinkOut(_Model):
    """A binding of an asset to the project (no `shot_id`) or to one shot.

    A field with its default is not in the answer.
    """

    asset_id: str
    id: str
    item_set: str | None = None
    pinned_item_ids: list[str] = []
    role_note: str = ""
    shot_id: str | None = None
    subgroup_facets: dict[str, Any] | None = None
    subgroup_id: str | None = None
    subgroup_name: str | None = None


class ProjectChecklistOut(_Model):
    """The production checklist of a project, with its release package status."""

    main: ChecklistMainOut | None = None
    package_status: Literal["none", "review", "approved", "rejected"]
    project_id: str
    steps: list[ChecklistStepOut]


class ProjectDetailResponse(_Model):
    """The project read: its summary, then the sections that `include` names.

    A section that the call does not name is not in the answer.
    """

    asset_item_sets: dict[str, list[str]] | None = None
    asset_items: dict[str, LinkedAssetItemOut] | None = None
    asset_links: list[ProjectAssetLinkOut] | None = None
    assets: dict[str, LinkedAssetOut] | None = None
    audio_clips: list[AudioClipOut] | None = None
    audio_master: MediaOut | None
    cover_media: MediaOut | None
    cut_proxy_revision_id: str | None
    feedback: list[FeedbackOut] | None = None
    feedback_count: int | None = None
    feedback_next_cursor: str | None = None
    overview: ProjectOverviewOut | None = None
    project: ProjectSummaryOut
    revisions: list[RevisionItemOut] | None = None
    revisions_next_cursor: str | None = None
    shots: list[ShotOut] | None = None
    timing: ProjectTimingOut | None = None
    timing_summary: TimingSummaryOut | None
    versions: list[ProjectSummaryOut]


class ProjectListResponse(_Model):
    """A page of projects in the workspace."""

    checklists: list[ProjectChecklistOut] | None = None
    items: list[ProjectSummaryOut]
    next_offset: int | None
    total: int


class ProjectOverviewOut(_Model):
    """A compact project summary. A list shorter than its total is cut."""

    assets: list[OverviewAssetOut]
    assets_total: int
    audio_clip_count: int
    in_review: list[OverviewRevisionOut]
    in_review_total: int
    open_feedback: list[OverviewFeedbackOut]
    open_feedback_next_cursor: str | None
    open_feedback_total: int
    shots: list[OverviewShotOut]
    shots_total: int
    stages: list[OverviewStageOut]


class ProjectPerformanceOut(_Model):
    """The audience results of one project."""

    change: dict[str, dict[str, float]]
    kind: str
    last_published_at: datetime | None = None
    project_id: str
    publications: list[PublicationPerformanceOut]
    release_date: date | None = None
    slug: str
    title: str
    totals: dict[str, float]


class ProjectPublicationOut(_Model):
    """One publication of a project on one platform."""

    platform: str
    published_at: datetime | None = None
    scheduled_at: datetime | None = None
    state: str
    url: str | None = None


class ProjectReferencesResponse(_Model):
    """The references that a project selects, where, and the live work made with them."""

    assets: list[ReferenceAssetOut]
    project: ReferenceProjectOut
    shot_count: int
    shots: list[ReferenceShotOut]


class ProjectResponse(_Model):
    """One project summary (create and update)."""

    project: ProjectSummaryOut


class ProjectSummaryOut(_Model):
    """A project as lists, the calendar, and the project read give it."""

    allowed_transitions: list[str] | None = None
    artwork_url: str | None = None
    audio_master_media_id: str | None = None
    audio_preview_media_id: str | None = None
    board_rank: float = 0
    bookmarked: bool = False
    coming_soon: bool = False
    cover_url: str | None = None
    created_at: datetime
    default_h3_preset: Literal["864p", "2k"] = "864p"
    default_video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    default_video_resolution: (
        Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None
    ) = None
    display_title: str
    effective_phase: (
        Literal["idea", "in_progress", "ready", "completed", "discarded"] | None
    ) = None
    id: str
    kind: str
    language: str
    last_activity_at: datetime
    metadata: dict[str, Any] = {}
    open_feedback: int = 0
    pending_reviews: int = 0
    planned_release_date: date | None = None
    portrait_urls: list[str] = []
    primary_site_id: str | None = None
    public_since: datetime | None = None
    public_slug: str | None = None
    public_slug_aliases: list[str] = []
    public_url: str | None = None
    publications: list[ProjectPublicationOut] = []
    published_public: bool = False
    release_at: datetime
    revision_count: int = 0
    scheduled_release_at: datetime | None = None
    shot_count: int = 0
    shots_video_approved: int = 0
    shots_video_pending: int = 0
    shots_with_frame: int = 0
    slug: str
    stages: list[str]
    status: Literal["idea", "in_progress", "ready", "completed", "discarded"]
    summary: str
    tags: list[str]
    title: str
    updated_at: datetime
    version_count: int
    version_label: str
    version_of: ProjectVersionRefOut | None
    virtual_release_at: datetime | None = None


class ProjectTimingOut(_Model):
    """The current timing of a project with its cues and beats."""

    bars: list[float]
    beat_strengths: list[float]
    beats: list[float]
    bpm: float | None
    cues: list[TimingCueOut]
    downbeat: float | None
    events: list[dict[str, Any]]
    id: str
    kicks: list[Any]
    method: str
    music_revision_id: str | None
    notes: str
    row_version: int
    updated_at: datetime
    verified: bool
    version: int
    version_id: str | None


class ProjectUpdateResponse(_Model):
    """An updated project and the cleanup counts if Scenes released media."""

    cleanup: dict[str, int] | None
    project: ProjectSummaryOut


class ProjectVersionRefOut(_Model):
    """The original project of a version."""

    display_title: str
    id: str
    slug: str
    title: str


class ProjectVersionResponse(_Model):
    """A new version of a song and the revisions that it received for review."""

    carried: list[CarriedRevisionOut]
    project: ProjectSummaryOut


class ProvenanceReferenceOut(_Model):
    """A picture, sound, or model that a revision was made with."""

    asset_id: str | None
    content_type: str
    id: str
    kind: str
    label: str
    media_id: str
    thumbnail_url: str | None
    url: str


class ProviderBalanceListResponse(_Model):
    """The latest balance of each provider."""

    items: list[ProviderBalanceOut]


class ProviderBalanceOut(_Model):
    """The latest balance or credits of one provider."""

    balance: float | None
    detail: dict[str, Any]
    error: str
    fetched_at: datetime
    ok: bool
    provider: str
    reported_by: str
    unit: str
    updated_at: datetime


class PublicArtist(_Model):
    """An artist of the website or of its releases."""

    description: str
    links: list[PublicLink]
    name: str
    portrait: PublicImage | None
    slug: str
    thumbnail: PublicImage | None
    url: str | None


class PublicArtistName(_Model):
    """An artist of a release."""

    name: str
    slug: str


class PublicCredit(_Model):
    """The source of a reused photo or clip."""

    author: str
    changes: str
    license: str
    license_url: str
    source_url: str
    title: str


class PublicImage(_Model):
    """A picture in two sizes. The paths are on the website."""

    large: str
    small: str


class PublicLink(_Model):
    """A link to a store, a network or a page."""

    label: str
    platform: str
    url: str


class PublicRelease(_Model):
    """A release in the list of a website."""

    artists: list[PublicArtistName]
    audio: str | None
    cover: PublicImage | None
    date_: str | None = Field(alias="date")
    display_title: str
    duration_s: int | None
    is_song: bool
    kind: str
    language: str
    links: list[PublicLink]
    path: str
    posts: list[PublicLink]
    released_at: datetime | None
    slug: str
    state: Literal["coming_soon", "released"]
    title: str
    version_label: str
    youtube_id: str | None


class PublicReleaseDetail(_Model):
    """Everything about one release."""

    artists: list[PublicArtistName]
    audio: str | None
    cover: PublicImage | None
    credits: list[PublicCredit]
    date_: str | None = Field(alias="date")
    description: str
    display_title: str
    duration_s: int | None
    is_song: bool
    kind: str
    language: str
    links: list[PublicLink]
    lyrics: list[PublicStanza]
    path: str
    posts: list[PublicLink]
    released_at: datetime | None
    slug: str
    state: Literal["coming_soon", "released"]
    title: str
    version_label: str
    versions: list[PublicVersion]
    youtube_id: str | None


class PublicSite(_Model):
    """`/_scenes/site.json`."""

    artists: list[PublicArtist]
    contact: bool
    description: str
    links: list[PublicLink]
    releases: list[PublicRelease]
    subject: PublicArtist | None
    title: str
    url: str


class PublicStanza(_Model):
    """A part of the lyrics."""

    lines: list[str]
    section: str | None


class PublicVersion(_Model):
    """Another version of the same song."""

    label: str
    path: str


class PublicationPerformanceOut(_Model):
    """The audience results of one publication."""

    age_days: float
    change: dict[str, dict[str, float] | None]
    delivery_id: str | None = None
    first: MetricsAtOut | None = None
    history: list[MetricsAtOut] | None = None
    id: str
    kind: str | None = None
    metrics: dict[str, float]
    metrics_updated_at: datetime | None = None
    missing_since: datetime | None = None
    platform: str
    popster_publication_id: str | None = None
    published_at: datetime
    revision_id: str | None = None
    revision_label: str | None = None
    state: str
    url: str | None = None


class PublishResponse(_Model):
    """The publication job, or the Popster publication that exists."""

    created: bool
    job: JobOut | None
    publication: dict[str, Any] | None


class PublishSiteRequest(_Request):
    """Make a version live."""

    version_id: str


class PublishToPopsterRequest(_Request):
    """Send an approved revision to Popster as a released publication.

    Scenes sets the post kind from the revision (`reel` or `video`) and always
    sends the publication as released. When the project has a release package,
    it must be approved, and it gives the title, text, YouTube settings,
    thumbnail, captions, and per-network overrides of each field that the
    request does not send. Without `channel_ids`, the channels are those with
    the workspace channel tags (`main` for the main video, `reel` for a
    Reel). Each channel that takes collaborators gets the account handles of
    the project artists on its network.

    `text` is the YouTube description of the main video; `post_text` is the
    text of its other channels (default: the package `post_text`). A Reel
    has one text. `follow_up` is the comment under each post with the release
    page link (default: the text of `read_release` `public.follow_up`; `""`
    sends none).
    """

    ai_generated: bool | None = None
    channel_ids: Annotated[list[str], Field(max_length=100)] = Field(
        default_factory=list
    )
    extra_tags: Annotated[list[str], Field(max_length=40)] = Field(default_factory=list)
    follow_up: Annotated[str, Field(max_length=2000)] | None = None
    post_text: Annotated[str, Field(max_length=5000)] | None = None
    publish_now: bool = False
    revision_id: str
    scheduled_at: datetime | None = None
    text: Annotated[str, Field(max_length=5000)] | None = None
    title: Annotated[str, Field(min_length=1, max_length=200)] | None = None


class PublishingArtistOut(_Model):
    """An artist asset of the workspace with its account handle on each network."""

    accounts: dict[str, str]
    asset_id: str
    cover_url: str | None = None
    name: str
    slug: str


class PublishingSettingsPatch(_Request):
    """Change the channel tags of the workspace. An omitted list stays."""

    channel_tags: ChannelTagsPatch


class PublishingSettingsResponse(_Model):
    """The publishing settings of the workspace.

    `networks` are the networks whose connected Popster channels take
    collaborators, and the networks of the stored handles.
    """

    artists: list[PublishingArtistOut]
    channel_tags: ChannelTagsOut
    networks: list[str]


class PutFile(_Request):
    """One new or changed file: its content, or an image or video of the workspace."""

    content: str | None = None
    encoding: Literal["utf-8", "base64"] = "utf-8"
    media_id: str | None = None
    path: Annotated[str, Field(max_length=300)]


class ReadinessProblemOut(_Model):
    """One missing or not approved part of a release."""

    code: str
    message: str
    severity: Literal["error", "warning"]


class ReadinessResponse(_Model):
    """The readiness of a release, per target."""

    package_status: Literal["none", "review", "approved", "rejected"]
    package_version: int
    problems: list[ReadinessProblemOut]
    project_id: str
    ready: bool
    targets: list[ReadinessTargetOut]


class ReadinessTargetOut(_Model):
    """The readiness of the main video or of one Reel."""

    popster_stage: Literal["draft", "review", "rejected", "released"] | None = None
    problems: list[ReadinessProblemOut]
    ready: bool
    revision_id: str | None = None
    scheduled_at: datetime | None = None
    slot_id: str | None = None
    state: Literal["planned", "queued", "sent", "published", "failed"]
    target: Literal["main", "reel"]


class RebuildProxyRequest(_Request):
    """Build a proxy again, with a new triangle limit for this model if given."""

    max_triangles: Annotated[int, Field(ge=1000, le=2000000)] | None = None


class RecordCostRequest(_Request):
    """A cost and what it paid for. A repeat with the same key returns the entry."""

    amount_usd: Annotated[float, Field(ge=0, le=1000000)] | None = None
    asset_item_id: str | None = None
    basis: Literal["computed", "billed", "credits", "included"]
    compute_seconds: Annotated[float, Field(ge=0)] | None = None
    credit_unit: Annotated[str, Field(min_length=1, max_length=40)] | None = None
    credits: Annotated[float, Field(ge=0, le=1000000000)] | None = None
    idempotency_key: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    model: Annotated[str, Field(max_length=120)] = ""
    note: Annotated[str, Field(max_length=1000)] = ""
    occurred_at: datetime | None = None
    project_id: str | None = None
    provider: Annotated[str, Field(max_length=80)] = ""
    revision_id: str | None = None
    run_id: str | None = None
    shot_id: str | None = None
    task_id: str | None = None


class RecordSongDraft(_Request):
    """Store the two Suno takes, cost and optional playlist choice."""

    clips: Annotated[list[SongDraftTake], Field(min_length=2, max_length=2)]
    credits: Annotated[int, Field(ge=0, le=1000000)]
    pick_id: str | None = None


class ReelTimeOut(_Model):
    """The default time of one Reel."""

    revision_id: str
    scheduled_at: datetime


class ReelTimesResponse(_Model):
    """The default times of Reels after a main video day."""

    items: list[ReelTimeOut]
    timezone: str


class ReelTitle(_Request):
    """The title and post text of one Reel."""

    revision_id: Annotated[str, Field(min_length=1, max_length=64)]
    text: Annotated[str, Field(max_length=5000)] = ""
    title: Annotated[str, Field(min_length=1, max_length=100)]


class ReferenceAssetOut(_Model):
    """One asset with the items that the project uses."""

    asset_id: str
    cover_url: str | None = None
    items: list[ReferenceItemOut]
    kind: str
    name: str
    slug: str


class ReferenceBindingOut(_Model):
    """One binding with the item IDs that it gives."""

    asset_id: str
    automatic: bool
    binding_id: str
    item_ids: list[str]
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    unavailable_pins: list[str]


class ReferenceItemOut(_Model):
    """An item that the project selects or that its live work was made with.

    A pin whose item no longer exists has `missing: true` and empty fields.
    """

    asset_id: str
    decision_notes: str = ""
    do_not_use: bool = False
    feedback: list[FeedbackOut] = []
    id: str
    item_type: str | None = None
    label: str = ""
    made_with: list[MadeWithOut]
    media: MediaOut | None = None
    metadata: dict[str, Any] = {}
    missing: bool
    preview_media: MediaOut | None = None
    project: bool
    shots: list[ReferenceShotUseOut]
    status: Literal["review", "approved", "rejected"] | None = None
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    superseded: bool = False
    usable: bool
    use_for: str = ""
    view: str = ""
    view_meta: dict[str, Any] = {}


class ReferenceProjectOut(_Model):
    """The project-level bindings."""

    bindings: list[ReferenceBindingOut]


class ReferenceShotBindingOut(_Model):
    """One effective binding of a shot."""

    asset_id: str
    automatic: bool
    binding_id: str
    inherited: bool
    item_ids: list[str]
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    unavailable_pins: list[str]


class ReferenceShotOut(_Model):
    """One shot with its effective bindings."""

    bindings: list[ReferenceShotBindingOut]
    code: str
    shot_id: str


class ReferenceShotUseOut(_Model):
    """A shot whose effective bindings give the item."""

    code: str
    inherited: bool
    shot_id: str


class RelatedAssetOut(_Model):
    """An asset that a link joins to a bound asset, with its approved items."""

    approved_items: list[ResolvedItemOut]
    asset_id: str
    dimensions: dict[str, Any] = {}
    guidance: str = ""
    kind: str
    links: list[RelatedLinkRefOut]
    name: str
    pending_items: list[PendingItemOut] = []
    slug: str
    subgroup_facets: dict[str, Any] | None = None
    subgroup_guidance: str | None = None
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    subgroups: list[SubgroupChoiceOut] = []


class RelatedLinkRefOut(_Model):
    """How a related asset joins a bound asset."""

    bound_asset_id: str
    direction: Literal["outgoing", "incoming"]
    link_id: str
    relation: str


class ReleaseArtistOut(_Model):
    """An artist that the project links."""

    credited: bool
    id: str
    name: str


class ReleaseFollowUpOut(_Model):
    """The default follow-up comment of the main video and of a Reel, with the release page link."""

    main: str
    reel: str


class ReleasePackageOut(_Model):
    """The release package with its owner decision."""

    allowed_transitions: list[str] | None = None
    decided_at: datetime | None = None
    decided_token_name: str | None = None
    decided_via: Literal["user", "token"] | None = None
    decision_notes: str = ""
    effective_phase: Literal["none", "review", "approved", "rejected"] | None = None
    manifest: dict[str, Any] | None = None
    package: dict[str, Any] | None = None
    resolved_description: str | None = None
    status: Literal["none", "review", "approved", "rejected"]
    updated_at: datetime | None = None
    updated_token_name: str | None = None
    updated_via: Literal["user", "token"] | None = None
    version: int


class ReleasePackagePatch(_Request):
    """Change some text fields of the stored package. Omitted fields stay.

    `titles` and `upload` merge key by key; `description`, `tags`,
    `post_text`, and `credits` replace the stored value.
    """

    credits: Annotated[list[SourceCredit], Field(max_length=200)] | None = None
    description: Annotated[str, Field(max_length=5000)] | None = None
    expected_version: Annotated[int, Field(ge=1)]
    include_release_link: bool | None = None
    post_text: Annotated[str, Field(max_length=5000)] | None = None
    tags: Annotated[list[str], Field(max_length=100)] | None = None
    titles: TitlesPatch | None = None
    upload: UploadPatch | None = None


class ReleasePackageRequest(_Request):
    """Submit the release package of a project for owner review.

    A field that the request does not send comes from `manifest` (the
    `manifest.json`) when it has it.
    """

    captions: Annotated[list[CaptionFile], Field(max_length=20)] = Field(
        default_factory=list
    )
    cover_media_id: Annotated[str, Field(max_length=64)] | None = None
    credits: Annotated[list[SourceCredit], Field(max_length=200)] = Field(
        default_factory=list
    )
    description: Annotated[str, Field(max_length=5000)] = ""
    expected_version: Annotated[int, Field(ge=0)] | None = None
    include_release_link: bool = True
    manifest: dict[str, Any] | None = None
    mp3_media_id: Annotated[str, Field(max_length=64)] | None = None
    overrides: dict[str, NetworkOverride] = Field(default_factory=dict)
    post_text: Annotated[str, Field(max_length=5000)] = ""
    sources: PackageSources | None = None
    tags: Annotated[list[str], Field(max_length=100)] = Field(default_factory=list)
    thumbnail_media_id: Annotated[str, Field(max_length=64)] | None = None
    titles: ReleaseTitles | None = None
    upload: UploadSettings | None = None


class ReleasePlanResponse(_Model):
    """The release plan of a project."""

    project_id: str
    release_date: date | None = None
    release_time: str
    release_time_end: str | None = None
    slots: list[ReleaseSlotOut]
    timezone: str


class ReleasePublicOut(_Model):
    """The public state of a release."""

    allowed_transitions: list[str] | None = None
    artists: list[ReleaseArtistOut] = []
    audio_preview_media_id: str | None = None
    coming_soon: bool = False
    default_release_site: Literal["workspace", "artist"] = "workspace"
    effective_phase: (
        Literal[
            "private", "scheduled_public", "coming_soon", "live_public", "discarded"
        ]
        | None
    ) = None
    effective_url: str | None = None
    follow_up: ReleaseFollowUpOut | None = None
    page_url: str | None = None
    pages: list[ReleaseSitePageOut] | None = None
    primary_site_id: str | None = None
    public_since: datetime | None = None
    public_slug: str | None = None
    public_url: str | None = None
    published_public: bool
    release_at: datetime | None = None
    will_publish_public: bool = False


class ReleasePublishingOut(_Model):
    """What the workspace settings add to each publication of the project.

    `collaborators` gives, for each network, the account handles of the
    project artists. A channel that takes collaborators gets the handles of
    its network without its own handle.
    """

    channel_tags: ChannelTagsOut
    collaborators: dict[str, list[str]]


class ReleaseResponse(_Model):
    """The release of a project."""

    distribution: DistributionOut
    package: ReleasePackageOut
    plan: ReleasePlanResponse
    project_id: str
    public: ReleasePublicOut
    publishing: ReleasePublishingOut


class ReleaseSitePageOut(_Model):
    """One eligible website where this release has a page."""

    asset_id: str | None = None
    asset_name: str | None = None
    enabled: bool
    hidden: bool
    host: str
    is_default: bool
    is_open: bool
    kind: Literal["workspace", "artist"]
    online: bool
    primary: bool
    site_id: str
    suspended: bool
    title: str
    url: str | None = None
    youtube_id: str | None = None


class ReleaseSlotOut(_Model):
    """One planned publication of a release."""

    allowed_transitions: list[str] | None = None
    clashes: list[SlotClashOut] = []
    effective_phase: (
        Literal["planned", "queued", "sent", "published", "failed"] | None
    ) = None
    id: str
    job_id: str | None = None
    local_day: date | None = None
    locked: bool | None = None
    popster_publication_id: str | None = None
    popster_stage: Literal["draft", "review", "rejected", "released"] | None = None
    position: int
    publish_now: bool
    revision_id: str | None = None
    revision_label: str | None = None
    revision_status: Literal["draft", "review", "approved", "rejected"] | None = None
    scheduled_at: datetime | None = None
    state: Literal["planned", "queued", "sent", "published", "failed"]
    target: Literal["main", "reel"]


class ReleaseTitles(_Request):
    """Titles: the main video (`TITLE - ARTISTS`), Pinterest, and one for each Reel."""

    main: Annotated[str, Field(max_length=100)] = ""
    pinterest: Annotated[str, Field(max_length=100)] = ""
    reels: Annotated[list[ReelTitle], Field(max_length=60)] = Field(
        default_factory=list
    )


class RemarkOut(_Model):
    """One agent remark."""

    agent_name: str
    asset_item_id: str | None
    created_at: datetime
    detail: str
    id: str
    label: str
    owner_response: str | None
    project_id: str | None
    revision_id: str | None
    severity: str


class RemarkResponse(_Model):
    """One agent remark."""

    remark: RemarkOut


class RenderEfficiencyResponse(_Model):
    """Render cost efficiency grouped by model, provider, GPU type, and cost unit."""

    items: list[RenderEfficiencyRow]
    total_rendered_seconds: float
    total_takes: int


class RenderEfficiencyRow(_Model):
    """Average render cost per rendered minute for one model, provider, GPU, and unit."""

    alt_usd_per_min: float | None = None
    approved_count: int
    avg_cost_per_min: float
    compute_seconds: float | None = None
    compute_seconds_per_min: float | None = None
    gpu_model: str
    max_cost_per_min: float
    min_cost_per_min: float
    model: str
    model_label: str
    provider: str
    rendered_seconds: float
    take_count: int
    total_cost: float
    unit: str


class ReopenFeedbackRequest(_Request):
    """Open a resolved feedback item again."""

    notes: Annotated[str, Field(max_length=4000)] = ""


class ReplaceReferenceRequest(_Request):
    """Replace or remove one item in every binding of a project."""

    item_id: Annotated[str, Field(min_length=1)]
    replacement_item_id: str | None = None


class ReplaceReferenceResponse(_Model):
    """The bindings that a reference replacement changed or removed."""

    changed_binding_ids: list[str]
    made_with: list[MadeWithOut]
    removed_binding_ids: list[str]


class ReplyFeedbackRequest(_Request):
    """Answer a feedback item (a question of the owner, or a note of the agent)."""

    body_: Annotated[str, Field(min_length=1, max_length=4000)] = Field(alias="body")


class ReportDiagnostics(_Request):
    """Optional, deliberately narrow context. No paths, identifiers or raw errors."""

    browser: Annotated[str, Field(max_length=80, pattern="^[\\w ._:/-]*$")] | None = (
        None
    )
    code: Annotated[str, Field(max_length=80, pattern="^[\\w ._:/-]*$")] | None = None
    operation: Annotated[str, Field(max_length=80, pattern="^[\\w ._:/-]*$")] | None = (
        None
    )
    page: Annotated[str, Field(max_length=80, pattern="^[\\w ._:/-]*$")] | None = None


class ReportDiagnosticsOut(_Model):
    """Technical details provided by the reporter."""

    browser: str | None = None
    code: str | None = None
    operation: str | None = None
    page: str | None = None


class ReportDoc(_Model):
    """A verified excerpt from the published documentation."""

    excerpt: str
    id: str
    title: str
    url: str


class ReportListResponse(_Model):
    """One page of a member's reports or the public issue board.

    `unread` counts all reports of the member with news. Without a
    `github_repository`, the product has no public board on GitHub.
    """

    agent_policy: Literal["always", "ask", "never"]
    ai_enabled: bool
    docs: list[ReportDoc]
    github_repository: str | None
    issues: list[ProductIssue]
    more: bool
    reports: list[ProductReport]
    unread: int


class ReportReply(_Model):
    """One message in a report's private conversation."""

    body_: str = Field(alias="body")
    created_at: datetime
    id: str
    image_ids: list[str] | None = None
    staff: bool


class ReportStatusChange(_Model):
    """A status that the reporter could see, and its time."""

    created_at: datetime
    status: Literal[
        "new", "reviewing", "planned", "in_progress", "fixed", "answered", "declined"
    ]


class ResolveAssetsResponse(_Model):
    """The exact approved references of the bound and linked assets."""

    bindings: list[ResolvedBindingOut]
    related_assets: list[RelatedAssetOut]
    related_links: list[dict[str, Any]]


class ResolveFeedbackRequest(_Request):
    """Resolve an open feedback item after addressing it."""

    resolution_note: Annotated[str, Field(max_length=2000)] = ""
    resolved_by_revision_id: str | None = None


class ResolvedBindingOut(_Model):
    """One binding of the project or shot with its approved items."""

    approved_items: list[ResolvedItemOut]
    asset_id: str
    dimensions: dict[str, Any] = {}
    guidance: str = ""
    id: str
    kind: str
    name: str
    pending_items: list[PendingItemOut] = []
    pinned_item_ids: list[str] = []
    project_id: str
    role_note: str = ""
    scope: Literal["shot", "project"]
    shot_id: str | None = None
    slug: str
    subgroup_facets: dict[str, Any] | None = None
    subgroup_guidance: str | None = None
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    subgroups: list[SubgroupChoiceOut] = []
    unavailable_pins: list[str] = []


class ResolvedItemOut(_Model):
    """One approved asset item for generation."""

    avoid_for: str | None = None
    camera_pin: CameraPinOut | None = None
    id: str
    item_type: str
    label: str
    media_id: str | None = None
    media_url: str | None = None
    metadata: dict[str, Any] = {}
    pinned: bool = False
    sha256: str | None = None
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    use_for: str | None = None
    view: str | None = None
    view_meta: dict[str, Any] = {}


class RespondRemarkRequest(_Request):
    """Owner agrees, disagrees, or clears the answer on an agent remark."""

    response: Literal["agree", "disagree"] | None = None


class ReviewAssetItemRequest(_Request):
    """Owner approves or rejects an asset image or 3D model."""

    decision: Literal["approved", "rejected", "review"]
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["review", "approved", "rejected"] | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""


class ReviewAssetItemResponse(_Model):
    """The reviewed asset item."""

    item: AssetItemOut
    packages_removed: int = 0
    packages_restored: int = 0
    warnings: list[str] | None = None


class ReviewPackageRequest(_Request):
    """Record the owner decision on the release package."""

    decision: Literal["approved", "rejected", "review"]
    expected_version: Annotated[int, Field(ge=1)] | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""


class ReviewRevisionRequest(_Request):
    """Record an owner decision (approve, reject, or move to review) on a revision."""

    decision: Literal["approved", "rejected", "review"]
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    select: bool | None = None


class ReviewRevisionResponse(_Model):
    """The reviewed revision."""

    packages_removed: int = 0
    packages_restored: int = 0
    revision: RevisionOut


class ReviewWaitResponse(_Model):
    """Review events or a checkpoint when no event matches the wait."""

    has_more: bool
    items: list[DecisionEventOut]
    next_cursor: str
    timed_out: bool


class RevisionContextListResponse(_Model):
    """The details of the revisions with the sent IDs, in no fixed order."""

    items: list[RevisionContextOut]


class RevisionContextOut(_Model):
    """One revision with its references and agent remarks."""

    agent_remarks: list[RemarkOut]
    allowed_transitions: list[str] | None = None
    cost_usd: float | None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    decided_at: datetime | None
    decided_via: str | None
    decision_notes: str
    draft: DraftTakeOut | None = None
    effective_phase: (
        Literal["draft", "review", "approved", "rejected", "selected"] | None
    ) = None
    files: list[RevisionFileOut] = []
    id: str
    label: str
    media_id: str | None
    notes: str
    project_id: str
    recipe: dict[str, Any]
    references: list[ProvenanceReferenceOut]
    revision_kind: str
    row_version: int
    secondary_media_id: str | None
    selected: bool
    shot_id: str | None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    text_content: str | None
    timing_version_id: str | None = None
    updated_at: datetime
    version_number: int
    workspace_id: str


class RevisionDecisionOut(_Model):
    """One event of the decision history of a revision."""

    action: str
    actor_name: str | None
    actor_token_name: str | None
    actor_via: str
    created_at: datetime
    notes: str
    selected: bool
    seq: int


class RevisionDetailOut(_Model):
    """One revision with what the owner and agents said about it."""

    agent_remarks: list[RemarkOut]
    allowed_transitions: list[str] | None = None
    cost_usd: float | None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    decided_at: datetime | None
    decided_via: str | None
    decision_notes: str
    decisions: list[RevisionDecisionOut]
    draft: DraftTakeOut | None = None
    effective_phase: (
        Literal["draft", "review", "approved", "rejected", "selected"] | None
    ) = None
    feedback: list[FeedbackOut]
    files: list[RevisionFileOut] = []
    id: str
    label: str
    media_id: str | None
    notes: str
    project_id: str
    recipe: dict[str, Any]
    references: list[ProvenanceReferenceOut]
    revision_kind: str
    row_version: int
    secondary_media_id: str | None
    selected: bool
    shot_code: str | None
    shot_id: str | None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    text_content: str | None
    timing_version_id: str | None = None
    updated_at: datetime
    version_number: int
    workspace_id: str


class RevisionDetailResponse(_Model):
    """One revision with remarks, feedback, and decisions."""

    revision: RevisionDetailOut


class RevisionFileIn(_Request):
    """One file of a revision. The list order is the file order."""

    label: Annotated[str, Field(max_length=200)] = ""
    media_id: Annotated[str, Field(min_length=1, max_length=64)]
    role: Literal[
        "board",
        "stem",
        "start_frame",
        "end_frame",
        "keyframe",
        "caption",
        "subtitle",
        "reference",
        "document",
        "other",
    ]


class RevisionFileOut(_Model):
    """One file of a revision, in list order."""

    label: str
    media: MediaOut | None = None
    media_id: str
    position: int
    role: str


class RevisionItemOut(_Model):
    """One revision in a list: what a list, a timeline, or a cut needs.

    A field with its default (null or empty) is not in the answer. The recipe,
    the text, the notes, the references, and the agent remarks are in the
    detail read (`read_revision`, `list_revisions`). `detail_version` changes
    when one of them changes.
    """

    allowed_transitions: list[str] = []
    blob_purged_at: datetime | None = None
    cost_usd: float | None = None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    decided_at: datetime | None = None
    decided_token_name: str | None = None
    decided_via: str | None = None
    decision_notes: str = ""
    detail_version: str
    draft: DraftTakeOut | None = None
    files: list[RevisionFileOut] = []
    flag_labels: list[str] = []
    id: str
    label: str = ""
    media: MediaOut | None = None
    media_id: str | None = None
    recipe_summary: dict[str, Any] = {}
    revision_kind: str
    row_version: int
    secondary_media: MediaOut | None = None
    secondary_media_id: str | None = None
    selected: bool
    shot_id: str | None = None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    text_excerpt: str | None = None
    timing_version_id: str | None = None
    version_number: int


class RevisionListResponse(_Model):
    """One page of revisions, newest first. Pass `next_cursor` as `cursor`."""

    items: list[RevisionOut]
    next_cursor: str | None


class RevisionOut(_Model):
    """One revision of a project stage or shot."""

    allowed_transitions: list[str] | None = None
    cost_usd: float | None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    decided_at: datetime | None
    decided_via: str | None
    decision_notes: str
    draft: DraftTakeOut | None = None
    effective_phase: (
        Literal["draft", "review", "approved", "rejected", "selected"] | None
    ) = None
    files: list[RevisionFileOut] = []
    id: str
    label: str
    media_id: str | None
    notes: str
    project_id: str
    recipe: dict[str, Any]
    revision_kind: str
    row_version: int
    secondary_media_id: str | None
    selected: bool
    shot_id: str | None
    stage: str
    status: Literal["draft", "review", "approved", "rejected"]
    text_content: str | None
    timing_version_id: str | None = None
    updated_at: datetime
    version_number: int
    workspace_id: str


class RevisionResponse(_Model):
    """One revision."""

    revision: RevisionOut


class SaveAssemblyRequest(_Request):
    """Save a version or resolve a working copy without changing the library."""

    definition: AssemblyDefinition
    dry_run: bool = False
    expected_version: Annotated[int, Field(ge=0)]
    preview: bool = False


class SaveSiteFilesRequest(_Request):
    """Save a new version from an older one and some changed files."""

    base_version_id: str | None = None
    delete: Annotated[list[str], Field(max_length=2000)] = Field(default_factory=list)
    note: Annotated[str, Field(max_length=300)] = ""
    put: Annotated[list[PutFile], Field(max_length=500)] = Field(default_factory=list)


class SearchItemOut(_Model):
    """A project or an asset that matches a name."""

    aliases: list[str] | None = None
    id: str
    kind: str
    match: Literal["exact", "name", "similar", "text"]
    name: str
    slug: str
    status: str | None = None
    summary: str
    type: Literal["project", "asset"]
    updated_at: datetime
    version_of_project_id: str | None = None


class SearchResponse(_Model):
    """The best matches of a search, best first."""

    items: list[SearchItemOut]
    total: int


class SelectAssetItemRequest(_Request):
    """Select or unselect an asset item as the asset thumbnail cover."""

    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["review", "approved", "rejected"] | None = None
    notes: Annotated[str, Field(max_length=2000)] = ""
    selected: bool = True


class SelectRevisionRequest(_Request):
    """Select a revision (for example the take of a shot) without an approval."""

    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    selected: bool = True


class SetGpuDraftRequest(_Request):
    """Turn draft mode on or off for all selected shots in one transaction."""

    draft: bool
    task_ids: Annotated[list[str], Field(min_length=1, max_length=200)]


class SetGpuResolutionRequest(_Request):
    """Set one resolution for all selected shots in one transaction."""

    resolution: Literal["480p", "720p", "864p", "1080p", "2k", "4k"]
    task_ids: Annotated[list[str], Field(min_length=1, max_length=200)]


class ShareAssetWorkspaceRequest(_Request):
    """Target workspace to share an owned asset with."""

    workspace_id: Annotated[str, Field(min_length=1, max_length=64)]


class ShotDraftOut(_Model):
    """Another draft of the shot. `current` is false when its package differs."""

    current: bool
    revision_id: str | None
    status: Literal["queued", "generating", "review", "approved", "rejected"]
    task_id: str
    version: int | None


class ShotOut(_Model):
    """The shot stores only its override. A null value follows the project."""

    code: str
    id: str
    row_version: int
    video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    video_resolution: Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None = None


class ShotResponse(_Model):
    """One shot from a read, upsert or patch."""

    shot: ShotOut


class SiteAssetOut(_Model):
    """The asset that a website is about."""

    id: str
    kind: str
    name: str
    slug: str


class SiteDataResponse(_Model):
    """The public data that the website gets."""

    release: PublicReleaseDetail | None = None
    site: PublicSite


class SiteDomainOut(_Model):
    """A custom domain. `verified` waits for its certificate, `active` works."""

    domain: str
    id: str
    primary: bool
    problem: str
    records: list[DnsRecordOut]
    state: Literal["pending", "verified", "active", "disconnected"]


class SiteFileOut(_Model):
    """A file of a version."""

    path: str
    sha256: str
    size: int
    type: str


class SiteFileResponse(_Model):
    """The text of a file."""

    content: str
    path: str


class SiteFilesResponse(_Model):
    """The files of a version."""

    files: list[SiteFileOut]


class SiteGuideResponse(_Model):
    """How to build a website, in Markdown."""

    guide: str


class SiteLink(_Request):
    """A link that the website shows, such as a profile on a network."""

    label: Annotated[str, Field(min_length=1, max_length=80)]
    platform: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,39}$")]
    url: Annotated[str, Field(max_length=2048)]


class SiteLinkOut(_Model):
    """A link that the website shows."""

    label: str
    platform: str
    url: str


class SiteListResponse(_Model):
    """The websites of the workspace."""

    domain: str | None = None
    items: list[SiteOut]


class SiteNameResponse(_Model):
    """Whether a name is free."""

    available: bool
    name: str
    reason: str


class SiteOut(_Model):
    """A website."""

    asset: SiteAssetOut | None = None
    contact_email: str | None = None
    contact_enabled: bool
    css: str
    description: str
    domains: list[SiteDomainOut]
    enabled: bool
    host: str
    id: str
    links: list[SiteLinkOut]
    live_version_id: str | None = None
    name: str
    online: bool
    pending_contact_email: str | None = None
    problem: str
    status: Literal["off", "publishing", "live", "failed", "suspended"]
    theme: SiteThemeOut
    title: str
    url: str
    version_id: str | None = None
    versions: list[SiteVersionOut]


class SitePreviewResponse(_Model):
    """A private link to a version. It works for one hour."""

    url: str


class SiteReleaseOut(_Model):
    """A release that can appear on the website."""

    hidden: bool
    phase: Literal[
        "private", "scheduled_public", "coming_soon", "live_public", "discarded"
    ]
    project_id: str
    release_at: datetime | None = None
    title: str
    url: str | None = None
    youtube_id: str | None = None


class SiteReleaseRequest(_Request):
    """Show a release differently on one website."""

    hidden: bool = False
    youtube_id: Annotated[str, Field(pattern="^[a-zA-Z0-9_-]{11}$")] | None = None


class SiteReleasesResponse(_Model):
    """The releases of the website."""

    items: list[SiteReleaseOut]


class SiteResponse(_Model):
    """One website."""

    site: SiteOut


class SiteTheme(_Request):
    """The colors and the font of the release pages."""

    accent: Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$")] | None = None
    background: Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$")] | None = None
    font: (
        Annotated[str, Field(max_length=200, pattern="^[A-Za-z0-9 ,'\\\"_-]+$")] | None
    ) = None
    text: Annotated[str, Field(pattern="^#[0-9a-fA-F]{6}$")] | None = None


class SiteThemeOut(_Model):
    """The colors and the font of the release pages."""

    accent: str | None = None
    background: str | None = None
    font: str | None = None
    text: str | None = None


class SiteVersionOut(_Model):
    """One upload. It never changes."""

    created_at: datetime
    created_by: str
    file_count: int
    id: str
    note: str
    number: int
    published_at: datetime | None = None
    size_bytes: int


class SiteVersionResponse(_Model):
    """A saved version."""

    version: SiteVersionOut


class SlotClashOut(_Model):
    """A publication of another project within 3 hours of a slot."""

    at: datetime
    label: str
    project_id: str
    project_title: str
    source: str


class SlotScheduleOut(_Model):
    """What a schedule request did with one slot of the plan.

    `queued`: Scenes queued its Popster publication job at the slot time.
    `moved`: Popster had the publication; it moved to the new slot time.
    `kept`: Popster has it, or a job sends it; it keeps its time.
    `not_ready`: the readiness check (or the publish check) gives errors.
    `failed`: the last send failed; retry its job.
    `refused`: Popster did not move the publication (`popster_refused`).
    """

    outcome: Literal["queued", "moved", "kept", "not_ready", "failed", "refused"]
    problems: list[ReadinessProblemOut]
    revision_id: str | None = None
    slot_id: str
    target: Literal["main", "reel"]


class SongDraft(_Model):
    """One song candidate with all its source text and both takes."""

    artist_ids: list[str]
    artists: list[str]
    batch_key: str
    batch_name: str
    clips: list[SongDraftClip]
    created_at: datetime
    credits: int
    direction: str
    id: str
    passed: bool
    pick_id: str | None
    playlist_url: str | None
    project_id: str | None
    promoted_clip_id: str | None
    prompts: list[str]
    request: dict[str, Any]
    slot: int
    tags: list[str]
    title: str


class SongDraftBatch(_Model):
    """One listening batch with counts of songs, not takes."""

    created_at: datetime
    key: str
    liked: int
    name: str
    playlist_id: str | None
    playlist_url: str | None
    ready: int
    total: int


class SongDraftBatchDetail(_Model):
    """All songs in a batch."""

    batch: SongDraftBatch
    items: list[SongDraft]


class SongDraftBatches(_Model):
    """A page of batches."""

    items: list[SongDraftBatch]
    next_offset: int | None
    total: int


class SongDraftClip(_Model):
    """Like and play count stay unknown until a Suno library sync."""

    id: str
    image_url: str | None
    liked: bool | None
    play_count: int | None
    song_url: str | None
    status: Literal["pending", "complete", "error"]
    synced_at: datetime | None


class SongDraftInput(_Request):
    """The creative record and exact arguments of one planned Suno call."""

    artist_ids: Annotated[list[str], Field(min_length=1, max_length=5)]
    direction: Annotated[str, Field(min_length=1, max_length=4000)]
    prompts: Annotated[list[str], Field(min_length=1)]
    request: dict[str, Any]
    slot: Annotated[int, Field(ge=1, le=1000)]


class SongDraftPlaylist(_Request):
    """The private Suno playlist for this batch."""

    playlist_id: Annotated[str, Field(min_length=1, max_length=128)]
    playlist_url: str


class SongDraftReaction(_Request):
    """The like flag and optional public play count from one Suno library item."""

    id: str
    image_url: (
        Annotated[
            str,
            Field(
                max_length=2000,
                pattern="^https://[a-z0-9-]+\\.suno\\.(?:ai|com)/[^\\s]+$",
            ),
        ]
        | None
    ) = None
    liked: bool
    play_count: Annotated[int, Field(ge=0, le=9223372036854775808)] | None = None


class SongDraftSyncResult(_Model):
    """The number of known clips refreshed."""

    updated: int


class SongDraftTake(_Request):
    """A take in the order that Suno returned it."""

    id: Annotated[str, Field(min_length=1, max_length=128)]
    image_url: (
        Annotated[
            str,
            Field(
                max_length=2000,
                pattern="^https://[a-z0-9-]+\\.suno\\.(?:ai|com)/[^\\s]+$",
            ),
        ]
        | None
    ) = None
    song_url: str | None = None
    status: Literal["pending", "complete", "error"]


class SourceCredit(_Request):
    """The attribution of one reused work (a photo, a clip) that the video shows.

    The public release page lists the credits of the package.
    """

    author: Annotated[str, Field(max_length=300)] = ""
    changes: Annotated[str, Field(max_length=300)] = ""
    license: Annotated[str, Field(min_length=1, max_length=100)]
    license_url: Annotated[str, Field(max_length=500, pattern="^(https?://\\S+)?$")] = (
        ""
    )
    source_url: Annotated[
        str, Field(min_length=1, max_length=500, pattern="^https?://\\S+$")
    ]
    title: Annotated[str, Field(min_length=1, max_length=300)]


class StateSpec(_Model):
    """One stored or derived state."""

    name: str
    terminal: bool = False


class StemFissionOptions(_Request):
    """The stems of `demucs` at a higher quality, on an NVIDIA GPU."""

    model: Literal["small", "large"] = "small"
    stems: Literal["vocals", "drums"] = "vocals"


class StemsOptions(_Request):
    """Lead and backing voices of a vocal stem."""

    overlap: Annotated[int, Field(ge=1, le=8)] = 4


class StopApprovalRequest(_Request):
    """When the work of an approval stops.

    - `assigned_done`: after the assigned shots. It takes no shared shots.
    - `active_done`: after the active shots. Its queued shots return to Waiting.
    - `now`: at once. The executor removes the servers.
    """

    when: Literal["assigned_done", "active_done", "now"]


class StopRunRequest(_Request):
    """Remove one race server; with `replace`, start another offer in its place."""

    replace: bool = False


class StoreLink(_Request):
    """One verified store link of the release (Spotify, Apple Music, ...)."""

    label: Annotated[str, Field(max_length=80)] = ""
    platform: Annotated[str, Field(min_length=1, max_length=40)]
    url: Annotated[str, Field(min_length=12, max_length=2048)]


class StoreLinkOut(_Model):
    """One store link of the release."""

    label: str = ""
    platform: str
    url: str


class SubgroupChoiceOut(_Model):
    """One state of an asset, with its full path name (`Parent / Child`)."""

    facets: dict[str, Any] = {}
    guidance: str = ""
    id: str
    item_count: int = 0
    name: str
    parent_subgroup_id: str | None = None


class SubmitReportRequest(_Request):
    """Submit a product report, follow a known issue or reply to a report."""

    allow_ai: bool = False
    body_: Annotated[str, Field(max_length=3000)] = Field(default="", alias="body")
    component: Annotated[str, Field(max_length=80, pattern="^[\\w ._:/-]*$")] = ""
    confirmed: bool = False
    diagnostics: ReportDiagnostics | None = None
    doc_id: Annotated[str, Field(max_length=120)] | None = None
    issue_id: Annotated[str, Field(max_length=64)] | None = None
    kind: Literal["bug", "feature", "improvement", "question", "security"] = "bug"
    report_id: Annotated[str, Field(max_length=64)] | None = None


class SyncProjectShotAudioItem(_Model):
    """One take revision processed during project shot audio sync."""

    action: Literal["replaced", "restored", "unchanged", "skipped"]
    detail: str
    media_id: str | None = None
    mode: Literal["master", "model"]
    reason: str
    revision_id: str
    secondary_media_id: str | None = None
    shot_code: str
    shot_id: str


class SyncProjectShotAudioRequest(_Request):
    """Re-apply shot audio mode to undecided takes of a project or one shot."""

    dry_run: bool = False
    shot_id: str | None = None


class SyncProjectShotAudioResponse(_Model):
    """Results of syncing shot audio across undecided takes of a project."""

    project_id: str
    results: list[SyncProjectShotAudioItem]


class SyncRevisionAudioRequest(_Request):
    """Re-apply shot audio mode to one undecided take revision."""

    dry_run: bool = False


class SyncRevisionAudioResponse(_Model):
    """Result of syncing shot audio on one undecided take revision."""

    action: Literal["replaced", "restored", "unchanged", "skipped"]
    detail: str
    mode: Literal["master", "model"]
    reason: str
    revision: RevisionOut
    shot_code: str
    shot_id: str


class SyncSongDraftLikes(_Request):
    """A partial library page updates only the clips present in it."""

    clips: Annotated[list[SongDraftReaction], Field(max_length=1000)]


class TaskFile(_Request):
    """One input file of a task. Scenes checks that the media has this SHA-256."""

    bytes: Annotated[int, Field(ge=1)]
    media_id: Annotated[str, Field(min_length=1, max_length=64)]
    role: Annotated[str, Field(min_length=1, max_length=40)]
    sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]


class TaskReview(_Request):
    """The independent prompt review of one package hash."""

    at: Annotated[str, Field(min_length=1, max_length=64)]
    notes: Annotated[str, Field(max_length=8000)] = ""
    package_sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]
    reviewer: Annotated[str, Field(min_length=1, max_length=200)]
    verdict: Literal["pass", "fail"]


class TaskReviewOverride(_Request):
    """The reason to queue a package without a passing review."""

    at: Annotated[str, Field(min_length=1, max_length=64)]
    override: Annotated[str, Field(min_length=1, max_length=2000)]
    package_sha256: Annotated[str, Field(pattern="^[0-9a-f]{64}$")]


class TimingCue(_Model):
    """A lyric or dialogue line, with its singers or speakers and words."""

    end: Annotated[float, Field(ge=0)]
    performers: Annotated[list[str], Field(max_length=32)] = Field(default_factory=list)
    start: Annotated[float, Field(ge=0)]
    text: Annotated[str, Field(max_length=2000)] = ""
    words: Annotated[list[TimingWord], Field(max_length=400)] = Field(
        default_factory=list
    )


class TimingCueOut(_Model):
    """One lyric or dialogue line."""

    end: float
    fixed: bool = False
    performers: list[str] = []
    start: float
    text: str = ""
    verified: bool = False
    words: list[TimingWordOut] = []


class TimingEvent(_Model):
    """A sound event (an effect, a hit, a breath) on a track."""

    end: Annotated[float, Field(ge=0)] | None = None
    start: Annotated[float, Field(ge=0)]
    text: Annotated[str, Field(max_length=2000)] = ""
    track: Annotated[str, Field(max_length=80)] = ""


class TimingKick(_Model):
    """A kick onset and its strength (0 to 1)."""

    strength: Annotated[float, Field(ge=0, le=1)]
    time: Annotated[float, Field(ge=0)]


class TimingSummaryOut(_Model):
    """The current timing without its data. Include `timing` for the data."""

    beat_count: int
    bpm: float | None
    cue_count: int
    event_count: int
    method: str
    music_revision_id: str | None
    row_version: int
    updated_at: datetime
    verified: bool
    version: int
    version_id: str | None


class TimingUpsertRequest(_Request):
    """A new timing for the project: cues, beats, bars, kicks, and sound events."""

    bars: Annotated[list[Annotated[float, Field(ge=0)]], Field(max_length=20000)] = (
        Field(default_factory=list)
    )
    beat_strengths: Annotated[
        list[Annotated[float, Field(ge=0, le=1)]], Field(max_length=20000)
    ] = Field(default_factory=list)
    beats: Annotated[list[Annotated[float, Field(ge=0)]], Field(max_length=20000)] = (
        Field(default_factory=list)
    )
    bpm: Annotated[float, Field(le=1000, gt=0)] | None = None
    clock_map: Annotated[list[ClockMove], Field(max_length=200)] = Field(
        default_factory=list
    )
    cues: Annotated[list[TimingCue], Field(max_length=20000)] = Field(
        default_factory=list
    )
    downbeat: Annotated[float, Field(ge=0)] | None = None
    events: Annotated[list[TimingEvent], Field(max_length=20000)] = Field(
        default_factory=list
    )
    expected_row_version: Annotated[int, Field(ge=0)] | None = None
    in_place: bool = False
    kicks: Annotated[list[TimingKick], Field(max_length=20000)] = Field(
        default_factory=list
    )
    method: Annotated[str, Field(max_length=80)] = "aligned"
    music_revision_id: str | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    set_verified: bool = False
    verified: bool = False


class TimingVersionListResponse(_Model):
    """The timing versions of a project, newest first."""

    current_version: int | None = None
    items: list[TimingVersionSummaryOut]


class TimingVersionOut(_Model):
    """One full timing version."""

    bars: list[float]
    beat_strengths: list[float]
    beats: list[float]
    bpm: float | None = None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    cues: list[dict[str, Any]]
    downbeat: float | None = None
    events: list[dict[str, Any]]
    id: str
    kicks: list[Any]
    method: str
    music_revision_id: str | None = None
    notes: str = ""
    project_id: str
    verified: bool
    verified_at: datetime | None = None
    version: int


class TimingVersionResponse(_Model):
    """One timing version."""

    timing_version: TimingVersionOut


class TimingVersionSummaryOut(_Model):
    """One timing version without its data."""

    beat_count: int
    bpm: float | None = None
    created_at: datetime
    created_token_name: str | None = None
    created_via: str | None = None
    cue_count: int
    event_count: int
    id: str
    method: str
    music_revision_id: str | None = None
    notes: str = ""
    verified: bool
    verified_at: datetime | None = None
    version: int


class TimingWord(_Model):
    """One word of a cue."""

    end: Annotated[float, Field(ge=0)]
    start: Annotated[float, Field(ge=0)]
    text: Annotated[str, Field(max_length=200)]


class TimingWordOut(_Model):
    """One word of a cue."""

    end: float
    start: float
    text: str


class TitlesPatch(_Request):
    """The titles to change; an omitted title stays."""

    main: Annotated[str, Field(max_length=100)] | None = None
    pinterest: Annotated[str, Field(max_length=100)] | None = None
    reels: Annotated[list[ReelTitle], Field(max_length=60)] | None = None


class TranscodeOptions(_Request):
    """How a video is encoded. Without a profile, a high-quality H.264 copy."""

    profile: Literal["scenes-playback", "scenes-social"] | None = None
    rate: Annotated[int, Field(ge=1, le=12000000)] | None = None
    reel: bool | None = None


class TranscribeOptions(_Request):
    """Speech to text with word times."""

    language: Annotated[str, Field(min_length=1, max_length=16)] | None = None
    model: Literal["large-v3-turbo", "small"] = "large-v3-turbo"
    windows: (
        Annotated[
            list[
                Annotated[
                    list[Annotated[float, Field(ge=0, le=86400)]],
                    Field(min_length=2, max_length=2),
                ]
            ],
            Field(min_length=1, max_length=1000),
        ]
        | None
    ) = None


class TransitionConflictOut(_Model):
    """A state conflict. The detail is safe to show to the caller."""

    detail: str
    error: TransitionErrorOut


class TransitionErrorOut(_Model):
    """The machine-readable fields of a state conflict."""

    allowed_events: list[str]
    attempted_event: str
    blockers: list[str]
    code: Literal["invalid_transition", "stale_state", "guard_failed"]
    current_state: str
    effective_phase: str
    entity_id: str | None
    machine: str


class TransitionSpec(_Model):
    """An event from a set of states and the state it produces.

    A null target means the event keeps the stored state. A null capability
    means the event runs inside Scenes.
    """

    capability: (
        Literal[
            "read",
            "produce",
            "decide",
            "publish",
            "delete",
            "cleanup",
            "approve_gpu",
            "administer",
        ]
        | None
    ) = None
    event: str
    from_states: list[str]
    guard_summary: str = ""
    idempotent_on_same_state: bool = False
    mcp_tool: str | None = None
    side_effects: list[str] = []
    to_state: str | None


class UpdateAssetItemRequest(_Request):
    """Change the sent fields of an asset item.

    The file (`media_id`), preview, and type change only while the item is in
    `review`. Organizational fields (`subgroup_id`, `do_not_use`, `view_meta`,
    labels, notes) can change at any status.
    """

    avoid_for: Annotated[str, Field(max_length=1000)] | None = None
    camera_pin: CameraPinIn | None = None
    do_not_use: bool | None = None
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    item_type: Literal["image", "model_3d"] | None = None
    label: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    media_id: str | None = None
    metadata: dict[str, Any] | None = None
    preview_media_id: str | None = None
    recipe: dict[str, Any] | None = None
    sort_order: int | None = None
    subgroup_id: str | None = None
    use_for: Annotated[str, Field(max_length=1000)] | None = None
    view: Annotated[str, Field(max_length=80)] | None = None
    view_meta: dict[str, Any] | None = None


class UpdateAssetRequest(_Request):
    """Update an asset's core details."""

    artist_profile: dict[str, Any] | None = None
    cover_media_id: str | None = None
    dimensions: dict[str, Any] | None = None
    guidance: Annotated[str, Field(max_length=8000)] | None = None
    history_log: list[dict[str, Any]] | None = None
    kind: (
        Literal[
            "artist",
            "character",
            "place",
            "prop",
            "vehicle",
            "animal",
            "style",
            "other",
        ]
        | None
    ) = None
    name: Annotated[str, Field(min_length=1, max_length=160)] | None = None
    subkind: str | None = None
    summary: str | None = None
    superseded_by_asset_id: str | None = None
    tags: list[str] | None = None


class UpdateAudioClipRequest(_Request):
    """Change fields of one audio clip. Unsent fields keep their values."""

    clear_revision: bool = False
    color: Annotated[str, Field(max_length=32)] | None = None
    duration_s: Annotated[float, Field(gt=0)] | None = None
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    fade_in_s: Annotated[float, Field(ge=0)] | None = None
    fade_out_s: Annotated[float, Field(ge=0)] | None = None
    gain_db: Annotated[float, Field(ge=-60, le=24)] | None = None
    group_label: Annotated[str, Field(max_length=160)] | None = None
    label: Annotated[str, Field(max_length=160)] | None = None
    line_id: Annotated[str, Field(max_length=64)] | None = None
    locked: bool | None = None
    media_id: str | None = None
    muted: bool | None = None
    notes: Annotated[str, Field(max_length=2000)] | None = None
    revision_id: str | None = None
    sort_order: int | None = None
    source_offset_s: Annotated[float, Field(ge=0)] | None = None
    speaker: Annotated[str, Field(max_length=120)] | None = None
    start_s: Annotated[float, Field(ge=0)] | None = None
    text: Annotated[str, Field(max_length=4000)] | None = None
    track: Annotated[str, Field(min_length=1, max_length=64)] | None = None


class UpdateBindingRequest(_Request):
    """Change the pinned items, the subgroup, or the role note of one binding in place."""

    pinned_item_ids: list[str] | None = None
    role_note: Annotated[str, Field(max_length=1000)] | None = None
    subgroup_id: str | None = None


class UpdateGpuTaskRequest(_Request):
    """Change, pause, resume, cancel or return a task, or dismiss its rebuild.

    Send state `paused` or `queued` by itself to pause or resume a shot in
    the shared queue, or a render on private workers. The task keeps its place
    in the queue. A paused render finishes the frame ranges that already run.
    A cancel of a queued or paused task ends it at once. A cancel of a claimed
    or running task sets `cancel_requested`. The executor stops the task
    after it reads this state on its next heartbeat.
    """

    dismiss_rebuild: Literal[True] | None = None
    priority: Annotated[int, Field(ge=-1000, le=1000)] | None = None
    provider_override: (
        Annotated[
            list[Literal["vast", "hyperai", "colab", "cloudrun", "simulated"]],
            Field(min_length=1, max_length=5),
        ]
        | None
    ) = None
    release_lease_id: Annotated[str, Field(min_length=1, max_length=64)] | None = None
    state: Literal["paused", "queued", "cancelled"] | None = None


class UpdateProjectRequest(_Request):
    """Update project fields. Leaving `in_progress` releases the media of rejected revisions."""

    audio_master_media_id: str | None = None
    clear_release_date: bool = False
    clear_version_of: bool = False
    coming_soon: bool | None = None
    cover_media_id: str | None = None
    default_h3_preset: Literal["864p", "2k"] | None = None
    default_video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    default_video_resolution: (
        Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None
    ) = None
    kind: Literal["music_video", "short_film", "movie", "custom"] | None = None
    language: Annotated[str, Field(max_length=16)] | None = None
    metadata: dict[str, Any] | None = None
    planned_release_date: date | None = None
    primary_site_id: Annotated[str, Field(max_length=64)] | None = None
    public_slug: Annotated[str, Field(max_length=200)] | None = None
    public_slug_aliases: Annotated[list[str], Field(max_length=200)] | None = None
    published_public: bool | None = None
    stages: list[str] | None = None
    status: Literal["idea", "in_progress", "ready", "completed", "discarded"] | None = (
        None
    )
    summary: Annotated[str, Field(max_length=4000)] | None = None
    tags: list[str] | None = None
    title: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    uncredited_artist_ids: Annotated[list[str], Field(max_length=100)] | None = None
    version_label: Annotated[str, Field(max_length=200)] | None = None
    version_of_project_id: str | None = None


class UpdateRevisionRequest(_Request):
    """Change the sent fields of an undecided revision.

    `files` replaces the whole file list. `status` moves a revision between
    `draft` and `review`.
    """

    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None
    files: Annotated[list[RevisionFileIn], Field(max_length=64)] | None = None
    label: Annotated[str, Field(min_length=1, max_length=200)] | None = None
    media_id: str | None = None
    notes: Annotated[str, Field(max_length=4000)] | None = None
    recipe: dict[str, Any] | None = None
    secondary_media_id: str | None = None
    status: Literal["draft", "review"] | None = None
    text_content: str | None = None


class UpdateShotRequest(_Request):
    """Patch one shot's timing, reel camera keyframes, or metadata."""

    beat_label: str | None = None
    effects: dict[str, Any] | None = None
    effects_patch: dict[str, Any] | None = None
    end_s: Annotated[float, Field(ge=0)] | None = None
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    metadata: dict[str, Any] | None = None
    metadata_patch: dict[str, Any] | None = None
    notes: str | None = None
    overlap_end_s: Annotated[float, Field(ge=0, le=15)] = 0
    overlap_start_s: Annotated[float, Field(ge=0, le=15)] = 0
    reel_camera: list[dict[str, Any]] | None = None
    sort_order: int | None = None
    start_s: Annotated[float, Field(ge=0)] | None = None
    title: str | None = None
    video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    video_resolution: Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None = None


class UpdateSiteRequest(_Request):
    """Change a website. A field that is left out stays."""

    contact_enabled: bool | None = None
    css: Annotated[str, Field(max_length=100000)] | None = None
    description: Annotated[str, Field(max_length=2000)] | None = None
    enabled: bool | None = None
    links: Annotated[list[SiteLink], Field(max_length=30)] | None = None
    name: Annotated[str, Field(max_length=80)] | None = None
    theme: SiteTheme | None = None
    title: Annotated[str, Field(min_length=1, max_length=120)] | None = None


class UpdateSlotRequest(_Request):
    """Move one planned publication, or set it to publish at once."""

    publish_now: bool = False
    scheduled_at: datetime | None = None


class UpdateSubgroupRequest(_Request):
    """Update a subgroup's name, parent, guidance, or facets."""

    facets: dict[str, str] | None = None
    guidance: str | None = None
    name: str | None = None
    parent_subgroup_id: str | None = None
    sort_order: int | None = None
    summary: str | None = None


class UploadPatch(_Request):
    """The upload settings to change; an omitted setting stays."""

    ai_disclosure: bool | None = None
    category: Annotated[str, Field(max_length=60)] | None = None
    language: Annotated[str, Field(max_length=20)] | None = None
    made_for_kids: bool | None = None
    visibility: Literal["public", "unlisted", "private"] | None = None


class UploadSessionOut(_Model):
    """A resumable upload session. Send the parts to `upload_path`."""

    expires_at: datetime
    id: str
    max_bytes: int
    part_bytes: int
    upload_path: str
    upload_url: str


class UploadSettings(_Request):
    """Upload settings of the main video. The publish time is in the release plan."""

    ai_disclosure: bool = True
    category: Annotated[str, Field(max_length=60)] = "Music"
    language: Annotated[str, Field(max_length=20)] = ""
    made_for_kids: bool = False
    visibility: Literal["public", "unlisted", "private"] = "public"


class UpsertShotRequest(_Request):
    """Create a shot, or change the sent fields of an existing shot."""

    beat_label: Annotated[str, Field(max_length=120)] = ""
    code: Annotated[str, Field(min_length=1, max_length=32, pattern="^[A-Za-z0-9_-]+$")]
    effects: dict[str, Any] = Field(default_factory=dict)
    effects_patch: dict[str, Any] | None = None
    end_s: Annotated[float, Field(ge=0)] = 0
    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    metadata_patch: dict[str, Any] | None = None
    notes: Annotated[str, Field(max_length=4000)] = ""
    overlap_end_s: Annotated[float, Field(ge=0, le=15)] = 0
    overlap_start_s: Annotated[float, Field(ge=0, le=15)] = 0
    reel_camera: list[dict[str, Any]] = Field(default_factory=list)
    sort_order: int = 0
    start_s: Annotated[float, Field(ge=0)] = 0
    title: Annotated[str, Field(max_length=200)] = ""
    video_model: (
        Literal[
            "minimax-h3",
            "muse_video_2_0",
            "kling_4_5_preview",
            "seedance_2_6",
            "seedance_2_6_flash",
            "seedance_2_5",
            "happy_wan",
            "happy_wan_prime",
        ]
        | None
    ) = None
    video_resolution: Literal["480p", "720p", "864p", "1080p", "2k", "4k"] | None = None


class ValidationItemOut(_Model):
    """One pending revision or asset reference in the validation queue."""

    agent_remarks: list[RemarkOut] = []
    allowed_transitions: list[str] | None = None
    asset_id: str | None = None
    asset_kind: str | None = None
    asset_name: str | None = None
    camera_pin: CameraPinOut | None = None
    cost_usd: float | None = None
    created_at: datetime
    decision_notes: str = ""
    draft: DraftTakeOut | None = None
    effective_phase: (
        Literal[
            "draft",
            "review",
            "approved",
            "rejected",
            "selected",
            "eligible",
            "ineligible_status",
            "do_not_use",
            "soft_deleted",
        ]
        | None
    ) = None
    feedback: list[FeedbackOut] = []
    files: list[RevisionFileOut] = []
    id: str
    item_type: str | None = None
    kind: Literal["revision", "asset_item"]
    label: str
    linked_video: LinkedVideoSummaryOut | None = None
    media: MediaOut | None = None
    metadata: dict[str, Any] | None = None
    notes: str | None = None
    preview_media: MediaOut | None = None
    project_id: str | None = None
    project_slug: str | None = None
    project_title: str | None = None
    recipe: dict[str, Any] = {}
    references: list[dict[str, Any]] = []
    revision_kind: str | None = None
    row_version: int
    secondary_media: MediaOut | None = None
    shot_code: str | None = None
    shot_id: str | None = None
    shot_sort_order: int | None = None
    shot_start_s: float | None = None
    sort_order: int | None = None
    stage: str | None = None
    status: Literal["draft", "review", "approved", "rejected"]
    subgroup_id: str | None = None
    subgroup_name: str | None = None
    subgroup_sort_order: int | None = None
    text_content: str | None = None
    timing_version: int | None = None
    use_for: str | None = None
    version_number: int | None = None
    view: str | None = None


class ValidationPackageOut(_Model):
    """A release package that waits for the owner decision."""

    project_id: str
    project_slug: str
    project_title: str
    updated_at: datetime | None = None
    version: int


class ValidationQueueResponse(_Model):
    """One page of the unified validation queue."""

    count: int
    items: list[ValidationItemOut]
    next_cursor: str | None = None
    packages: list[ValidationPackageOut] | None = None


class VerifyTimingRequest(_Request):
    """Mark the current timing as verified, or remove the mark."""

    expected_row_version: Annotated[int, Field(ge=1)]
    notes: Annotated[str, Field(max_length=4000)] = ""
    verified: bool = True


class VocalStemRequest(_Request):
    """The master displayed when the user clicked."""

    media_id: str


class VocalStemResponse(_Model):
    """The saved vocal stem or the job that creates it."""

    job: JobOut | None = None
    stem: MediaOut | None = None


class WithdrawResponse(_Model):
    """A withdrawn revision."""

    revision_id: str
    withdrawn: bool


class WithdrawRevisionRequest(_Request):
    """Withdraw an undecided revision. The reason goes to the decision feed."""

    expected_row_version: Annotated[int, Field(ge=1)] | None = None
    expected_status: Literal["draft", "review", "approved", "rejected"] | None = None
    reason: Annotated[str, Field(min_length=1, max_length=2000)]


class WorkerOptionOut(_Model):
    """One item of the worker catalog, and whether this worker can run it."""

    accelerators: list[Literal["cuda", "rocm", "xpu", "mps", "cpu"]]
    download_mib: int
    enabled: bool
    family: str | None
    id: str
    installed: bool
    kind: Literal[
        "render",
        "browser",
        "transcode",
        "model",
        "assembly",
        "video",
        "image",
        "audio",
        "analysis",
        "motion",
    ]
    license: str | None
    license_url: str | None
    name: str
    reason: str | None
    restrictions: str | None
    variant: str | None
    vram_mib: int


class WorkerOut(_Model):
    """A paired machine."""

    active_tasks: list[ActiveWorkOut]
    assigned_tasks: list[str]
    auto_pickup: bool
    availability: DailyWindow | None
    busy: bool
    closed_reason: str | None = None
    compatible_tasks: list[str]
    completed: int
    cpu_percent: float | None
    enabled: list[str]
    features: list[str]
    hardware: dict[str, Any]
    has_log: bool = False
    id: str
    idle_only: bool
    incompatible_tasks: dict[str, str]
    last_seen_at: datetime | None
    local_pause: Literal["battery", "manual"] | None
    mac_support: MacSupport | None = None
    name: str
    online: bool
    options: list[WorkerOptionOut]
    paused: bool
    problem: str | None
    public_kinds: list[Literal["transcode", "demucs", "simplify", "assemble"]]
    ram_mib: int | None
    update_required: bool = False
    worker_version: int | None = None


class WorkspaceExportView(_Model):
    """All data of a workspace at one moment."""

    assets: ExportedAssets
    excluded: list[str]
    exported_at: datetime
    generation: ExportedGeneration
    invitations: list[ExportedInvitation]
    media: list[ExportedMedia]
    members: list[ExportedMember]
    notes: list[str]
    projects: ExportedProjects
    schema_version: Literal[1]
    sites: ExportedSites
    song_drafts: ExportedSongDrafts
    workspace: ExportedWorkspace


class WorkspaceSummaryOut(_Model):
    """A workspace of the user, with the member role and the settings."""

    auto_purge_rejected: bool
    avatar_url: str | None = None
    created_at: datetime
    current: bool
    default_release_site: Literal["workspace", "artist"] = "workspace"
    id: str
    name: str
    popster_connected: bool
    popster_url: str | None = None
    popster_workspace_id: str | None = None
    private_sources: bool = False
    publish_role: Literal["reader", "writer", "admin"]
    release_page_on_publish: bool
    release_pages_default: bool
    release_time: str
    release_time_end: str | None = None
    release_timezone: str
    role: Literal["reader", "writer", "admin"]
    show_veo: bool
    slug: str
    storage_limit_bytes: int | None


__all__ = [
    "ActiveWorkOut",
    "AddDomainRequest",
    "AlignOptions",
    "AlignPassage",
    "ArtistAccountsRequest",
    "AssemblyCamera",
    "AssemblyComponent",
    "AssemblyConnection",
    "AssemblyDefinition",
    "AssemblyEnvironment",
    "AssemblyLine",
    "AssetDetailResponse",
    "AssetItemOut",
    "AssetItemResponse",
    "AssetUsageOut",
    "AudioClipListResponse",
    "AudioClipOut",
    "AudioClipResponse",
    "BalanceRefreshReceipt",
    "BindProjectAssetRequest",
    "BlenderRender",
    "BrowserRender",
    "BrowserView",
    "BulkAudioClipItem",
    "BulkAudioClipsRequest",
    "BulkAudioClipsResponse",
    "BulkShotsRequest",
    "BulkShotsResponse",
    "CalendarResponse",
    "CalendarSlotOut",
    "CameraPinIn",
    "CameraPinOut",
    "CaptionFile",
    "CarriedRevisionOut",
    "ChannelTagsOut",
    "ChannelTagsPatch",
    "ChecklistMainOut",
    "ChecklistStepOut",
    "ClockMove",
    "ComputeJobOut",
    "ComputeRequest",
    "ComputeResponse",
    "ConfirmContactRequest",
    "ContactAddressRequest",
    "CostGroupOut",
    "CostIn",
    "CostSummaryResponse",
    "CreateAgentRemarkRequest",
    "CreateAssetItemRequest",
    "CreateAssetLinkRequest",
    "CreateAssetRequest",
    "CreateAudioClipRequest",
    "CreateFeedbackRequest",
    "CreateProjectRequest",
    "CreateProjectVersionRequest",
    "CreateRevisionRequest",
    "CreateRevisionResponse",
    "CreateSiteRequest",
    "CreateSongDraftBatch",
    "CreateSubgroupRequest",
    "CutEditOut",
    "CutProjectOut",
    "CutResponse",
    "CutShotOut",
    "CutTakeOut",
    "DailyWindow",
    "DecisionEventOut",
    "DecisionFeedResponse",
    "DeleteAudioClipResponse",
    "DemucsOptions",
    "DerivedPhaseSpec",
    "DistributionOut",
    "DistributionRequest",
    "DnsRecordOut",
    "DraftModeOut",
    "DraftSourceOut",
    "DraftTakeOut",
    "EnqueueGpuTaskRequest",
    "EnqueueResponse",
    "ExportedAssets",
    "ExportedGeneration",
    "ExportedInvitation",
    "ExportedMedia",
    "ExportedMember",
    "ExportedProjects",
    "ExportedRow",
    "ExportedSiteVersion",
    "ExportedSites",
    "ExportedSongDrafts",
    "ExportedWorkspace",
    "FeedbackListResponse",
    "FeedbackOut",
    "FeedbackReplyOut",
    "FeedbackReplyResponse",
    "FeedbackResponse",
    "FullVersionOut",
    "GenerationTaskPayload",
    "GpuApprovalDetailResponse",
    "GpuApprovalListResponse",
    "GpuApprovalOut",
    "GpuApprovalResponse",
    "GpuInstanceOut",
    "GpuLaunchOut",
    "GpuRunDetailResponse",
    "GpuRunListResponse",
    "GpuRunOut",
    "GpuRunResponse",
    "GpuStatusResponse",
    "GpuTaskListResponse",
    "GpuTaskOut",
    "GpuTaskResponse",
    "GrantApprovalRequest",
    "H3Clip",
    "H3Keyframe",
    "H3Section",
    "ImageSettings",
    "InitUploadRequest",
    "JobListResponse",
    "JobOut",
    "JobResponse",
    "JobWorkerOut",
    "KimodoOptions",
    "LatestDockerBuild",
    "LinkedAssetItemOut",
    "LinkedAssetOut",
    "LinkedVideoSummaryOut",
    "MacSupport",
    "MachineCatalog",
    "MachineCatalogEntry",
    "MadeWithOut",
    "MatteDepthOptions",
    "MeResponse",
    "MeUserOut",
    "MediaFrameOut",
    "MediaFramesResponse",
    "MediaListOut",
    "MediaOut",
    "MetricsAtOut",
    "MoveAssetImageRequest",
    "MoveGpuTasksRequest",
    "MusicMasterResponse",
    "NetworkOverride",
    "OverviewAssetOut",
    "OverviewFeedbackOut",
    "OverviewRevisionOut",
    "OverviewShotOut",
    "OverviewStageOut",
    "PackageSources",
    "PendingItemOut",
    "PerformanceResponse",
    "PinRevisionCameraRequest",
    "PlanReleaseRequest",
    "PlanReleaseResponse",
    "PopsterChannelListResponse",
    "PopsterChannelOut",
    "PreviewSiteRequest",
    "PrimaryAddressRequest",
    "PrivateDeviceOut",
    "PrivateJobOut",
    "PrivateMachineOut",
    "PrivateWorkerContext",
    "ProductIssue",
    "ProductReport",
    "ProductionCostOut",
    "ProductionCreditOut",
    "ProjectAssetLinkOut",
    "ProjectChecklistOut",
    "ProjectDetailResponse",
    "ProjectListResponse",
    "ProjectOverviewOut",
    "ProjectPerformanceOut",
    "ProjectPublicationOut",
    "ProjectReferencesResponse",
    "ProjectResponse",
    "ProjectSummaryOut",
    "ProjectTimingOut",
    "ProjectUpdateResponse",
    "ProjectVersionRefOut",
    "ProjectVersionResponse",
    "ProvenanceReferenceOut",
    "ProviderBalanceListResponse",
    "ProviderBalanceOut",
    "PublicArtist",
    "PublicArtistName",
    "PublicCredit",
    "PublicImage",
    "PublicLink",
    "PublicRelease",
    "PublicReleaseDetail",
    "PublicSite",
    "PublicStanza",
    "PublicVersion",
    "PublicationPerformanceOut",
    "PublishResponse",
    "PublishSiteRequest",
    "PublishToPopsterRequest",
    "PublishingArtistOut",
    "PublishingSettingsPatch",
    "PublishingSettingsResponse",
    "PutFile",
    "ReadinessProblemOut",
    "ReadinessResponse",
    "ReadinessTargetOut",
    "RebuildProxyRequest",
    "RecordCostRequest",
    "RecordSongDraft",
    "ReelTimeOut",
    "ReelTimesResponse",
    "ReelTitle",
    "ReferenceAssetOut",
    "ReferenceBindingOut",
    "ReferenceItemOut",
    "ReferenceProjectOut",
    "ReferenceShotBindingOut",
    "ReferenceShotOut",
    "ReferenceShotUseOut",
    "RelatedAssetOut",
    "RelatedLinkRefOut",
    "ReleaseArtistOut",
    "ReleaseFollowUpOut",
    "ReleasePackageOut",
    "ReleasePackagePatch",
    "ReleasePackageRequest",
    "ReleasePlanResponse",
    "ReleasePublicOut",
    "ReleasePublishingOut",
    "ReleaseResponse",
    "ReleaseSitePageOut",
    "ReleaseSlotOut",
    "ReleaseTitles",
    "RemarkOut",
    "RemarkResponse",
    "RenderEfficiencyResponse",
    "RenderEfficiencyRow",
    "ReopenFeedbackRequest",
    "ReplaceReferenceRequest",
    "ReplaceReferenceResponse",
    "ReplyFeedbackRequest",
    "ReportDiagnostics",
    "ReportDiagnosticsOut",
    "ReportDoc",
    "ReportListResponse",
    "ReportReply",
    "ReportStatusChange",
    "ResolveAssetsResponse",
    "ResolveFeedbackRequest",
    "ResolvedBindingOut",
    "ResolvedItemOut",
    "RespondRemarkRequest",
    "ReviewAssetItemRequest",
    "ReviewAssetItemResponse",
    "ReviewPackageRequest",
    "ReviewRevisionRequest",
    "ReviewRevisionResponse",
    "ReviewWaitResponse",
    "RevisionContextListResponse",
    "RevisionContextOut",
    "RevisionDecisionOut",
    "RevisionDetailOut",
    "RevisionDetailResponse",
    "RevisionFileIn",
    "RevisionFileOut",
    "RevisionItemOut",
    "RevisionListResponse",
    "RevisionOut",
    "RevisionResponse",
    "SaveAssemblyRequest",
    "SaveSiteFilesRequest",
    "SearchItemOut",
    "SearchResponse",
    "SelectAssetItemRequest",
    "SelectRevisionRequest",
    "SetGpuDraftRequest",
    "SetGpuResolutionRequest",
    "ShareAssetWorkspaceRequest",
    "ShotDraftOut",
    "ShotOut",
    "ShotResponse",
    "SiteAssetOut",
    "SiteDataResponse",
    "SiteDomainOut",
    "SiteFileOut",
    "SiteFileResponse",
    "SiteFilesResponse",
    "SiteGuideResponse",
    "SiteLink",
    "SiteLinkOut",
    "SiteListResponse",
    "SiteNameResponse",
    "SiteOut",
    "SitePreviewResponse",
    "SiteReleaseOut",
    "SiteReleaseRequest",
    "SiteReleasesResponse",
    "SiteResponse",
    "SiteTheme",
    "SiteThemeOut",
    "SiteVersionOut",
    "SiteVersionResponse",
    "SlotClashOut",
    "SlotScheduleOut",
    "SongDraft",
    "SongDraftBatch",
    "SongDraftBatchDetail",
    "SongDraftBatches",
    "SongDraftClip",
    "SongDraftInput",
    "SongDraftPlaylist",
    "SongDraftReaction",
    "SongDraftSyncResult",
    "SongDraftTake",
    "SourceCredit",
    "StateSpec",
    "StemFissionOptions",
    "StemsOptions",
    "StopApprovalRequest",
    "StopRunRequest",
    "StoreLink",
    "StoreLinkOut",
    "SubgroupChoiceOut",
    "SubmitReportRequest",
    "SyncProjectShotAudioItem",
    "SyncProjectShotAudioRequest",
    "SyncProjectShotAudioResponse",
    "SyncRevisionAudioRequest",
    "SyncRevisionAudioResponse",
    "SyncSongDraftLikes",
    "TaskFile",
    "TaskReview",
    "TaskReviewOverride",
    "TimingCue",
    "TimingCueOut",
    "TimingEvent",
    "TimingKick",
    "TimingSummaryOut",
    "TimingUpsertRequest",
    "TimingVersionListResponse",
    "TimingVersionOut",
    "TimingVersionResponse",
    "TimingVersionSummaryOut",
    "TimingWord",
    "TimingWordOut",
    "TitlesPatch",
    "TranscodeOptions",
    "TranscribeOptions",
    "TransitionConflictOut",
    "TransitionErrorOut",
    "TransitionSpec",
    "UpdateAssetItemRequest",
    "UpdateAssetRequest",
    "UpdateAudioClipRequest",
    "UpdateBindingRequest",
    "UpdateGpuTaskRequest",
    "UpdateProjectRequest",
    "UpdateRevisionRequest",
    "UpdateShotRequest",
    "UpdateSiteRequest",
    "UpdateSlotRequest",
    "UpdateSubgroupRequest",
    "UploadPatch",
    "UploadSessionOut",
    "UploadSettings",
    "UpsertShotRequest",
    "ValidationItemOut",
    "ValidationPackageOut",
    "ValidationQueueResponse",
    "VerifyTimingRequest",
    "VocalStemRequest",
    "VocalStemResponse",
    "WithdrawResponse",
    "WithdrawRevisionRequest",
    "WorkerOptionOut",
    "WorkerOut",
    "WorkspaceExportView",
    "WorkspaceSummaryOut",
]
