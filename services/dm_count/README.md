# DM-Count QNRF on Alibaba Cloud FC

This service returns an estimated count and an image-space density mass map. It does not return pedestrian locations, trajectories, or calibrated persons/m². The pretrained model has background false positives in the project's synthetic images; successful deployment does not establish counting accuracy.

The official DM-Count model source and QNRF weights are copied into an isolated build context by `scripts/prepare_dm_count_fc.py`. Both are checked against the hashes from the completed local experiments. The original MIT license and provenance are included in the image. Model download is unnecessary during a cold start.

## HTTP contract

- `GET /healthz`: readiness, GPU, Torch version and weight checksum.
- `POST /predict`: raw PNG/JPEG bytes; returns JSON containing count, image size, stride, six image partition counts and inference timing.
- `POST /predict/density`: the same input; returns an NPZ archive with `count_mass`, `count`, `stride`, `image_size` and JSON `metadata`. Load with `numpy.load(..., allow_pickle=False)`.

Images are limited to 16 MiB and 16,777,216 pixels. Native resolution is preserved. Preprocessing uses official validation ImageNet normalization, FP32, 768-pixel cores, 64-pixel context and disjoint ownership of stride-8 output cells, matching the prior project tests. The count equals the sum of output mass.

## Build and deployment

The public deployment configuration is `config/dm_count_fc.json`. OAuth is managed by the `crowd-control` Aliyun CLI profile. ACR Docker login is managed by the user's Docker credential helper. Neither credential belongs in source files.

```powershell
python scripts/prepare_dm_count_fc.py
docker build --platform linux/amd64 --provenance=false `
  --build-arg PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/ `
  -t crpi-na3xqyskfx1i4i93.cn-shanghai.personal.cr.aliyuncs.com/wby-workspace/wby-images:dm-count-qnrf-20261111-16ef954a `
  artifacts/aliyun_fc/dm-count-qnrf/context
docker push crpi-na3xqyskfx1i4i93.cn-shanghai.personal.cr.aliyuncs.com/wby-workspace/wby-images:dm-count-qnrf-20261111-16ef954a
python scripts/deploy_dm_count_fc.py --image-digest sha256:YOUR_PUSHED_DIGEST
```

Local model verification must use `D:/Anaconda/envs/Alphapose/python.exe` with that environment's DLL directories on PATH, as required by `AGENTS.md`. Run `scripts/verify_dm_count_service.py` before deployment and `scripts/verify_dm_count_fc.py` after deployment. The cloud test performs at most five authorized requests in a 300-second test window and suspends function concurrency on failure.

Deployment artifacts, test reports and density output are under ignored `artifacts/aliyun_fc/dm-count-qnrf/`. HTTP requests use Alibaba Cloud ACS3 signatures with the CLI's cached OAuth STS session. Keys and tokens are not copied into the service image, source files or deployment reports.

After cloud verification, upload a single frame with `python scripts/call_dm_count_fc.py path/to/frame.png`. Add `--density-output density.npz` to download density mass. The client refreshes the existing CLI session and signs the request; it does not print credentials or start a video loop.

## Cost controls

The first trial budget is ¥10 for one camera. Configuration uses a Tesla GPU with 16 GiB VRAM, 4 vCPU, 8 GiB RAM, instance concurrency 1, function concurrency limit 1, minimum instances 0, a 60-second request timeout and the platform-required minimum idle timeout of 300 seconds. There is no video capture loop, timer trigger, provisioned GPU pool, NAS or dedicated paid ACR instance.

The test request/time limits limit this verification workload; they do not implement a provider-side ¥10 spending cap. FC billing is delayed. Inspect cloud results and active instance reclamation separately from the later bill. A function with minimum instances 0 can scale to zero after requests stop.

To suspend future requests while retaining the deployed configuration:

```powershell
aliyun fc put-concurrency-config --function-name crowd-dm-count-qnrf `
  --reserved-concurrency 0 --profile crowd-control --region cn-shanghai
```

Restore the concurrency limit to `1` to permit requests again.
