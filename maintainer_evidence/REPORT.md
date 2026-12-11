# Final operational organization evidence — superseding status

**67/67 packages have explicit registered PyPI organization Owner sidebar links**, verified offline against the parent's `native_pypi/{package}.json` records (HTTP 200, ownership section present, Owner `/org/` link). No native files were modified. Under the parent’s explicit policy **organized = registered PyPI organization OR corporate backing OR >10 maintainers**, all 67 have sufficient organization evidence; **0 operationally unresolved**. See `organization_proposed_updates.json` and each package's `official_pypi_project_owner_sidebar_native_chrome_parent_collection` source in `evidence.json`.

**An organization is not necessarily a corporation.** Pallets, Trio, attrs, PSF and other community organizations must not be recoded as companies merely because PyPI gives them organization accounts. Corporate backing is separately established here for 26 NVIDIA packages. The other 41 lack an accepted corporate decision in this primary collection, but are not operationally unlabelled under the registered-organization policy.

**Temporal augmentation, not historical reconstruction:** all retrieved evidence is current December 9, 2026 evidence, while the graph snapshot is November 19, 2026. Proposed mappings explicitly do not overwrite historical account counts. No number of individual registry accounts, project maintainers, or repository permission holders follows from an organization Owner link.

The earlier corporate-only report below is retained as a provenance record. Its 41 unresolved items mean unresolved *under the narrower corporate/person-roster test*, not unresolved under the final registered-organization policy. `proposed_updates.json` remains the conservative 26-package corporate subset; `organization_proposed_updates.json` is the final 67-package operational mapping.

---

# Public maintainer and corporate evidence

Captured 2026-12-09T11:04:25.578090+00:00 through 2026-12-09T11:08:35.514824+00:00. Snapshot: **2026-11-19**. Current evidence is temporally mismatched; no historical labels are overwritten.

## Verified coverage

- 67/67 target packages; 67/67 PyPI JSON HTTP 200.
- 26 positive corporate-backing proposals; 41 unresolved operational classifications.
- Zero verified registry account rosters; every registry count remains null, never zero.
- Zero accepted exact individual-maintainer counts in this primary artifact. Parent supplement investigates explicit rosters.

## Definitions and restrictions

PyPI declared `maintainer` and `author` strings do not enumerate registry roles. PEP621 `maintainers` entries may name organizations (e.g. Pallets), so their entry counts must not become people counts. Repository permission holders are unavailable. Contributors, authors, repository owner, and sponsorship links are not treated as maintainer rosters.

PyPI HTML client challenge and empty XMLRPC results are known blocked/inconclusive paths reported by the parent, not zero-role observations. No CAPTCHA bypass was attempted.

The first pass fetched metadata from 34 first repository candidates; some candidate links were sponsorship profiles, and poetry-core initially pointed to poetry. These do not support proposed count updates. No declaration-derived count is proposed.

## Deterministic proposed corporate updates

- **cuda-toolkit** → organized (NVIDIA corporate backing; registry count unchanged).[2][3]
- **nvidia-cublas** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cublas-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-cuda-cccl** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cuda-cupti** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cuda-cupti-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-cuda-nvrtc** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cuda-nvrtc-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-cuda-runtime** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cuda-runtime-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2][3][4]
- **nvidia-cudnn-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[5]
- **nvidia-cudnn-cu13** → organized (NVIDIA corporate backing; registry count unchanged).[5]
- **nvidia-cufft** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cufft-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-curand** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-curand-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-cusolver** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cusolver-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-cusparse** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-cusparse-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-nccl-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[1]
- **nvidia-nccl-cu13** → organized (NVIDIA corporate backing; registry count unchanged).[1]
- **nvidia-nvjitlink** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-nvjitlink-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]
- **nvidia-nvtx** → organized (NVIDIA corporate backing; registry count unchanged).[3][4]
- **nvidia-nvtx-cu12** → organized (NVIDIA corporate backing; registry count unchanged).[2]

## Remaining unresolved

click, typing-inspection, attrs, markupsafe, jinja2, jsonschema, referencing, jsonschema-specifications, sniffio, werkzeug, opentelemetry-exporter-otlp-proto-common, exceptiongroup, itsdangerous, flask, python-discovery, blinker, pymupdf, litellm, cachecontrol, croniter, poetry-core, jupyterlab-pygments, django, posthog, poetry, crashtest, opentelemetry-instrumentation-threading, trio, msgspec, jupyterlab, genai-prices, jupyterlab-server, logfire-api, pymupdf-layout, nvidia-nvshmem-cu13, nvidia-cusparselt-cu13, nvidia-cufile, maxminddb, tox, twisted, logfire-sdk

## Reproduction and integrity

`python fetch_evidence.py && python corporate_supplement.py && python finalize_evidence.py && python test_evidence.py`

`manifest.json` records actual network-response SHA-256 hashes, retrieval timestamps, HTTP status and lengths. Original response bodies are deliberately not retained because they contain unnecessary contact fields/free text. `pypi/`, `repo/`, and `vendor/` retain minimal redacted structured excerpts; hashes identify original responses, not excerpt files. HEAD/default-branch and latest registry endpoints are time-sensitive, not historical pinned versions. Up to four network workers; read-only HTTPS only.

