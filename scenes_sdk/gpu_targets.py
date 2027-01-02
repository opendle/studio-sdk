"""Generated from the public GPU approval schemas."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class _Request(BaseModel):
    model_config = ConfigDict(extra="forbid", defer_build=True)


class CloudrunTarget(_Request):
    """Start one Cloud Run worker at a time."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    gpu: Literal["L4", "RTX_PRO_6000_HALF", "RTX_PRO_6000"]
    h3_preset: Literal["864p", "2k"] = "864p"
    provider: Literal["cloudrun"]


class ColabTarget(_Request):
    """Start one Colab session. The approval ends with the session."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    gpu: Literal["L4", "G4", "A100", "H100"] | None = None
    h3_preset: Literal["864p", "2k"] = "864p"
    provider: Literal["colab"]


class HiggsfieldTarget(_Request):
    """Submit Higgsfield jobs up to one credit limit per job."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    max_credits_per_job: Annotated[float, Field(gt=0)]
    provider: Literal["higgsfield"]


class HyperaiTarget(_Request):
    """Start HyperAI servers."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    gpus_per_server: Annotated[int, Field(ge=1, le=16)] = 1
    include_private: bool = True
    keep_servers: Annotated[int, Field(ge=1, le=8)] = 1
    provider: Literal["hyperai"]
    start_servers: Annotated[int, Field(ge=1, le=8)] = 1
    workload: Literal["h3", "blender"] = "h3"


class SimulatedTarget(_Request):
    """Run simulated work. It costs nothing."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    gpus_per_server: Annotated[int, Field(ge=1, le=16)] = 1
    h3_preset: Literal["864p", "2k"] = "864p"
    keep_servers: Annotated[int, Field(ge=1, le=8)] = 1
    max_credits_per_job: Annotated[float, Field(gt=0)] | None = None
    provider: Literal["simulated"]
    start_servers: Annotated[int, Field(ge=1, le=8)] = 1


class VastTarget(_Request):
    """Rent Vast servers of one GPU type, each at or below one hourly price."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    gpu_type: Literal["RTX_5090", "RTX_PRO_6000", "RTX_4090", "H100"]
    gpus_per_server: Literal[1, 2, 4] = 1
    h3_preset: Literal["864p", "2k"] = "864p"
    include_private: bool = True
    keep_servers: Annotated[int, Field(ge=1, le=8)] = 1
    max_hourly_usd: Annotated[float, Field(gt=0)]
    provider: Literal["vast"]
    start_servers: Annotated[int, Field(ge=1, le=8)] = 1
    workload: Literal["h3", "blender"] = "h3"


class VeoTarget(_Request):
    """Submit Veo jobs of one model and resolution up to one USD limit per job."""

    account: Annotated[str, Field(pattern="^[a-z0-9][a-z0-9-]{0,33}$")] | None = None
    max_credits_per_job: Annotated[float, Field(gt=0)]
    model: Literal[
        "veo-3.1-lite-generate-001", "veo-3.1-fast-generate-001", "veo-3.1-generate-001"
    ]
    provider: Literal["veo"]
    resolution: Literal["720p", "1080p", "4k"]
