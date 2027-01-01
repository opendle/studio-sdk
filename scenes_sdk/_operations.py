"""Generated from the Scenes OpenAPI document. Do not edit."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

from scenes_sdk._base import BaseClient, _body, _object, _segment
from scenes_sdk.models import (
    AddDomainRequest,
    ArtistAccountsRequest,
    AudioClipListResponse,
    AudioClipResponse,
    BalanceRefreshReceipt,
    BindProjectAssetRequest,
    BulkAudioClipsRequest,
    BulkAudioClipsResponse,
    BulkShotsRequest,
    ChannelTagsOut,
    ComputeRequest,
    ConfirmContactRequest,
    ContactAddressRequest,
    CreateAgentRemarkRequest,
    CreateAssetItemRequest,
    CreateAssetLinkRequest,
    CreateAssetRequest,
    CreateAudioClipRequest,
    CreateFeedbackRequest,
    CreateProjectRequest,
    CreateProjectVersionRequest,
    CreateRevisionRequest,
    CreateRevisionResponse,
    CreateSiteRequest,
    CreateSongDraftBatch,
    CreateSubgroupRequest,
    CutResponse,
    DecisionFeedResponse,
    DeleteAudioClipResponse,
    DistributionRequest,
    EnqueueGpuTaskRequest,
    EnqueueResponse,
    FeedbackListResponse,
    FeedbackReplyResponse,
    FeedbackResponse,
    GpuApprovalListResponse,
    GpuApprovalResponse,
    GpuRunDetailResponse,
    GpuRunListResponse,
    GpuRunResponse,
    GpuStatusResponse,
    GpuTaskListResponse,
    GpuTaskResponse,
    GrantApprovalRequest,
    InitUploadRequest,
    MachineCatalog,
    MediaListOut,
    MediaOut,
    MoveAssetImageRequest,
    MoveGpuTasksRequest,
    MusicMasterResponse,
    PinRevisionCameraRequest,
    PlanReleaseRequest,
    PlanReleaseResponse,
    PreviewSiteRequest,
    PrimaryAddressRequest,
    ProductReport,
    ProjectDetailResponse,
    ProjectReferencesResponse,
    ProjectVersionResponse,
    ProviderBalanceListResponse,
    PublishingArtistOut,
    PublishingSettingsPatch,
    PublishingSettingsResponse,
    PublishSiteRequest,
    PublishToPopsterRequest,
    RebuildProxyRequest,
    RecordCostRequest,
    RecordSongDraft,
    ReelTimesResponse,
    ReleasePackagePatch,
    ReleasePackageRequest,
    RemarkResponse,
    RenderEfficiencyResponse,
    ReopenFeedbackRequest,
    ReplaceReferenceRequest,
    ReplaceReferenceResponse,
    ReplyFeedbackRequest,
    ReportListResponse,
    ResolveFeedbackRequest,
    RespondRemarkRequest,
    ReviewAssetItemRequest,
    ReviewPackageRequest,
    ReviewRevisionRequest,
    ReviewRevisionResponse,
    ReviewWaitResponse,
    RevisionContextListResponse,
    RevisionDetailResponse,
    RevisionListResponse,
    RevisionResponse,
    SaveAssemblyRequest,
    SaveSiteFilesRequest,
    SearchResponse,
    SelectAssetItemRequest,
    SelectRevisionRequest,
    SetGpuDraftRequest,
    SetGpuResolutionRequest,
    ShareAssetWorkspaceRequest,
    SiteDataResponse,
    SiteFileResponse,
    SiteFilesResponse,
    SiteGuideResponse,
    SiteListResponse,
    SiteNameResponse,
    SitePreviewResponse,
    SiteReleaseRequest,
    SiteReleasesResponse,
    SiteResponse,
    SiteVersionResponse,
    SongDraft,
    SongDraftBatchDetail,
    SongDraftBatches,
    SongDraftPlaylist,
    SongDraftSyncResult,
    StopApprovalRequest,
    StopRunRequest,
    SubmitReportRequest,
    SyncProjectShotAudioRequest,
    SyncProjectShotAudioResponse,
    SyncRevisionAudioRequest,
    SyncRevisionAudioResponse,
    SyncSongDraftLikes,
    TimingUpsertRequest,
    UpdateAssetItemRequest,
    UpdateAssetRequest,
    UpdateAudioClipRequest,
    UpdateBindingRequest,
    UpdateGpuTaskRequest,
    UpdateProjectRequest,
    UpdateRevisionRequest,
    UpdateShotRequest,
    UpdateSiteRequest,
    UpdateSlotRequest,
    UpdateSubgroupRequest,
    UploadSessionOut,
    UpsertShotRequest,
    VerifyTimingRequest,
    VocalStemRequest,
    VocalStemResponse,
    WithdrawResponse,
    WithdrawRevisionRequest,
    WorkspaceExportView,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date, datetime


class Operations(BaseClient):
    """One typed method for each Scenes API route of the client."""

    def add_agent_remark(
        self, body: CreateAgentRemarkRequest | Mapping[str, Any]
    ) -> RemarkResponse:
        """Report one fault on a `revision_id` or `asset_item_id` with a short `label`. Use `info` for a check needing owner attention. Skip passing checks.

        `POST /api/v1/agent-remarks`
        """
        return RemarkResponse.model_validate(
            self._call(
                "POST",
                "/api/v1/agent-remarks",
                body=_body(CreateAgentRemarkRequest, body),
            )
        )

    def respond_agent_remark(
        self, remark_id: str, body: RespondRemarkRequest | Mapping[str, Any]
    ) -> RemarkResponse:
        """Record or clear the owner answer (agree, disagree, or null) to an agent remark. Needs the `decide` capability (role `writer`).

        `POST /api/v1/agent-remarks/{remark_id}/respond`
        """
        return RemarkResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/agent-remarks/{_segment(remark_id)}/respond",
                body=_body(RespondRemarkRequest, body),
            )
        )

    def update_asset_binding(
        self, binding_id: str, body: UpdateBindingRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Change the pinned approved items, the subgroup_id, or the role note of one asset binding. Omitted fields stay; subgroup_id null binds the asset base. The binding keeps its ID. A subgroup that another binding of the same project, shot, and asset has returns 409. Pinning an unapproved, rejected, or do_not_use item returns 409; ask the owner to approve it first.

        `PATCH /api/v1/asset-bindings/{binding_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/asset-bindings/{_segment(binding_id)}",
                body=_body(UpdateBindingRequest, body),
            )
        )

    def unbind_project_asset(self, binding_id: str) -> None:
        """Remove one asset binding from a project or shot. The asset and its items stay.

        `DELETE /api/v1/asset-bindings/{binding_id}`
        """
        self._call("DELETE", f"/api/v1/asset-bindings/{_segment(binding_id)}")

    def update_asset_item(
        self, item_id: str, body: UpdateAssetItemRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Patch an asset item. Only items in review can change file, type or preview. `metadata` replaces the stored object, but a 3D model keeps `layers` and `kit` until you send them (null removes). `camera_pin: null` unpins. Send `expected_row_version` to detect stale edits. Give `metadata.cameras[].label` and pinned references (`label`, `camera_pin.label`) short, distinct titles like 'Empty rear balcony wide'. Omit the asset name.

        `PATCH /api/v1/asset-items/{item_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/asset-items/{_segment(item_id)}",
                body=_body(UpdateAssetItemRequest, body),
            )
        )

    def delete_asset_item(self, item_id: str) -> None:
        """Delete an asset image or 3D model. An approved item needs the `delete` capability. Scenes removes the item from the pins of each binding; its files stay restorable for 7 days.

        `DELETE /api/v1/asset-items/{item_id}`
        """
        self._call("DELETE", f"/api/v1/asset-items/{_segment(item_id)}")

    def move_asset_image(
        self, item_id: str, body: MoveAssetImageRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Move an asset image to another asset or subgroup. The image ID, approval, comments, and recipe stay with it. Scenes transfers explicit project and shot pins to the destination. Clear a 3D camera pin before moving an image between assets. Send expected_row_version to refuse a stale move.

        `POST /api/v1/asset-items/{item_id}/move`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/asset-items/{_segment(item_id)}/move",
                body=_body(MoveAssetImageRequest, body),
            )
        )

    def rebuild_model_proxy(
        self, item_id: str, body: RebuildProxyRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Build the light proxy of a 3D model again. `max_triangles` sets the limit of this model and its later versions; null uses the limit of the workspace. The build replaces a supplied `metadata.proxy_media_id`. Scenes builds the proxies of assembly models by itself. `scenes_read_assembly` shows the state.

        `PUT /api/v1/asset-items/{item_id}/proxy`
        """
        return _object(
            self._call(
                "PUT",
                f"/api/v1/asset-items/{_segment(item_id)}/proxy",
                body=_body(RebuildProxyRequest, body),
            )
        )

    def review_asset_item(
        self, item_id: str, body: ReviewAssetItemRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Approve or reject an asset image or 3D model. Approval of a 3D model rejects the older approved model of its model line (same subgroup, view, and `metadata.model_id`). Approval of an image supersedes the older images of its subgroup with the same label and view, or with the same camera on an older version of the 3D model. Reads leave the replaced versions out, and unfinished projects, the asset cover and camera pins use the new one. The waiting generation packages that use a refused or replaced item leave the queue. Send expected_status or expected_row_version to get 409 when the item changed. Needs the `decide` capability (role `writer`).

        `POST /api/v1/asset-items/{item_id}/review`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/asset-items/{_segment(item_id)}/review",
                body=_body(ReviewAssetItemRequest, body),
            )
        )

    def select_asset_item(
        self, item_id: str, body: SelectAssetItemRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Select (or unselect) an asset item as the asset's thumbnail cover. Rejected items cannot be selected (409). Send expected_status or expected_row_version to get 409 when the item changed.

        `POST /api/v1/asset-items/{item_id}/select`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/asset-items/{_segment(item_id)}/select",
                body=_body(SelectAssetItemRequest, body),
            )
        )

    def create_asset_link(
        self, body: CreateAssetLinkRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create a typed directed link between assets or subgroups (e.g. Guitar located_in Stadium/With Orchestra, Guitar used_by Artist).

        `POST /api/v1/asset-links`
        """
        return _object(
            self._call(
                "POST", "/api/v1/asset-links", body=_body(CreateAssetLinkRequest, body)
            )
        )

    def delete_asset_link(self, link_id: str) -> None:
        """Delete a directed relationship link between assets.

        `DELETE /api/v1/asset-links/{link_id}`
        """
        self._call("DELETE", f"/api/v1/asset-links/{_segment(link_id)}")

    def update_asset_subgroup(
        self, subgroup_id: str, body: UpdateSubgroupRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Update an asset subgroup's facets, guidance, or parent.

        `PATCH /api/v1/asset-subgroups/{subgroup_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/asset-subgroups/{_segment(subgroup_id)}",
                body=_body(UpdateSubgroupRequest, body),
            )
        )

    def delete_asset_subgroup(
        self, subgroup_id: str, *, items: Literal["move", "delete"] | None = None
    ) -> None:
        """Soft-delete an asset subgroup and any nested child subgroups. items=move (default) moves their items to the asset base and joins their project or shot bindings and typed links to the asset itself. items=delete hides their items too and releases the unused files, which stay restorable for 7 days. Needs the `delete` capability (role `writer`).

        `DELETE /api/v1/asset-subgroups/{subgroup_id}`
        """
        self._call(
            "DELETE",
            f"/api/v1/asset-subgroups/{_segment(subgroup_id)}",
            params={"items": items},
        )

    def list_assets(
        self,
        *,
        kind: Literal[
            "artist",
            "character",
            "place",
            "prop",
            "vehicle",
            "animal",
            "style",
            "other",
        ]
        | None = None,
        tag: str | None = None,
        has_3d: bool | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        include_superseded: bool | None = None,
    ) -> dict[str, Any]:
        """List workspace assets with subgroup counts, link counts, and optional kind/tag/has_3d/search filters. Search matches all words across name, slug, summary, guidance and tags, best matches first. Results come in pages: while next_offset is not null, call again with offset=next_offset. Superseded assets come only with `include_superseded`.

        `GET /api/v1/assets`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/assets",
                params={
                    "kind": kind,
                    "tag": tag,
                    "has_3d": has_3d,
                    "search": search,
                    "limit": limit,
                    "offset": offset,
                    "include_superseded": include_superseded,
                },
            )
        )

    def create_asset(
        self, body: CreateAssetRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create a new reusable asset (artist, character, place, prop, vehicle, animal, style).

        `POST /api/v1/assets`
        """
        return _object(
            self._call("POST", "/api/v1/assets", body=_body(CreateAssetRequest, body))
        )

    def read_asset_graph(self) -> dict[str, Any]:
        """Return the complete workspace asset, subgroup, and typed directed relationship graph.

        `GET /api/v1/assets/graph`
        """
        return _object(self._call("GET", "/api/v1/assets/graph"))

    def read_asset(
        self,
        asset_id: str,
        *,
        include_ineligible: bool | None = None,
        include_superseded: bool | None = None,
    ) -> dict[str, Any]:
        """Inspect an asset, its subgroups, items, links and usage. Set `include_ineligible` to inspect rejected or do_not_use items and `include_superseded` for the versions that a newer one replaced. Use scenes_resolve_project_assets for approved generation references.

        `GET /api/v1/assets/{asset_id}`
        """
        return _object(
            self._call(
                "GET",
                f"/api/v1/assets/{_segment(asset_id)}",
                params={
                    "include_ineligible": include_ineligible,
                    "include_superseded": include_superseded,
                },
            )
        )

    def update_asset(
        self, asset_id: str, body: UpdateAssetRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Update an asset's metadata, guidance, cover, or tags. When another asset replaces this one, set `superseded_by_asset_id`: Scenes then leaves this asset and its items out of searches, lists and references. Null makes it current again.

        `PATCH /api/v1/assets/{asset_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/assets/{_segment(asset_id)}",
                body=_body(UpdateAssetRequest, body),
            )
        )

    def delete_asset(
        self, asset_id: str, *, delete_website: bool | None = None
    ) -> None:
        """Soft-delete an asset and its subgroups so it no longer appears in the UI, searches, graph, or agent resolution. Its unused files stay restorable for 7 days. The website of an artist goes with it for good: this needs `delete_website` and the `administer` capability. Needs the `delete` capability (role `writer`).

        `DELETE /api/v1/assets/{asset_id}`
        """
        self._call(
            "DELETE",
            f"/api/v1/assets/{_segment(asset_id)}",
            params={"delete_website": delete_website},
        )

    def read_assembly(
        self, asset_id: str, *, preview: bool | None = None, version: int | None = None
    ) -> dict[str, Any]:
        """Resolve nested placements and current approved 3D models. Preview includes review models. Version returns an exact saved snapshot.

        `GET /api/v1/assets/{asset_id}/assembly`
        """
        return _object(
            self._call(
                "GET",
                f"/api/v1/assets/{_segment(asset_id)}/assembly",
                params={"preview": preview, "version": version},
            )
        )

    def save_assembly(
        self, asset_id: str, body: SaveAssemblyRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Save an assembly version or dry-run the definition. Use stable component keys, asset IDs and GLB metres. Set expected_version to zero on creation.

        `PUT /api/v1/assets/{asset_id}/assembly`
        """
        return _object(
            self._call(
                "PUT",
                f"/api/v1/assets/{_segment(asset_id)}/assembly",
                body=_body(SaveAssemblyRequest, body),
            )
        )

    def add_asset_item(
        self, asset_id: str, body: CreateAssetItemRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Add an image or GLB to an asset or subgroup. Pin space photos with the exact GLB `camera_pin`. A new model rejects earlier pending models with the same subgroup, view and `metadata.model_id`, and keeps their `metadata.layers`, `metadata.kit` and sort order. Use only approved recipe references. Give `metadata.cameras[].label` and pinned references (`label`, `camera_pin.label`) short, distinct titles like 'Empty rear balcony wide'. Omit the asset name.

        `POST /api/v1/assets/{asset_id}/items`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/assets/{_segment(asset_id)}/items",
                body=_body(CreateAssetItemRequest, body),
            )
        )

    def create_asset_subgroup(
        self, asset_id: str, body: CreateSubgroupRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create a subgroup/state under an asset (e.g. Stadium -> Empty, Full Crowd, With Orchestra) with structured facets.

        `POST /api/v1/assets/{asset_id}/subgroups`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/assets/{_segment(asset_id)}/subgroups",
                body=_body(CreateSubgroupRequest, body),
            )
        )

    def share_asset_workspace(
        self, asset_id: str, body: ShareAssetWorkspaceRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Share an asset owned by this workspace with another workspace where you have writer or admin access. The owning workspace keeps sole edit/delete/add control.

        `POST /api/v1/assets/{asset_id}/workspaces`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/assets/{_segment(asset_id)}/workspaces",
                body=_body(ShareAssetWorkspaceRequest, body),
            )
        )

    def unshare_asset_workspace(self, asset_id: str, target_workspace_id: str) -> None:
        """Remove a shared workspace from an asset. The owning workspace cannot be removed. The owning workspace can unshare any workspace; a shared workspace can remove itself.

        `DELETE /api/v1/assets/{asset_id}/workspaces/{target_workspace_id}`
        """
        self._call(
            "DELETE",
            f"/api/v1/assets/{_segment(asset_id)}/workspaces/{_segment(target_workspace_id)}",
        )

    def update_audio_clip(
        self, audio_clip_id: str, body: UpdateAudioClipRequest | Mapping[str, Any]
    ) -> AudioClipResponse:
        """Move, trim, mute, lock, or edit metadata of one independent audio clip on the Timeline.

        `PATCH /api/v1/audio-clips/{audio_clip_id}`
        """
        return AudioClipResponse.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/audio-clips/{_segment(audio_clip_id)}",
                body=_body(UpdateAudioClipRequest, body),
            )
        )

    def delete_audio_clip(self, audio_clip_id: str) -> DeleteAudioClipResponse:
        """Remove one audio clip from a project Timeline. Does not delete the underlying audio revision or media.

        `DELETE /api/v1/audio-clips/{audio_clip_id}`
        """
        return DeleteAudioClipResponse.model_validate(
            self._call("DELETE", f"/api/v1/audio-clips/{_segment(audio_clip_id)}")
        )

    def read_calendar(
        self, *, from_date: date | None = None, to_date: date | None = None
    ) -> dict[str, Any]:
        """List projects with planned release dates, scheduled Popster publications, the timed slots of release plans (`slots`, by `scheduled_at`), and the production checklist of each listed project (`checklists`: approved, in review, and expected items per step, and the release package status).

        `GET /api/v1/calendar`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/calendar",
                params={"from_date": from_date, "to_date": to_date},
            )
        )

    def read_compute(self, *, job_id: list[str] | None = None) -> dict[str, Any]:
        """Read the private workers (paired machines), what each one can run (`options`) and does run (`enabled`), its GPUs (`hardware.gpus`, `off` when a person turned one off), the compute settings and the last 100 direct jobs with their options, state, `error` and output media IDs. Send up to 100 values of job_id to read these jobs instead, however old they are.

        `GET /api/v1/compute`
        """
        return _object(self._call("GET", "/api/v1/compute", params={"job_id": job_id}))

    def queue_compute_job(
        self, body: ComputeRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Run one operation on a trusted file on the paired machines. A public worker can also take `transcode` and `demucs`. Send options only in the field with the name of the kind. `transcode`: a video to an H.264 MP4. `stems`: lead and backing voices of a vocal stem, a tar with FLAC files. `demucs`: vocals and the rest, or drums, of a 44.1 kHz mix, a tar with WAV files. `transcribe`: JSON with segments and word times of audio or video. `align`: JSON with the time of each known word (non-commercial model). `matte_depth`: subject matte and depth map for each frame of a video or an image, a tar with PNG files. `blender` and `browser`: up to 100 consecutive frames (frame to end_frame inclusive) of a packed .blend or a web animation, one PNG for each frame. Blender always renders with Cycles. A web animation (kind browser, with the browser settings) is a zip with index.html at its root and only relative assets; it has no network. Frame N shows N / fps seconds. The page sets the time with window.__scene = {seek(seconds), ready}: seek can return a promise, and ready is an optional promise. For a full shot, use enqueue_gpu_task instead: it makes a take. No Blender Python scripts or other code runs here. Requires permission to share this file with the workspace's devices. Never rents a GPU. Read the output media ID with read_compute, and download the result or attach it to a revision within 24 hours: Scenes then deletes unused media.

        `POST /api/v1/compute/jobs`
        """
        return _object(
            self._call("POST", "/api/v1/compute/jobs", body=_body(ComputeRequest, body))
        )

    def cancel_compute_job(self, job_id: str) -> dict[str, str]:
        """Cancel a queued or running private job and revoke its lease.

        `DELETE /api/v1/compute/jobs/{job_id}`
        """
        return _object(self._call("DELETE", f"/api/v1/compute/jobs/{_segment(job_id)}"))

    def list_costs(
        self,
        *,
        project_id: str | None = None,
        shot_id: str | None = None,
        revision_id: str | None = None,
        task_id: str | None = None,
        run_id: str | None = None,
        asset_item_id: str | None = None,
        basis: Literal["computed", "billed", "credits", "included"] | None = None,
        provider: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """List cost ledger entries, newest first (kind run_overhead is the cost of a GPU run that no take carries), with filters (project, shot, revision, task, run, asset item, basis, provider, time range) and a cursor.

        `GET /api/v1/costs`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/costs",
                params={
                    "project_id": project_id,
                    "shot_id": shot_id,
                    "revision_id": revision_id,
                    "task_id": task_id,
                    "run_id": run_id,
                    "asset_item_id": asset_item_id,
                    "basis": basis,
                    "provider": provider,
                    "since": since,
                    "until": until,
                    "cursor": cursor,
                    "limit": limit,
                },
            )
        )

    def record_cost(
        self, body: RecordCostRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Record one cost in the ledger: basis (computed, billed, credits, included), amount_usd and/or credits with credit_unit, provider, model, compute seconds, and links to a project, shot, revision, task, run, or asset item. Scenes fills the project of a shot, revision, or task, and adds the amount to the revision cost or the asset item cost. Send an idempotency_key so a retry does not add a second entry.

        `POST /api/v1/costs`
        """
        return _object(
            self._call("POST", "/api/v1/costs", body=_body(RecordCostRequest, body))
        )

    def render_cost_efficiency(
        self,
        *,
        project_id: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        credit_unit: str | None = None,
    ) -> RenderEfficiencyResponse:
        """Summarize average cost per rendered minute of video by model, provider, GPU type, and native cost unit. Filter by project, time range, and credit unit.

        `GET /api/v1/costs/render-efficiency`
        """
        return RenderEfficiencyResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/costs/render-efficiency",
                params={
                    "project_id": project_id,
                    "since": since,
                    "until": until,
                    "credit_unit": credit_unit,
                },
            )
        )

    def summarize_costs(
        self,
        *,
        group_by: Literal[
            "project", "shot", "revision", "task", "run", "month", "provider", "basis"
        ]
        | None = None,
        project_id: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        credit_unit: str | None = None,
    ) -> dict[str, Any]:
        """Cost totals of the ledger grouped by project, shot, revision, task, run, month (UTC), provider, or basis: USD for each basis, the USD total, and credits for each credit unit. Filter by project, time range, and credit unit.

        `GET /api/v1/costs/summary`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/costs/summary",
                params={
                    "group_by": group_by,
                    "project_id": project_id,
                    "since": since,
                    "until": until,
                    "credit_unit": credit_unit,
                },
            )
        )

    def list_decisions(
        self,
        *,
        cursor: str | None = None,
        project_id: str | None = None,
        kind: list[
            Literal[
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
        ]
        | None = None,
        via: Literal["user", "token"] | None = None,
        limit: int | None = None,
    ) -> DecisionFeedResponse:
        """List decisions and feedback events after a cursor, oldest first. Includes approvals, rejections, selections, feedback changes, GPU events, and release decisions. actor_via tells a user from an agent token. Pass next_cursor as cursor next time.

        `GET /api/v1/decisions`
        """
        return DecisionFeedResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/decisions",
                params={
                    "cursor": cursor,
                    "project_id": project_id,
                    "kind": kind,
                    "via": via,
                    "limit": limit,
                },
            )
        )

    def list_feedback(
        self,
        *,
        project_id: str | None = None,
        status: Literal["open", "resolved", "all"] | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> FeedbackListResponse:
        """List owner feedback items in the workspace, newest first (default: open), for agents to pick up and act on. Pass next_cursor as cursor for the next page.

        `GET /api/v1/feedback`
        """
        return FeedbackListResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/feedback",
                params={
                    "project_id": project_id,
                    "status": status,
                    "cursor": cursor,
                    "limit": limit,
                },
            )
        )

    def create_feedback(
        self, body: CreateFeedbackRequest | Mapping[str, Any]
    ) -> FeedbackResponse:
        """Create a feedback comment on a project, shot, revision, or asset. Send expected_status or expected_row_version of the target revision (else asset item) to get 409 when it changed.

        `POST /api/v1/feedback`
        """
        return FeedbackResponse.model_validate(
            self._call(
                "POST", "/api/v1/feedback", body=_body(CreateFeedbackRequest, body)
            )
        )

    def reopen_feedback(
        self, feedback_id: str, body: ReopenFeedbackRequest | Mapping[str, Any]
    ) -> FeedbackResponse:
        """Open a resolved feedback item again (the fix did not solve it), with an optional note. The resolution fields are cleared; the decision log keeps the earlier resolution.

        `POST /api/v1/feedback/{feedback_id}/reopen`
        """
        return FeedbackResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/feedback/{_segment(feedback_id)}/reopen",
                body=_body(ReopenFeedbackRequest, body),
            )
        )

    def reply_feedback(
        self, feedback_id: str, body: ReplyFeedbackRequest | Mapping[str, Any]
    ) -> FeedbackReplyResponse:
        """Reply to a feedback item, for example to answer a question of the owner or to say what the next take changes. The reply names the token.

        `POST /api/v1/feedback/{feedback_id}/replies`
        """
        return FeedbackReplyResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/feedback/{_segment(feedback_id)}/replies",
                body=_body(ReplyFeedbackRequest, body),
            )
        )

    def resolve_feedback(
        self, feedback_id: str, body: ResolveFeedbackRequest | Mapping[str, Any]
    ) -> FeedbackResponse:
        """Mark an owner feedback item resolved with an explanation and optional new revision ID.

        `POST /api/v1/feedback/{feedback_id}/resolve`
        """
        return FeedbackResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/feedback/{_segment(feedback_id)}/resolve",
                body=_body(ResolveFeedbackRequest, body),
            )
        )

    def list_gpu_approvals(
        self,
        *,
        state: Literal["open", "selected", "draining", "ended", "revoked"]
        | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        provider: Literal[
            "vast", "hyperai", "colab", "cloudrun", "higgsfield", "veo", "simulated"
        ]
        | None = None,
        active: bool | None = None,
    ) -> GpuApprovalListResponse:
        """List owner approvals for paid GPU and hosted work, newest first. Pass next_cursor as cursor for the next page.

        `GET /api/v1/gpu/approvals`
        """
        return GpuApprovalListResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/gpu/approvals",
                params={
                    "state": state,
                    "cursor": cursor,
                    "limit": limit,
                    "provider": provider,
                    "active": active,
                },
            )
        )

    def grant_gpu_approval(
        self, body: GrantApprovalRequest | Mapping[str, Any]
    ) -> GpuApprovalResponse:
        """Permit paid GPU or hosted work on one provider target. Assign shots with task_ids; mode `selected` stops after them. A hosted target takes assigned shots only. Needs the `approve_gpu` capability (role `writer`).

        `POST /api/v1/gpu/approvals`
        """
        return GpuApprovalResponse.model_validate(
            self._call(
                "POST", "/api/v1/gpu/approvals", body=_body(GrantApprovalRequest, body)
            )
        )

    def read_gpu_approval(self, approval_id: str) -> GpuApprovalResponse:
        """Return one GPU approval with its state, its servers and the last launch report.

        `GET /api/v1/gpu/approvals/{approval_id}`
        """
        return GpuApprovalResponse.model_validate(
            self._call("GET", f"/api/v1/gpu/approvals/{_segment(approval_id)}")
        )

    def stop_gpu_approval(
        self, approval_id: str, body: StopApprovalRequest | Mapping[str, Any]
    ) -> GpuApprovalResponse:
        """Stop the work of an approval after its assigned shots, after its active shots, or now. `now` revokes the approval and removes its servers. Needs the `approve_gpu` capability (role `writer`).

        `POST /api/v1/gpu/approvals/{approval_id}/stop`
        """
        return GpuApprovalResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/gpu/approvals/{_segment(approval_id)}/stop",
                body=_body(StopApprovalRequest, body),
            )
        )

    def read_provider_balances(self) -> ProviderBalanceListResponse:
        """Return the latest balance or credits of each provider, with the time it was read.

        `GET /api/v1/gpu/balances`
        """
        return ProviderBalanceListResponse.model_validate(
            self._call("GET", "/api/v1/gpu/balances")
        )

    def refresh_provider_balances(self) -> BalanceRefreshReceipt:
        """Ask gpugen to read every provider balance now. New readings arrive within a few seconds.

        `POST /api/v1/gpu/balances/refresh`
        """
        return BalanceRefreshReceipt.model_validate(
            self._call("POST", "/api/v1/gpu/balances/refresh")
        )

    def list_gpu_tasks(
        self,
        *,
        state: list[str] | None = None,
        project_id: str | None = None,
        backend: Literal["h3", "higgsfield", "veo", "blender", "image", "browser"]
        | None = None,
        needs_package: bool | None = None,
        limit: int | None = None,
    ) -> GpuTaskListResponse:
        """List generation tasks, newest first, by state, project, or backend. needs_package=true gives the shots that wait for a new package because an input changed.

        `GET /api/v1/gpu/queue`
        """
        return GpuTaskListResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/gpu/queue",
                params={
                    "state": state,
                    "project_id": project_id,
                    "backend": backend,
                    "needs_package": needs_package,
                    "limit": limit,
                },
            )
        )

    def enqueue_gpu_task(
        self, body: EnqueueGpuTaskRequest | Mapping[str, Any]
    ) -> EnqueueResponse:
        """Add a shot generation task (payload schema scenes.generation-task/v1). Send initial_state=paused to keep the task paused until resumed. Send draft=true for a cheap draft: an approval of its take queues the full version. Scenes refuses a second draft of a package that has one open or approved. An h3 task needs a passing review or an override for its package_sha256. All asset and revision references must be approved (409 otherwise; ask the owner to approve them first). Tasks without a rental: model chromium renders a web animation (backend browser, files bundle.zip), blender-cycles with render.mode private renders a scene, and backend image makes a picture for a shot or an asset. They run on the paired private workers and need no approval. Send an idempotency_key so a retry does not add a second task.

        `POST /api/v1/gpu/queue`
        """
        return EnqueueResponse.model_validate(
            self._call(
                "POST", "/api/v1/gpu/queue", body=_body(EnqueueGpuTaskRequest, body)
            )
        )

    def set_gpu_draft(
        self, body: SetGpuDraftRequest | Mapping[str, Any]
    ) -> GpuTaskListResponse:
        """Turn draft mode on or off for queued or paused shots. A draft is a cheap version of the same package. When the owner approves its take, Scenes queues the full version. Read draft_mode for what a draft is and draft_blocker for why a shot cannot be one. The reviewed package stays unchanged.

        `POST /api/v1/gpu/queue/draft`
        """
        return GpuTaskListResponse.model_validate(
            self._call(
                "POST", "/api/v1/gpu/queue/draft", body=_body(SetGpuDraftRequest, body)
            )
        )

    def move_gpu_tasks(
        self, body: MoveGpuTasksRequest | Mapping[str, Any]
    ) -> GpuTaskListResponse:
        """Move queued or paused generation tasks, or pin queued tasks to an active approval. An explicit assignment to Higgsfield routes compatible shots to their hosted model. Returns the queued tasks in claim order.

        `POST /api/v1/gpu/queue/move`
        """
        return GpuTaskListResponse.model_validate(
            self._call(
                "POST", "/api/v1/gpu/queue/move", body=_body(MoveGpuTasksRequest, body)
            )
        )

    def set_gpu_resolution(
        self, body: SetGpuResolutionRequest | Mapping[str, Any]
    ) -> GpuTaskListResponse:
        """Set the resolution of queued or paused shots, or the full version of a draft that waits for its review. Read resolution_options of each task. Return incompatible pins and hosted shots with a higher price to Waiting. The reviewed package stays unchanged.

        `POST /api/v1/gpu/queue/resolution`
        """
        return GpuTaskListResponse.model_validate(
            self._call(
                "POST",
                "/api/v1/gpu/queue/resolution",
                body=_body(SetGpuResolutionRequest, body),
            )
        )

    def read_gpu_task(self, task_id: str) -> GpuTaskResponse:
        """Return one generation task with its state, attempts, error, run, and take.

        `GET /api/v1/gpu/queue/{task_id}`
        """
        return GpuTaskResponse.model_validate(
            self._call("GET", f"/api/v1/gpu/queue/{_segment(task_id)}")
        )

    def update_gpu_task(
        self, task_id: str, body: UpdateGpuTaskRequest | Mapping[str, Any]
    ) -> GpuTaskResponse:
        """Change the priority, set provider_override for a queued H3 task (null restores the package defaults), pause or resume a shot in the shared queue or a render on private workers, cancel a task, return an unstarted claim to Waiting with its current release_lease_id, or drop the need for a new package with dismiss_rebuild=true.

        `PATCH /api/v1/gpu/queue/{task_id}`
        """
        return GpuTaskResponse.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/gpu/queue/{_segment(task_id)}",
                body=_body(UpdateGpuTaskRequest, body),
            )
        )

    def requeue_gpu_task(
        self, task_id: str, *, pay_again: bool | None = None
    ) -> EnqueueResponse:
        """Put a cancelled or failed generation task back at the bottom of Waiting with the same package. Scenes keeps the original task in history. A failed task returns only on this request. An unconfirmed task can have a paid job, so ask the owner before you set pay_again. Repeated requests return the same replacement.

        `POST /api/v1/gpu/queue/{task_id}/requeue`
        """
        return EnqueueResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/gpu/queue/{_segment(task_id)}/requeue",
                params={"pay_again": pay_again},
            )
        )

    def list_gpu_runs(
        self,
        *,
        state: list[
            Literal[
                "creating", "create_uncertain", "running", "closing", "closed", "failed"
            ]
        ]
        | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> GpuRunListResponse:
        """List paid runs and hosted job batches, newest first: provider, GPUs, price, approval, state, and cost. Pass next_cursor as cursor for the next page.

        `GET /api/v1/gpu/runs`
        """
        return GpuRunListResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/gpu/runs",
                params={"state": state, "cursor": cursor, "limit": limit},
            )
        )

    def read_gpu_run(self, run_id: str) -> GpuRunDetailResponse:
        """Return one run with its tasks and instances.

        `GET /api/v1/gpu/runs/{run_id}`
        """
        return GpuRunDetailResponse.model_validate(
            self._call("GET", f"/api/v1/gpu/runs/{_segment(run_id)}")
        )

    def stop_gpu_server(
        self, run_id: str, body: StopRunRequest | Mapping[str, Any]
    ) -> GpuRunResponse:
        """Remove one server of a race start. With replace, the executor starts another offer on another machine; without it, the approval starts one server fewer. Needs the `approve_gpu` capability (role `writer`).

        `POST /api/v1/gpu/runs/{run_id}/stop`
        """
        return GpuRunResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/gpu/runs/{_segment(run_id)}/stop",
                body=_body(StopRunRequest, body),
            )
        )

    def read_gpu_status(
        self, *, task_limit: int | None = None, task_offset: int | None = None
    ) -> GpuStatusResponse:
        """Return GPU instances with telemetry, open and recent tasks, recent runs, active approvals, and provider balances.

        `GET /api/v1/gpu/status`
        """
        return GpuStatusResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/gpu/status",
                params={"task_limit": task_limit, "task_offset": task_offset},
            )
        )

    def list_popster_channels(self) -> dict[str, Any]:
        """List channels configured in the connected Popster workspace.

        `GET /api/v1/integrations/popster/channels`
        """
        return _object(self._call("GET", "/api/v1/integrations/popster/channels"))

    def sync_popster_status(self) -> dict[str, Any]:
        """Sync published and scheduled post statuses from Popster into Scenes.

        `POST /api/v1/integrations/popster/sync`
        """
        return _object(self._call("POST", "/api/v1/integrations/popster/sync"))

    def list_jobs(
        self,
        *,
        kind: Literal[
            "popster_publish",
            "popster_withdraw",
            "media_derivatives",
            "audio_preview",
            "vocal_stem",
            "music_master",
            "model_proxy",
            "frame_assembly",
        ]
        | None = None,
        state: Literal["queued", "running", "done", "failed", "cancelled"]
        | None = None,
        project_id: str | None = None,
        revision_id: str | None = None,
        media_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """List durable jobs, newest first, with filters (kind, state, project, revision, media) and a cursor.

        `GET /api/v1/jobs`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/jobs",
                params={
                    "kind": kind,
                    "state": state,
                    "project_id": project_id,
                    "revision_id": revision_id,
                    "media_id": media_id,
                    "cursor": cursor,
                    "limit": limit,
                },
            )
        )

    def read_job(self, job_id: str) -> dict[str, Any]:
        """Read one durable job (Popster publication or media previews): state, attempts, last error, next run time, and result.

        `GET /api/v1/jobs/{job_id}`
        """
        return _object(self._call("GET", f"/api/v1/jobs/{_segment(job_id)}"))

    def retry_job(self, job_id: str) -> dict[str, Any]:
        """Retry a failed or cancelled job. Retrying a Popster publication sends work externally and requires `publish` and explicit owner authorization.

        `POST /api/v1/jobs/{job_id}/retry`
        """
        return _object(self._call("POST", f"/api/v1/jobs/{_segment(job_id)}/retry"))

    def read_me(self) -> dict[str, Any]:
        """Return the current user, the role, the capabilities that the caller has in the active workspace, the minimum role of each capability, and the workspaces of the user. Check `capabilities` before an action: a call without the capability gets 403.

        `GET /api/v1/me`
        """
        return _object(self._call("GET", "/api/v1/me"))

    def find_media(
        self, *, sha256: str, include_superseded: bool | None = None
    ) -> MediaListOut:
        """Find live media of this workspace by SHA-256 (64 lowercase hex characters). Use it before an upload to reuse a file that Scenes has. Files of superseded asset items come only with `include_superseded`.

        `GET /api/v1/media`
        """
        return MediaListOut.model_validate(
            self._call(
                "GET",
                "/api/v1/media",
                params={"sha256": sha256, "include_superseded": include_superseded},
            )
        )

    def create_media_upload(
        self, body: InitUploadRequest | Mapping[str, Any]
    ) -> UploadSessionOut:
        """Start a chunked HTTP PUT upload for a large file (up to 5 GiB). Returns upload_url and part_bytes.

        `POST /api/v1/media/uploads`
        """
        return UploadSessionOut.model_validate(
            self._call(
                "POST", "/api/v1/media/uploads", body=_body(InitUploadRequest, body)
            )
        )

    def read_media(self, media_id: str) -> MediaOut:
        """Return metadata for one media object.

        `GET /api/v1/media/{media_id}`
        """
        return MediaOut.model_validate(
            self._call("GET", f"/api/v1/media/{_segment(media_id)}")
        )

    def read_media_frames(self, media_id: str) -> dict[str, Any]:
        """Read the filmstrip of a video: frames at 10, 30, 50, 70, and 90 percent of its duration, each with its time and image URL, and `last_frame_url`, the full-size PNG of the last frame (for a next start frame). Scenes makes the frames after the upload; a read makes missing frames.

        `GET /api/v1/media/{media_id}/frames`
        """
        return _object(self._call("GET", f"/api/v1/media/{_segment(media_id)}/frames"))

    def read_project_performance(
        self,
        *,
        project_id: str | None = None,
        history: bool | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """Read the audience results of published posts from Popster: per project and per publication, the latest metrics (views, reach, reactions, comments, shares, saves, link_clicks, watch_time, as each network gives them), the change in the last 1 and 7 days, and with `history` the stored snapshots. A missing metric is absent, not zero.

        `GET /api/v1/performance`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/performance",
                params={"project_id": project_id, "history": history, "limit": limit},
            )
        )

    def list_projects(
        self,
        *,
        status: Literal["idea", "in_progress", "ready", "completed", "discarded"]
        | None = None,
        kind: Literal["music_video", "short_film", "movie", "custom"] | None = None,
        search: str | None = None,
        bookmarked_only: bool | None = None,
        hide_completed_after_days: int | None = None,
        limit: int | None = None,
        offset: int | None = None,
        checklists: bool | None = None,
    ) -> dict[str, Any]:
        """List projects in Home board order with optional status, kind, bookmarked filter, a filter that hides completed projects without a recent change, and offset pagination. Search matches all words across title, version label, slug, summary and tags, best matches first. Each item gives `title` (the song title), `version_label`, `display_title` (use it to name the project), `version_of` (the original of a version), and `version_count`. With `checklists`, also give the production checklist of each listed project (as `read_calendar` gives it).

        `GET /api/v1/projects`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/projects",
                params={
                    "status": status,
                    "kind": kind,
                    "search": search,
                    "bookmarked_only": bookmarked_only,
                    "hide_completed_after_days": hide_completed_after_days,
                    "limit": limit,
                    "offset": offset,
                    "checklists": checklists,
                },
            )
        )

    def create_project(
        self, body: CreateProjectRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create a new creative project in the workspace. Keep a version label (Live, Radio Edit) out of `title`: send it as `version_label`. To make a version of an existing song with its artists, brief, and lyrics, use create_project_version.

        `POST /api/v1/projects`
        """
        return _object(
            self._call(
                "POST", "/api/v1/projects", body=_body(CreateProjectRequest, body)
            )
        )

    def read_project(
        self,
        project_id: str,
        *,
        include: list[
            Literal[
                "overview",
                "shots",
                "revisions",
                "timing",
                "feedback",
                "asset_links",
                "asset_items",
                "audio_clips",
            ]
        ]
        | None = None,
        revision_limit: int | None = None,
        feedback_limit: int | None = None,
        include_superseded: bool | None = None,
    ) -> ProjectDetailResponse:
        """Read a project. Without `include`, the answer is a compact summary: the project fields, its versions, the current timing without cues, and `overview` (stages with their current revisions, what waits for review, each shot with the state of its take and start frame, open feedback, and linked assets). `include` names full sections instead: `overview`, `shots` (all shot fields), `revisions` (list items, newest first), `timing` (cues, words, beats), `feedback` (open and resolved, with replies), `asset_links` (bindings and their assets), `asset_items` (also the items of each binding), `audio_clips`. Name only what you need. `revision_limit` and `feedback_limit` bound two sections; a `*_next_cursor` that is not null continues in `scenes_list_revisions` or `scenes_list_feedback` (status `all`). Recipes, texts, notes, and agent remarks are in `scenes_read_revision` and `scenes_list_revisions`. `include_superseded` adds the replaced assets and items that a finished project still binds.

        `GET /api/v1/projects/{project_id}`
        """
        return ProjectDetailResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}",
                params={
                    "include": include,
                    "revision_limit": revision_limit,
                    "feedback_limit": feedback_limit,
                    "include_superseded": include_superseded,
                },
            )
        )

    def update_project(
        self, project_id: str, body: UpdateProjectRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Update project metadata (a JSON merge patch: objects merge, null removes a key), stages, release date, status, or the version link. A status of ready, completed, or discarded needs the `decide` capability; a change of `published_public`, `coming_soon`, or `uncredited_artist_ids` needs the `publish` capability. Leaving `in_progress` releases the media of rejected non-music revisions; the files stay restorable for 7 days. `version_of_project_id` makes the project a version of an original (it needs a `version_label`; 409 when the target is a version, the project has versions, or another version has the label); `clear_version_of` removes the link and keeps the label; `version_label: ""` clears the label of a project without a link.

        `PATCH /api/v1/projects/{project_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/projects/{_segment(project_id)}",
                body=_body(UpdateProjectRequest, body),
            )
        )

    def delete_project(self, project_id: str) -> None:
        """Delete a project with its shots, revisions, and feedback. Its files stay restorable for 7 days. Needs the `delete` capability (role `writer`).

        `DELETE /api/v1/projects/{project_id}`
        """
        self._call("DELETE", f"/api/v1/projects/{_segment(project_id)}")

    def bind_project_asset(
        self, project_id: str, body: BindProjectAssetRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Bind an asset to a project or shot. Shot bindings replace all project bindings for that asset. Pin approved, usable items in order or choose a subgroup to include it and its ancestors. Omitting both gives base items only.

        `POST /api/v1/projects/{project_id}/assets`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/assets",
                body=_body(BindProjectAssetRequest, body),
            )
        )

    def list_audio_clips(self, project_id: str) -> AudioClipListResponse:
        """List all independent movable audio clips on a project Timeline, ordered by track and start time.

        `GET /api/v1/projects/{project_id}/audio-clips`
        """
        return AudioClipListResponse.model_validate(
            self._call("GET", f"/api/v1/projects/{_segment(project_id)}/audio-clips")
        )

    def create_audio_clip(
        self, project_id: str, body: CreateAudioClipRequest | Mapping[str, Any]
    ) -> AudioClipResponse:
        """Place an independent movable audio clip on a project Timeline track at `start_s`. Pass `media_id` or a `revision_id` with audio media.

        `POST /api/v1/projects/{project_id}/audio-clips`
        """
        return AudioClipResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/audio-clips",
                body=_body(CreateAudioClipRequest, body),
            )
        )

    def bulk_upsert_audio_clips(
        self, project_id: str, body: BulkAudioClipsRequest | Mapping[str, Any]
    ) -> BulkAudioClipsResponse:
        """Create, move, trim, or delete up to 500 independent audio clips on a project Timeline in one atomic transaction. Items without `id` create clips (requiring `start_s` and `media_id` or `revision_id`); items with `id` update only sent fields.

        `POST /api/v1/projects/{project_id}/audio-clips/bulk`
        """
        return BulkAudioClipsResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/audio-clips/bulk",
                body=_body(BulkAudioClipsRequest, body),
            )
        )

    def read_cut(
        self,
        project_id: str,
        *,
        include: list[
            Literal["timing", "revisions", "current_revisions", "audio_clips"]
        ]
        | None = None,
        revision_limit: int | None = None,
    ) -> CutResponse:
        """Read the cut of a project: fps, the project look, the audio master with its duration, the proxy edit render, the current timing without cues, and each shot in time order with its cut fields (effects), reel camera keyframes, the take that the Timeline shows (`take`), and the source of a render (`edit`). `include` adds sections: `timing` (cues, words, beats), `revisions` (list items of the shot, edit, and music revisions that are not rejected, newest first, at most `revision_limit`; `revisions_next_cursor` continues in scenes_list_revisions), `current_revisions` (the chosen takes, edit sources, reel overrides, and proxy not already in the revisions page), `audio_clips`. Recipes are in scenes_read_revision and scenes_list_revisions.

        `GET /api/v1/projects/{project_id}/cut`
        """
        return CutResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/cut",
                params={"include": include, "revision_limit": revision_limit},
            )
        )

    def request_music_master(self, project_id: str) -> MusicMasterResponse:
        """Get the master comparison (profile light-balanced-v2) of the selected approved song take of a music video, or queue it. Scenes queues it on each take approval; use this route for a take approved before that or after a failed job.

        `POST /api/v1/projects/{project_id}/music-master`
        """
        return MusicMasterResponse.model_validate(
            self._call("POST", f"/api/v1/projects/{_segment(project_id)}/music-master")
        )

    def publish_project_to_popster(
        self, project_id: str, body: PublishToPopsterRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """With explicit owner authorization, queue an approved revision in Popster. An existing package must be approved. Scenes applies workspace channels and artist collaborators. The main video can make the project public. Timing uses `scheduled_at`, then `publish_now`, then the plan slot or planned release day. Repeats return the open job or existing publication. Track jobs with scenes_read_job. Needs the `publish` capability: role `admin` unless the workspace setting `publish_role` gives another role.

        `POST /api/v1/projects/{project_id}/publish-popster`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/publish-popster",
                body=_body(PublishToPopsterRequest, body),
            )
        )

    def read_project_references(
        self, project_id: str, *, include_superseded: bool | None = None
    ) -> ProjectReferencesResponse:
        """Trace project and shot bindings, including inherited, missing and unusable pins. `made_with` lists live revisions that used each reference, including unbound items. Replaced items come only with `include_superseded`. For generation use scenes_resolve_project_assets.

        `GET /api/v1/projects/{project_id}/references`
        """
        return ProjectReferencesResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/references",
                params={"include_superseded": include_superseded},
            )
        )

    def replace_project_reference(
        self, project_id: str, body: ReplaceReferenceRequest | Mapping[str, Any]
    ) -> ReplaceReferenceResponse:
        """Replace item_id with replacement_item_id (an approved item of the same asset), or remove item_id when replacement_item_id is null, in every project and shot binding of the project that gives or pins it. A binding without pins changes to pins; a binding without items is removed. The answer gives made_with: the live work that used the old item. Make it again if necessary.

        `POST /api/v1/projects/{project_id}/references/replace`
        """
        return ReplaceReferenceResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/references/replace",
                body=_body(ReplaceReferenceRequest, body),
            )
        )

    def read_release(self, project_id: str) -> dict[str, Any]:
        """Read the release of a project: the release package with its owner decision, the release plan, the distribution fields, the public slug, and `publishing`: the workspace channel tags and the account handles of the project artists by network (the collaborators of each post).

        `GET /api/v1/projects/{project_id}/release`
        """
        return _object(
            self._call("GET", f"/api/v1/projects/{_segment(project_id)}/release")
        )

    def update_distribution(
        self, project_id: str, body: DistributionRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Record the store release of a project (DistroKid): distributor, UPC (12 or 13 digits with a correct check digit), ISRC (CC-XXX-YY-NNNNN), store release date, submitted and live dates, verified store links, the album page URL (for example the DistroKid HyperFollow page), and notes. Scenes sends nothing to a store. Store links of a public release show on the public site.

        `PATCH /api/v1/projects/{project_id}/release/distribution`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/projects/{_segment(project_id)}/release/distribution",
                body=_body(DistributionRequest, body),
            )
        )

    def submit_release_package(
        self, project_id: str, body: ReleasePackageRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Submit the release package of a project for owner review: titles (main video, Pinterest, one per Reel), description, tags, post text, caption files, the tagged MP3, cover and thumbnail media, upload settings, sources, per-network overrides, and the source credits that the public release page lists. An agent with a build tool can send its result as `manifest`; Scenes takes the fields that the request does not send from it. Each change puts the package back in review.

        `PUT /api/v1/projects/{project_id}/release/package`
        """
        return _object(
            self._call(
                "PUT",
                f"/api/v1/projects/{_segment(project_id)}/release/package",
                body=_body(ReleasePackageRequest, body),
            )
        )

    def update_release_package(
        self, project_id: str, body: ReleasePackagePatch | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Change some text fields of the stored release package: titles (main, pinterest, reels) and upload settings merge key by key; description, tags, post_text, and credits replace. Send expected_version (409 when the package changed). A change puts the package back in review; a patch that changes nothing keeps the version.

        `PATCH /api/v1/projects/{project_id}/release/package`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/projects/{_segment(project_id)}/release/package",
                body=_body(ReleasePackagePatch, body),
            )
        )

    def review_release_package(
        self, project_id: str, body: ReviewPackageRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Record the owner decision on the release package (approved, rejected, or review). A publication needs an approved package when the project has one. An approval moves an idea or in_progress project to ready. Needs the `decide` capability (role `writer`).

        `POST /api/v1/projects/{project_id}/release/package/review`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/release/package/review",
                body=_body(ReviewPackageRequest, body),
            )
        )

    def read_release_plan(self, project_id: str) -> dict[str, Any]:
        """Read each publication's slot time, state, `allowed_transitions` and nearby publications. A sent slot is already in Popster. Check `popster_stage` for pending owner review, rejection, draft or release.

        `GET /api/v1/projects/{project_id}/release/plan`
        """
        return _object(
            self._call("GET", f"/api/v1/projects/{_segment(project_id)}/release/plan")
        )

    def plan_release(
        self, project_id: str, body: PlanReleaseRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Set the release date and plan Scenes slots for the main video and Reels. By default this leaves Popster untouched. Only with explicit owner authorization and `publish`, set `schedule: true` to send ready posts and move unsent Popster posts. Check `schedule` for per-slot outcomes.

        `POST /api/v1/projects/{project_id}/release/plan`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/release/plan",
                body=_body(PlanReleaseRequest, body),
            )
        )

    def check_release_readiness(self, project_id: str) -> dict[str, Any]:
        """Check project, main video and Reel readiness. Errors block the target. Warnings include missing artist accounts for collaborators. `popster_stage` tracks Popster review separately.

        `GET /api/v1/projects/{project_id}/release/readiness`
        """
        return _object(
            self._call(
                "GET", f"/api/v1/projects/{_segment(project_id)}/release/readiness"
            )
        )

    def read_reel_times(
        self,
        project_id: str,
        *,
        day0: date | None = None,
        revision_ids: list[str] | None = None,
    ) -> ReelTimesResponse:
        """Return the default times of Reels when the main video goes out on `day0` (default: the planned release date; a day in the workspace release time zone): the Reels in the given order (`revision_ids`) on day 2, 4, 6, ... at a stable minute of the workspace release window, the rule of plan_release. Changes nothing.

        `GET /api/v1/projects/{project_id}/release/reel-times`
        """
        return ReelTimesResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/release/reel-times",
                params={"day0": day0, "revision_ids": revision_ids},
            )
        )

    def schedule_release(self, project_id: str) -> PlanReleaseResponse:
        """Send ready planned slots to Popster at their existing times with explicit owner authorization. Already queued or sent slots stay. Check `schedule` for each outcome and any readiness errors. Needs the `publish` capability: role `admin` unless the workspace setting `publish_role` gives another role.

        `POST /api/v1/projects/{project_id}/release/schedule`
        """
        return PlanReleaseResponse.model_validate(
            self._call(
                "POST", f"/api/v1/projects/{_segment(project_id)}/release/schedule"
            )
        )

    def resolve_project_assets(
        self, project_id: str, *, shot_id: str | None = None
    ) -> dict[str, Any]:
        """Get generation references for a project or `shot_id`, including linked assets. Use only `approved_items` and follow `use_for`, `avoid_for` and `role_note`. Pending items need owner approval. Skip `unavailable_pins`. Shot bindings override project bindings per asset. Pins set the order. Without pins, items run from subgroup to base.

        `GET /api/v1/projects/{project_id}/resolve-assets`
        """
        return _object(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/resolve-assets",
                params={"shot_id": shot_id},
            )
        )

    def read_revision_details(
        self, project_id: str, *, revision_id: list[str] | None = None
    ) -> RevisionContextListResponse:
        """Return revisions of one project with recipe, text, references, and remarks.

        `GET /api/v1/projects/{project_id}/revision-details`
        """
        return RevisionContextListResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/revision-details",
                params={"revision_id": revision_id},
            )
        )

    def list_revisions(
        self,
        project_id: str,
        *,
        stage: str | None = None,
        shot_id: str | None = None,
        status: Literal["draft", "review", "approved", "rejected"] | None = None,
        revision_kind: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> RevisionListResponse:
        """List the revisions of a project, newest first, with media and files. Filter by stage, shot, status, or kind. Pass next_cursor as cursor for the next page.

        `GET /api/v1/projects/{project_id}/revisions`
        """
        return RevisionListResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/revisions",
                params={
                    "stage": stage,
                    "shot_id": shot_id,
                    "status": status,
                    "revision_kind": revision_kind,
                    "cursor": cursor,
                    "limit": limit,
                },
            )
        )

    def create_revision(
        self, project_id: str, body: CreateRevisionRequest | Mapping[str, Any]
    ) -> CreateRevisionResponse:
        """Submit work for owner review with its recipe, approved references and optional files. Submitting timing, storyboard or board panel work for review rejects earlier pending versions of the same output. Retry the same body with the same `idempotency_key` to prevent duplicates. For ScenesRecorder or the prompter, set `revision_kind` to `script` and put timed Markdown with `Say:` and `Show:` in `text_content`. See https://scenes.run/docs/recording-scripts.md for the format.

        `POST /api/v1/projects/{project_id}/revisions`
        """
        return CreateRevisionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/revisions",
                body=_body(CreateRevisionRequest, body),
            )
        )

    def upsert_shot(
        self, project_id: str, body: UpsertShotRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create a shot by code (e.g. S01), or change only the sent fields of an existing shot. Fields that are not sent keep their values.

        `POST /api/v1/projects/{project_id}/shots`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/shots",
                body=_body(UpsertShotRequest, body),
            )
        )

    def bulk_upsert_shots(
        self, project_id: str, body: BulkShotsRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Create or change up to 500 shots by code in one transaction. Each shot changes only its sent fields; fields that are not sent keep their values (for example the owner's reel camera keyframes). Codes must not repeat.

        `POST /api/v1/projects/{project_id}/shots/bulk`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/shots/bulk",
                body=_body(BulkShotsRequest, body),
            )
        )

    def sync_project_shot_audio(
        self, project_id: str, body: SyncProjectShotAudioRequest | Mapping[str, Any]
    ) -> SyncProjectShotAudioResponse:
        """Sync project reference audio on undecided (draft or review) video takes of a project or one `shot_id`. Video packets stay the same. In `model` mode, submit media with model audio to replace a take that has reference audio.

        `POST /api/v1/projects/{project_id}/sync-shot-audio`
        """
        return SyncProjectShotAudioResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/sync-shot-audio",
                body=_body(SyncProjectShotAudioRequest, body),
            )
        )

    def upsert_project_timing(
        self, project_id: str, body: TimingUpsertRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Push timing changes. Read the current timing first, start from its cues to preserve owner edits, and send its `row_version` as `expected_row_version`. Omitted fields stay. Changes add a version by default. `in_place` updates the current one. Unchanged lines keep `verified`; the owner must check changed and new ones. `verified: true` and `set_verified: true` require `decide`.

        `PUT /api/v1/projects/{project_id}/timing`
        """
        return _object(
            self._call(
                "PUT",
                f"/api/v1/projects/{_segment(project_id)}/timing",
                body=_body(TimingUpsertRequest, body),
            )
        )

    def verify_project_timing(
        self, project_id: str, body: VerifyTimingRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Mark the current timing and all its lines as verified, or remove the mark of the timing. Verifying settles the timing records in review. Give the `row_version` of the timing that was checked; another one gives 409. Needs the `decide` capability (role `writer`).

        `POST /api/v1/projects/{project_id}/timing/verify`
        """
        return _object(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/timing/verify",
                body=_body(VerifyTimingRequest, body),
            )
        )

    def list_timing_versions(self, project_id: str) -> dict[str, Any]:
        """List the timing versions of a project, newest first, with counts, the verified mark, and who pushed each one.

        `GET /api/v1/projects/{project_id}/timing/versions`
        """
        return _object(
            self._call(
                "GET", f"/api/v1/projects/{_segment(project_id)}/timing/versions"
            )
        )

    def read_timing_version(self, project_id: str, version: int) -> dict[str, Any]:
        """Read one full timing version of a project by its number.

        `GET /api/v1/projects/{project_id}/timing/versions/{version}`
        """
        return _object(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/timing/versions/{_segment(version)}",
            )
        )

    def create_project_version(
        self, project_id: str, body: CreateProjectVersionRequest | Mapping[str, Any]
    ) -> ProjectVersionResponse:
        """Create an alternate recording linked to the original song. Put the variant in `version_label` (unique per family). `carry` defaults to artist bindings and approved brief and lyrics, submitted again for owner review. The new project starts without music or a release plan.

        `POST /api/v1/projects/{project_id}/versions`
        """
        return ProjectVersionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/versions",
                body=_body(CreateProjectVersionRequest, body),
            )
        )

    def request_vocal_stem(
        self, project_id: str, body: VocalStemRequest | Mapping[str, Any]
    ) -> VocalStemResponse:
        """Get a saved vocal stem for the current Timeline master or queue the separation on a worker. Repeated requests for the same master reuse its open job.

        `POST /api/v1/projects/{project_id}/vocal-stem`
        """
        return VocalStemResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/projects/{_segment(project_id)}/vocal-stem",
                body=_body(VocalStemRequest, body),
            )
        )

    def update_release_slot(
        self, slot_id: str, body: UpdateSlotRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Move one publication of a release plan (`scheduled_at` with a time zone), or set it to publish at once (`publish_now`). A slot that Popster has and did not send (state sent, `reschedule` in allowed_transitions) moves in Popster too; this needs the `publish` capability (else 403). A queued slot, or one with a post that Popster sent, cannot change (409).

        `PATCH /api/v1/release-slots/{slot_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/release-slots/{_segment(slot_id)}",
                body=_body(UpdateSlotRequest, body),
            )
        )

    def delete_release_slot(self, slot_id: str) -> None:
        """Remove one publication from a release plan. A slot that Popster has and did not send (state sent, `withdraw` in allowed_transitions) also leaves Popster: Scenes deletes the Popster publication, so the revision can go to Popster again later. This needs the `publish` capability (else 403). A queued slot, or one with a post that Popster sent, stays (409).

        `DELETE /api/v1/release-slots/{slot_id}`
        """
        self._call("DELETE", f"/api/v1/release-slots/{_segment(slot_id)}")

    def list_reports(
        self,
        *,
        view: Literal["mine", "issues", "features", "search"] | None = None,
        q: str | None = None,
        report_id: str | None = None,
        issue_id: str | None = None,
        offset: int | None = None,
    ) -> ReportListResponse:
        """List your product reports or read one with report_id. Use view=search with short, non-sensitive keywords in q for help and known issues. For security use view=mine without search. Check agent_policy before submitting. Use view=issues or features to browse. For project comments use scenes_list_feedback.

        `GET /api/v1/reports`
        """
        return ReportListResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/reports",
                params={
                    "view": view,
                    "q": q,
                    "report_id": report_id,
                    "issue_id": issue_id,
                    "offset": offset,
                },
            )
        )

    def submit_report(
        self, body: SubmitReportRequest | Mapping[str, Any]
    ) -> ProductReport:
        """Send a private product report or reply. For security, use kind=security and skip search, matching, AI and GitHub. Check agent_policy with scenes_list_reports first. Respect never. For ask, show the exact text and set confirmed only after explicit approval. Omit secrets and project content. Use report_id with body to reply, or issue_id to follow a non-security issue.

        `POST /api/v1/reports`
        """
        return ProductReport.model_validate(
            self._call("POST", "/api/v1/reports", body=_body(SubmitReportRequest, body))
        )

    def wait_for_review(
        self,
        *,
        cursor: str | None = None,
        project_id: list[str] | None = None,
        shot_id: list[str] | None = None,
        revision_id: list[str] | None = None,
        asset_item_id: list[str] | None = None,
        timeout_s: float | None = None,
        limit: int | None = None,
    ) -> ReviewWaitResponse:
        """Wait up to 25 seconds for user comments, review decisions, or a change of a queued package. gpu_task invalidated: an input was refused or replaced, so build a new package of the shot. gpu_task restored: the package is back in the queue. Target IDs match any named project (ID or slug), shot, revision, or asset item. Omit targets for the workspace. Omit cursor to start at the current position. Use timeout_s=0 to get a checkpoint or check without waiting. Pass next_cursor with the same targets; drain has_more pages before waiting again.

        `GET /api/v1/reviews/wait`
        """
        return ReviewWaitResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/reviews/wait",
                params={
                    "cursor": cursor,
                    "project_id": project_id,
                    "shot_id": shot_id,
                    "revision_id": revision_id,
                    "asset_item_id": asset_item_id,
                    "timeout_s": timeout_s,
                    "limit": limit,
                },
            )
        )

    def read_revision(self, revision_id: str) -> RevisionDetailResponse:
        """Read one revision with its media, files, recipe references, agent remarks, feedback, and decision history (also the reason of a rejection without feedback).

        `GET /api/v1/revisions/{revision_id}`
        """
        return RevisionDetailResponse.model_validate(
            self._call("GET", f"/api/v1/revisions/{_segment(revision_id)}")
        )

    def update_revision(
        self, revision_id: str, body: UpdateRevisionRequest | Mapping[str, Any]
    ) -> RevisionResponse:
        """Patch an undecided draft or review revision. `files` replaces the list. Send `expected_row_version` to detect stale edits. Browser uploads require `decide` and owner authorization.

        `PATCH /api/v1/revisions/{revision_id}`
        """
        return RevisionResponse.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/revisions/{_segment(revision_id)}",
                body=_body(UpdateRevisionRequest, body),
            )
        )

    def pin_revision_camera(
        self, revision_id: str, body: PinRevisionCameraRequest | Mapping[str, Any]
    ) -> RevisionResponse:
        """Pin an unpurged shot start frame or keyframe to a GLB camera at any review status. Give `model_item_id`, position, target, `focal_mm` and a short `camera_pin.label` identifying the view. Pass `camera_pin: null` to unpin. Send `expected_row_version` to guard the edit. The owner decision stays.

        `PUT /api/v1/revisions/{revision_id}/camera-pin`
        """
        return RevisionResponse.model_validate(
            self._call(
                "PUT",
                f"/api/v1/revisions/{_segment(revision_id)}/camera-pin",
                body=_body(PinRevisionCameraRequest, body),
            )
        )

    def review_revision(
        self, revision_id: str, body: ReviewRevisionRequest | Mapping[str, Any]
    ) -> ReviewRevisionResponse:
        """Approve, reject, or move a revision back to review, and select it. Approving a timing revision also marks the current project timing as verified. Approval rejects earlier drafts of the same output as superseded. Approval of a draft_take queues the full version of its package. The waiting generation packages that use a refused or replaced input leave the queue. Send expected_status or expected_row_version to get 409 when the revision changed. Needs the `decide` capability (role `writer`).

        `POST /api/v1/revisions/{revision_id}/review`
        """
        return ReviewRevisionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/revisions/{_segment(revision_id)}/review",
                body=_body(ReviewRevisionRequest, body),
            )
        )

    def select_revision(
        self, revision_id: str, body: SelectRevisionRequest | Mapping[str, Any]
    ) -> RevisionResponse:
        """Select (or unselect) a revision without an approval, for example the take of a shot that the cut uses. The other revision of the same slot and kind loses the selection. Send expected_status or expected_row_version to get 409 when it changed.

        `POST /api/v1/revisions/{revision_id}/select`
        """
        return RevisionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/revisions/{_segment(revision_id)}/select",
                body=_body(SelectRevisionRequest, body),
            )
        )

    def sync_revision_audio(
        self, revision_id: str, body: SyncRevisionAudioRequest | Mapping[str, Any]
    ) -> SyncRevisionAudioResponse:
        """Sync project reference audio on one undecided (draft or review) video take in `master` mode. Video packets stay the same. In `model` mode, submit media with model audio to replace a take that has reference audio.

        `POST /api/v1/revisions/{revision_id}/sync-audio`
        """
        return SyncRevisionAudioResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/revisions/{_segment(revision_id)}/sync-audio",
                body=_body(SyncRevisionAudioRequest, body),
            )
        )

    def withdraw_revision(
        self, revision_id: str, body: WithdrawRevisionRequest | Mapping[str, Any]
    ) -> WithdrawResponse:
        """Delete an undecided draft or review revision with a reason. Scenes protects music, revisions with feedback and recipe inputs. Browser uploads require `decide` and owner authorization.

        `POST /api/v1/revisions/{revision_id}/withdraw`
        """
        return WithdrawResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/revisions/{_segment(revision_id)}/withdraw",
                body=_body(WithdrawRevisionRequest, body),
            )
        )

    def search(
        self,
        *,
        q: str,
        only: Literal["project", "asset"] | None = None,
        limit: int | None = None,
        include_superseded: bool | None = None,
    ) -> SearchResponse:
        """Find the projects (songs, films) and assets (artists, characters, places, props) that a name or a part of it means, best match first. Use it when the owner names one. Case, accents, punctuation and word order do not count, and small typing errors match. `match` is `exact`, `name` (part of the title, slug or an alias), `similar` (typing error) or `text` (summary or tags). When several fit, for example versions of a song, compare `status` and `updated_at`, or ask the owner. Assets that a newer one replaced come only with `include_superseded`.

        `GET /api/v1/search`
        """
        return SearchResponse.model_validate(
            self._call(
                "GET",
                "/api/v1/search",
                params={
                    "q": q,
                    "only": only,
                    "limit": limit,
                    "include_superseded": include_superseded,
                },
            )
        )

    def read_shot(self, shot_id: str) -> dict[str, Any]:
        """Read one shot: its cut fields, its revisions with files and owner decision notes, the feedback on the shot and its revisions with replies, the agent remarks, and the take that the cut shows.

        `GET /api/v1/shots/{shot_id}`
        """
        return _object(self._call("GET", f"/api/v1/shots/{_segment(shot_id)}"))

    def update_shot(
        self, shot_id: str, body: UpdateShotRequest | Mapping[str, Any]
    ) -> dict[str, Any]:
        """Update one shot's timing, notes, metadata, reel camera keyframes, or effects. `effects` and `metadata` replace the whole object; `effects_patch` and `metadata_patch` are JSON merge patches (null removes a key). Send expected_row_version to get 409 when the shot changed.

        `PATCH /api/v1/shots/{shot_id}`
        """
        return _object(
            self._call(
                "PATCH",
                f"/api/v1/shots/{_segment(shot_id)}",
                body=_body(UpdateShotRequest, body),
            )
        )

    def delete_shot(self, shot_id: str) -> None:
        """Delete a shot with its revisions, also approved takes. Their files stay restorable for 7 days. Needs the `delete` capability (role `writer`).

        `DELETE /api/v1/shots/{shot_id}`
        """
        self._call("DELETE", f"/api/v1/shots/{_segment(shot_id)}")

    def list_websites(self) -> SiteListResponse:
        """List the public websites of the workspace and of its artists: address, status, versions, domains, theme and contact form. Read `scenes_read_website_guide` before you build one. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites`
        """
        return SiteListResponse.model_validate(self._call("GET", "/api/v1/sites"))

    def create_website(
        self, body: CreateSiteRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Reserve the address of a website for the workspace, or with `asset_id` for an artist. The website stays offline until a version is published. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites`
        """
        return SiteResponse.model_validate(
            self._call("POST", "/api/v1/sites", body=_body(CreateSiteRequest, body))
        )

    def read_website_guide(self) -> SiteGuideResponse:
        """Read how to build a website: the file rules, the public data with examples, the browser library, SEO, release pages, and the steps to save, preview and publish. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/guide`
        """
        return SiteGuideResponse.model_validate(
            self._call("GET", "/api/v1/sites/guide")
        )

    def check_website_name(
        self, name: str, *, site_id: str | None = None
    ) -> SiteNameResponse:
        """Check if a scenes.show name is free before you create or rename a website. For a rename, pass its `site_id`. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/names/{name}`
        """
        return SiteNameResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/sites/names/{_segment(name)}",
                params={"site_id": site_id},
            )
        )

    def read_website(self, site_id: str) -> SiteResponse:
        """Read one website with its status, versions and domains. After a publication, `status` is `publishing` until the website is live. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}`
        """
        return SiteResponse.model_validate(
            self._call("GET", f"/api/v1/sites/{_segment(site_id)}")
        )

    def update_website(
        self, site_id: str, body: UpdateSiteRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Change the settings of a website: title, description, profile links, look of the release pages (`theme`, `css`), contact form, name, or turn it on or off. They apply at once to the live website. Needs the `administer` capability (role `admin`).

        `PATCH /api/v1/sites/{site_id}`
        """
        return SiteResponse.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/sites/{_segment(site_id)}",
                body=_body(UpdateSiteRequest, body),
            )
        )

    def set_website_contact(
        self, site_id: str, body: ContactAddressRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Send the messages of the contact form to another address. That address gets a six-digit code; confirm it with `scenes_confirm_website_contact`. Your own verified address needs no code. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/contact`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/contact",
                body=_body(ContactAddressRequest, body),
            )
        )

    def confirm_website_contact(
        self, site_id: str, body: ConfirmContactRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Confirm a new contact address with its code. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/contact/confirm`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/contact/confirm",
                body=_body(ConfirmContactRequest, body),
            )
        )

    def read_website_data(
        self, site_id: str, *, release: str | None = None
    ) -> SiteDataResponse:
        """Read the public data that the website gets now: `/_scenes/site.json`, and with `release` also `/_scenes/releases/<slug>.json`. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}/data`
        """
        return SiteDataResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/sites/{_segment(site_id)}/data",
                params={"release": release},
            )
        )

    def add_website_domain(
        self, site_id: str, body: AddDomainRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Connect a custom domain. The answer has the DNS records that its owner must create: guide the person through them at their DNS provider. Scenes checks them each minute and gets the certificate. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/domains`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/domains",
                body=_body(AddDomainRequest, body),
            )
        )

    def remove_website_domain(self, site_id: str, domain_id: str) -> SiteResponse:
        """Disconnect a custom domain. The scenes.show address keeps working. Needs the `administer` capability (role `admin`).

        `DELETE /api/v1/sites/{site_id}/domains/{domain_id}`
        """
        return SiteResponse.model_validate(
            self._call(
                "DELETE",
                f"/api/v1/sites/{_segment(site_id)}/domains/{_segment(domain_id)}",
            )
        )

    def check_website_domain(self, site_id: str, domain_id: str) -> SiteResponse:
        """Check the DNS records of a custom domain now. `problem` says what is still missing. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/domains/{domain_id}/check`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/domains/{_segment(domain_id)}/check",
            )
        )

    def save_website_files(
        self, site_id: str, body: SaveSiteFilesRequest | Mapping[str, Any]
    ) -> SiteVersionResponse:
        """Save a new version of a website from a base version: `put` adds or replaces files (text, base64, or a workspace image by `media_id`), `delete` removes paths. The new version is not live until you publish it. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/files`
        """
        return SiteVersionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/files",
                body=_body(SaveSiteFilesRequest, body),
            )
        )

    def preview_website(
        self, site_id: str, body: PreviewSiteRequest | Mapping[str, Any]
    ) -> SitePreviewResponse:
        """Get a private link to a version with the current public data and release pages. It works for one hour. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/preview`
        """
        return SitePreviewResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/preview",
                body=_body(PreviewSiteRequest, body),
            )
        )

    def set_website_domain(
        self, site_id: str, body: PrimaryAddressRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Choose the main address: an active domain, or the scenes.show address without `domain_id`. The other addresses redirect to it. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/primary`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/primary",
                body=_body(PrimaryAddressRequest, body),
            )
        )

    def publish_website(
        self, site_id: str, body: PublishSiteRequest | Mapping[str, Any]
    ) -> SiteResponse:
        """Make a version live and turn the website on. Publish an older version to roll back. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/publish`
        """
        return SiteResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/publish",
                body=_body(PublishSiteRequest, body),
            )
        )

    def list_website_releases(self, site_id: str) -> SiteReleasesResponse:
        """List the releases that belong on a website: every project with its release page on, and for an artist the ones that link and credit the artist. `hidden` and `youtube_id` apply to this website only. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}/releases`
        """
        return SiteReleasesResponse.model_validate(
            self._call("GET", f"/api/v1/sites/{_segment(site_id)}/releases")
        )

    def update_website_release(
        self,
        site_id: str,
        project_id: str,
        body: SiteReleaseRequest | Mapping[str, Any],
    ) -> None:
        """Hide a release on one website, or show another YouTube video there, for example the one on the artist's own channel. Needs the `administer` capability (role `admin`).

        `PUT /api/v1/sites/{site_id}/releases/{project_id}`
        """
        self._call(
            "PUT",
            f"/api/v1/sites/{_segment(site_id)}/releases/{_segment(project_id)}",
            body=_body(SiteReleaseRequest, body),
        )

    def upload_version(
        self, site_id: str, *, note: str | None = None
    ) -> SiteVersionResponse:
        """Save a ZIP with the complete website as a new version. It is not live yet. Needs the `administer` capability (role `admin`).

        `POST /api/v1/sites/{site_id}/versions`
        """
        return SiteVersionResponse.model_validate(
            self._call(
                "POST",
                f"/api/v1/sites/{_segment(site_id)}/versions",
                params={"note": note},
            )
        )

    def download_version(self, site_id: str, version_id: str) -> None:
        """Download a version as the ZIP that made it. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}/versions/{version_id}/archive`
        """
        self._call(
            "GET",
            f"/api/v1/sites/{_segment(site_id)}/versions/{_segment(version_id)}/archive",
        )

    def read_website_file(
        self, site_id: str, version_id: str, *, path: str
    ) -> SiteFileResponse:
        """Read a text file (HTML, CSS, JavaScript, JSON, SVG) of a website version. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}/versions/{version_id}/file`
        """
        return SiteFileResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/sites/{_segment(site_id)}/versions/{_segment(version_id)}/file",
                params={"path": path},
            )
        )

    def list_website_files(self, site_id: str, version_id: str) -> SiteFilesResponse:
        """List the files of a website version. Needs the `administer` capability (role `admin`).

        `GET /api/v1/sites/{site_id}/versions/{version_id}/files`
        """
        return SiteFilesResponse.model_validate(
            self._call(
                "GET",
                f"/api/v1/sites/{_segment(site_id)}/versions/{_segment(version_id)}/files",
            )
        )

    def list_song_draft_batches(
        self, *, limit: int | None = None, offset: int | None = None
    ) -> SongDraftBatches:
        """List batches with their playlist links and song counts.

        `GET /api/v1/song-drafts/batches`
        """
        return SongDraftBatches.model_validate(
            self._call(
                "GET",
                "/api/v1/song-drafts/batches",
                params={"limit": limit, "offset": offset},
            )
        )

    def create_song_draft_batch(
        self, body: CreateSongDraftBatch | Mapping[str, Any]
    ) -> SongDraftBatchDetail:
        """Save all prompts atomically. A retry with changed inputs is refused.

        `POST /api/v1/song-drafts/batches`
        """
        return SongDraftBatchDetail.model_validate(
            self._call(
                "POST",
                "/api/v1/song-drafts/batches",
                body=_body(CreateSongDraftBatch, body),
            )
        )

    def read_song_draft_batch(self, key: str) -> SongDraftBatchDetail:
        """Resume a saved batch in its original slot order.

        `GET /api/v1/song-drafts/batches/{key}`
        """
        return SongDraftBatchDetail.model_validate(
            self._call("GET", f"/api/v1/song-drafts/batches/{_segment(key)}")
        )

    def update_song_draft_batch(
        self, key: str, body: SongDraftPlaylist | Mapping[str, Any]
    ) -> SongDraftBatchDetail:
        """Attach the private playlist. A retry cannot replace a different playlist.

        `PATCH /api/v1/song-drafts/batches/{key}`
        """
        return SongDraftBatchDetail.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/song-drafts/batches/{_segment(key)}",
                body=_body(SongDraftPlaylist, body),
            )
        )

    def sync_song_draft_likes(
        self, body: SyncSongDraftLikes | Mapping[str, Any]
    ) -> SongDraftSyncResult:
        """Refresh only explicit reactions from the library. Unknown IDs are ignored.

        `POST /api/v1/song-drafts/sync`
        """
        return SongDraftSyncResult.model_validate(
            self._call(
                "POST", "/api/v1/song-drafts/sync", body=_body(SyncSongDraftLikes, body)
            )
        )

    def update_song_draft(
        self, draft_id: str, body: RecordSongDraft | Mapping[str, Any]
    ) -> SongDraft:
        """Store one immutable pair of clip IDs. Advance pending clips to a final state.

        `PATCH /api/v1/song-drafts/{draft_id}`
        """
        return SongDraft.model_validate(
            self._call(
                "PATCH",
                f"/api/v1/song-drafts/{_segment(draft_id)}",
                body=_body(RecordSongDraft, body),
            )
        )

    def list_state_machines(self) -> MachineCatalog:
        """List the states, phases, events, capabilities, and side effects of Scenes entities.

        `GET /api/v1/state-machines`
        """
        return MachineCatalog.model_validate(
            self._call("GET", "/api/v1/state-machines")
        )

    def read_storage(self) -> dict[str, Any]:
        """Return workspace storage usage by category, limit, and reclaimable space.

        `GET /api/v1/storage`
        """
        return _object(self._call("GET", "/api/v1/storage"))

    def run_storage_cleanup(self, *, project_id: str | None = None) -> dict[str, Any]:
        """Release the media of rejected non-music revisions of projects that left in_progress, superseded edit review cuts replaced by an approved master, and media that nothing referenced for 24 hours. Without project_id, also delete the asset items that no live work reaches, 7 days after the rejection or 30 days after a newer version superseded them. Released files stay restorable for 7 days. Needs the `cleanup` capability (role `writer`).

        `POST /api/v1/storage/cleanup`
        """
        return _object(
            self._call(
                "POST", "/api/v1/storage/cleanup", params={"project_id": project_id}
            )
        )

    def delete_storage_media(self, media_id: str) -> None:
        """Delete one media file of a draft, of a purgeable rejected revision, or of no row. Music, approved, selected, and pending files stay (409). The file stays restorable for 7 days. Needs the `cleanup` capability (role `writer`).

        `DELETE /api/v1/storage/media/{media_id}`
        """
        self._call("DELETE", f"/api/v1/storage/media/{_segment(media_id)}")

    def restore_media(self, media_id: str) -> dict[str, Any]:
        """Restore a deleted media file before its final S3 delete and put it back on the revisions it came from. Needs the `cleanup` capability (role `writer`).

        `POST /api/v1/storage/media/{media_id}/restore`
        """
        return _object(
            self._call("POST", f"/api/v1/storage/media/{_segment(media_id)}/restore")
        )

    def list_tombstoned_media(self) -> dict[str, Any]:
        """List deleted media files that a member with the `cleanup` capability can still restore, with the reason and the time of the final S3 delete.

        `GET /api/v1/storage/tombstones`
        """
        return _object(self._call("GET", "/api/v1/storage/tombstones"))

    def read_validation_queue(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        group_boards: bool | None = None,
    ) -> dict[str, Any]:
        """List revisions and asset items awaiting owner review. Page with `next_cursor`. Release packages appear on the first page only. Timing reviews show the latest project timing. Asset items include camera pins and metadata. With `group_boards`, the board panels of a project in review give one item, the newest panel.

        `GET /api/v1/validation`
        """
        return _object(
            self._call(
                "GET",
                "/api/v1/validation",
                params={"cursor": cursor, "limit": limit, "group_boards": group_boards},
            )
        )

    def set_artist_accounts(
        self, asset_id: str, body: ArtistAccountsRequest | Mapping[str, Any]
    ) -> PublishingArtistOut:
        """Set the account handles of an artist asset of the workspace, by network (for example `{"youtube": "ClaireVoyer"}`). Scenes stores a handle without `@`, in its case (it compares handles in lower case); `null` removes it; a network that the request does not name stays. When Scenes publishes a project, each channel that takes collaborators gets the handles of the project artists on its network. Needs the `administer` capability (role `admin`).

        `PUT /api/v1/workspace/artists/{asset_id}/accounts`
        """
        return PublishingArtistOut.model_validate(
            self._call(
                "PUT",
                f"/api/v1/workspace/artists/{_segment(asset_id)}/accounts",
                body=_body(ArtistAccountsRequest, body),
            )
        )

    def export_workspace(self) -> WorkspaceExportView:
        """Return all data of the active workspace at one moment, without files.

        Each file has the path of its download. The answer never has a credential. Needs the `administer` capability (role `admin`).

        `GET /api/v1/workspace/export`
        """
        return WorkspaceExportView.model_validate(
            self._call("GET", "/api/v1/workspace/export")
        )

    def read_publishing_settings(self) -> PublishingSettingsResponse:
        """Read the publishing settings of the workspace: the Popster channel tags of the full videos (`main`) and of the Reels (`reel`), each artist asset with its account handle on each network, and the networks whose Popster channels take collaborators.

        `GET /api/v1/workspace/publishing`
        """
        return PublishingSettingsResponse.model_validate(
            self._call("GET", "/api/v1/workspace/publishing")
        )

    def update_publishing_settings(
        self, body: PublishingSettingsPatch | Mapping[str, Any]
    ) -> ChannelTagsOut:
        """Set the Popster channel tags of the workspace: `channel_tags.main` picks the channels of the full videos, `channel_tags.reel` the channels of the Reels (lowercase hyphenated words). An omitted list stays. Returns the channel tags. Needs the `administer` capability (role `admin`).

        `PATCH /api/v1/workspace/publishing`
        """
        return ChannelTagsOut.model_validate(
            self._call(
                "PATCH",
                "/api/v1/workspace/publishing",
                body=_body(PublishingSettingsPatch, body),
            )
        )