## Sources

[1] https://developer.nvidia.com/nccl — retrieved 2026-12-09T11:07:27.203362+00:00; source type official_vendor_documentation.
>  NVIDIA Collective Communications Library (NCCL) | NVIDIA Developer Cloud and Data Center Networking NCCL NVIDIA Collective Communications Library (NCCL) The NVIDIA Collective Communication Library (NCCL) implements multi-GPU and multi-node communication primitives o
>  NVIDIA Collective Communications Library (NCCL) | NVIDIA Developer Cloud and Data Center Networking NCCL NVIDIA Collective Communications Library (NCCL) The NVIDIA Collective Communication Library (NCCL) implements multi-GPU and multi-node communication primitives optimized for NVIDIA GPUs and networking. Download NCCL Doc
> Collective Communications Library (NCCL) | NVIDIA Developer Cloud and Data Center Networking NCCL NVIDIA Collective Communications Library (NCCL) The NVIDIA Collective Communication Library (NCCL) implements multi-GPU and multi-node communication primitives optimized for NVIDIA GPUs and networking. Download NCCL Documentation Release Notes GitHub NCCL API Guide 
[2] https://docs.nvidia.com/cuda/archive/12.9.1/cuda-installation-guide-linux/index.html — retrieved 2026-12-09T11:07:27.217700+00:00; source type official_vendor_documentation.
>  nvidia-cuda-cccl-cu12 nvidia-cuda-cupti-cu12 nvidia-cuda-nvcc-cu12 nvidia-cuda-nvrtc-cu12 nvidia-cuda-opencl-cu12 nvidia-cuda-runtime-cu12 nvidia-cuda-sanitizer-api-cu12 nvidia-cufft-cu12 nvidia-curand-cu12 nvidia-cusolver-cu12 nvidia-cusparse-cu12 nvidia-npp-cu12 nvidia-nvfatbin-cu12 nvidia-nvjitlink-cu12 nvidia-nvjpeg-cu12 nvidia-nvml-dev-cu12 nvidia-nvtx-cu12 These metapackages insta
> uda-cupti-cu12 nvidia-cuda-nvcc-cu12 nvidia-cuda-nvrtc-cu12 nvidia-cuda-opencl-cu12 nvidia-cuda-runtime-cu12 nvidia-cuda-sanitizer-api-cu12 nvidia-cufft-cu12 nvidia-curand-cu12 nvidia-cusolver-cu12 nvidia-cusparse-cu12 nvidia-npp-cu12 nvidia-nvfatbin-cu12 nvidia-nvjitlink-cu12 nvidia-nvjpeg-cu12 nvidia-nvml-dev-cu12 nvidia-nvtx-cu12 These metapackages install the following p
> dia-cuda-nvcc-cu12 nvidia-cuda-nvrtc-cu12 nvidia-cuda-opencl-cu12 nvidia-cuda-runtime-cu12 nvidia-cuda-sanitizer-api-cu12 nvidia-cufft-cu12 nvidia-curand-cu12 nvidia-cusolver-cu12 nvidia-cusparse-cu12 nvidia-npp-cu12 nvidia-nvfatbin-cu12 nvidia-nvjitlink-cu12 nvidia-nvjpeg-cu12 nvidia-nvml-dev-cu12 nvidia-nvtx-cu12 These metapackages install the following packages: nvidia-cub
[3] https://docs.nvidia.com/cuda/cuda-installation-guide-linux/index.html — retrieved 2026-12-09T11:05:40.432947+00:00; source type official_vendor_documentation.
> ceholders and should not be used. The following packages will install the latest CUDA 13 version of the named component on Linux: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver n
> should not be used. The following packages will install the latest CUDA 13 version of the named component on Linux: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver nvidia-cusparse nv
> d. The following packages will install the latest CUDA 13 version of the named component on Linux: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver nvidia-cusparse nvidia-npp nvidia-nv
[4] https://docs.nvidia.com/cuda/cuda-installation-guide-microsoft-windows/index.html — retrieved 2026-12-09T11:05:40.433178+00:00; source type official_vendor_documentation.
> holders and should not be used. The following packages will install the latest CUDA 13 version of the named component on Windows: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver n
> ould not be used. The following packages will install the latest CUDA 13 version of the named component on Windows: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver nvidia-cusparse nv
>  The following packages will install the latest CUDA 13 version of the named component on Windows: nvidia-cublas nvidia-cuda-cccl nvidia-cuda-cupti nvidia-cuda-nvcc nvidia-cuda-nvrtc nvidia-cuda-opencl nvidia-cuda-runtime nvidia-cuda-sanitizer-api nvidia-cufft nvidia-curand nvidia-cusolver nvidia-cusparse nvidia-npp nvidia-nv
[5] https://docs.nvidia.com/deeplearning/cudnn/installation/latest/linux.html — retrieved 2026-12-09T11:07:27.201326+00:00; source type official_vendor_documentation.
> e these Python modules. If these Python modules are out-of-date, then the commands which follow later in this section may fail. python3 - m pip install -- upgrade pip wheel Installing cuDNN with Pip # To install cuDNN for CUDA 13, run: python3 - m pip install nvidia - cudnn - cu13 To install cuDNN for CUDA 12, run: python3 - m pip install nvidia - cudnn - cu12 To insta
> s section may fail. python3 - m pip install -- upgrade pip wheel Installing cuDNN with Pip # To install cuDNN for CUDA 13, run: python3 - m pip install nvidia - cudnn - cu13 To install cuDNN for CUDA 12, run: python3 - m pip install nvidia - cudnn - cu12 To install cuDNN JIT for CUDA 13, run: python3 - m pip install nvidia - cudnn - jit - cu13 To install cuDNN JIT for 
>  with Pip # To install cuDNN for CUDA 13, run: python3 - m pip install nvidia - cudnn - cu13 To install cuDNN for CUDA 12, run: python3 - m pip install nvidia - cudnn - cu12 To install cuDNN JIT for CUDA 13, run: python3 - m pip install nvidia - cudnn - jit - cu13 To install cuDNN JIT for CUDA 12, run: python3 - m pip install nvidia - cudnn - jit - cu12 To install cuDN
[6] https://pypi.org/pypi/cuda-toolkit/json — retrieved 2026-12-09T11:04:29.468012+00:00; source type official_pypi_cuda_toolkit_package_table.
> | cccl | nvidia-cuda-cccl | 13.3.5.0.6 |
[7] https://pypi.org/pypi/nvidia-cublas-cu12/json — retrieved 2026-12-09T11:05:43.918835+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[8] https://pypi.org/pypi/nvidia-cublas/json — retrieved 2026-12-09T11:05:42.529975+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[9] https://pypi.org/pypi/nvidia-cuda-cccl/json — retrieved 2026-12-09T11:05:44.756888+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[10] https://pypi.org/pypi/nvidia-cuda-cupti-cu12/json — retrieved 2026-12-09T11:05:44.647173+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[11] https://pypi.org/pypi/nvidia-cuda-cupti/json — retrieved 2026-12-09T11:05:43.474923+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[12] https://pypi.org/pypi/nvidia-cuda-nvrtc-cu12/json — retrieved 2026-12-09T11:05:43.926702+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[13] https://pypi.org/pypi/nvidia-cuda-nvrtc/json — retrieved 2026-12-09T11:05:42.863326+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[14] https://pypi.org/pypi/nvidia-cuda-runtime-cu12/json — retrieved 2026-12-09T11:05:44.406399+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[15] https://pypi.org/pypi/nvidia-cuda-runtime/json — retrieved 2026-12-09T11:05:43.425954+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[16] https://pypi.org/pypi/nvidia-cudnn-cu12/json — retrieved 2026-12-09T11:05:43.832296+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[17] https://pypi.org/pypi/nvidia-cudnn-cu13/json — retrieved 2026-12-09T11:05:42.529902+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[18] https://pypi.org/pypi/nvidia-cufft-cu12/json — retrieved 2026-12-09T11:05:44.156682+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[19] https://pypi.org/pypi/nvidia-cufft/json — retrieved 2026-12-09T11:05:43.189199+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[20] https://pypi.org/pypi/nvidia-curand-cu12/json — retrieved 2026-12-09T11:05:44.543656+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[21] https://pypi.org/pypi/nvidia-curand/json — retrieved 2026-12-09T11:05:43.785132+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[22] https://pypi.org/pypi/nvidia-cusolver-cu12/json — retrieved 2026-12-09T11:05:44.292510+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[23] https://pypi.org/pypi/nvidia-cusolver/json — retrieved 2026-12-09T11:05:43.229558+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[24] https://pypi.org/pypi/nvidia-cusparse-cu12/json — retrieved 2026-12-09T11:05:44.195563+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[25] https://pypi.org/pypi/nvidia-cusparse/json — retrieved 2026-12-09T11:05:43.229678+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[26] https://pypi.org/pypi/nvidia-nccl-cu12/json — retrieved 2026-12-09T11:05:42.529811+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[27] https://pypi.org/pypi/nvidia-nccl-cu13/json — retrieved 2026-12-09T11:05:42.527361+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[28] https://pypi.org/pypi/nvidia-nvjitlink-cu12/json — retrieved 2026-12-09T11:05:44.314406+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[29] https://pypi.org/pypi/nvidia-nvjitlink/json — retrieved 2026-12-09T11:05:42.878493+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
[30] https://pypi.org/pypi/nvidia-nvtx-cu12/json — retrieved 2026-12-09T11:05:44.649809+00:00; source type official_pypi_declared_publisher_metadata.
> author: Nvidia CUDA Installer Team
[31] https://pypi.org/pypi/nvidia-nvtx/json — retrieved 2026-12-09T11:05:43.580903+00:00; source type official_pypi_declared_publisher_metadata.
> author: 
