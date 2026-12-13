"""Private JSON-lines PyTorch worker; run directly with Alphapose Python.

This file intentionally imports no crowd_control_agent modules: the neural
environment can use an older Python than the orchestration environment.
"""

import json
import os
from pathlib import Path
import sys
import tempfile


if Path(sys.executable).parent.name.casefold() != "alphapose":
    raise SystemExit("Deep ensemble worker requires the Alphapose interpreter")

import torch
from torch import nn


MEMBERS = 5
SCHEMA = 1


class ResidualMLP(nn.Module):
    def __init__(self, inputs, width):
        super().__init__()
        self.input = nn.Sequential(nn.Linear(inputs, width), nn.SiLU())
        self.residual = nn.Sequential(nn.Linear(width, width), nn.SiLU(), nn.Linear(width, width))
        self.head = nn.Linear(width, 3)

    def forward(self, x):
        h = self.input(x)
        return self.head(h + self.residual(h))


def audit():
    return {"interpreter": sys.executable, "torch_version": str(torch.__version__),
            "members": MEMBERS, "architecture": "ResidualMLP", "device": "cpu"}


def tensor(data):
    return torch.tensor(data, dtype=torch.float32, device="cpu")


class Ensemble:
    def __init__(self, inputs, width, seed):
        self.models = []
        self.generators = []
        for i in range(MEMBERS):
            torch.manual_seed(seed + i)
            self.models.append(ResidualMLP(inputs, width))
            self.generators.append(torch.Generator().manual_seed(seed + 1000 + i))
        self.optimizers = None

    def train(self, records, epochs, lr, *, pretrain=False):
        x = tensor([r[0] for r in records])
        y = tensor([r[1] for r in records])
        if pretrain:
            self.location = y[:, :2].mean(dim=0)
            self.scale = y[:, :2].std(dim=0, unbiased=False).clamp(min=tensor([.05, 1.]))
        continuous = (y[:, :2] - self.location) / self.scale
        if self.optimizers is None:
            self.optimizers = [torch.optim.Adam(model.parameters(), lr=lr) for model in self.models]
        for model, optimizer, rng in zip(self.models, self.optimizers, self.generators):
            model.train()
            n = len(x)
            bootstrap = torch.randint(n, (n,), generator=rng) if pretrain else torch.arange(n)
            for _ in range(epochs):
                ids = bootstrap[torch.randperm(n, generator=rng)]
                for batch in ids.split(64):
                    output = model(x[batch])
                    loss = (nn.functional.mse_loss(output[:, :2], continuous[batch])
                            + nn.functional.binary_cross_entropy_with_logits(output[:, 2], y[batch, 2]))
                    optimizer.zero_grad()
                    loss.backward()
                    optimizer.step()

    def save(self, path, metadata, width):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".deepens-", delete=False) as f:
            tmp = Path(f.name)
        try:
            # The torch zip writer rejects some Windows temporary filenames
            # when given a path directly; a binary stream is portable.
            with tmp.open("wb") as stream:
                torch.save({"schema": SCHEMA, "metadata": metadata, "width": width,
                            "location": self.location, "scale": self.scale,
                            "states": [m.state_dict() for m in self.models],
                            "training_runtime": audit()}, stream)
            os.replace(tmp, path)
        finally:
            if tmp.exists():
                tmp.unlink()

    @classmethod
    def load(cls, path, inputs, binding):
        obj = torch.load(path, map_location="cpu", weights_only=True)
        if obj["schema"] != SCHEMA or len(obj["states"]) != MEMBERS or obj["metadata"]["binding"] != binding:
            raise ValueError("Checkpoint schema, scene, action menu or physical feature bounds mismatch")
        ens = cls(inputs, obj["width"], obj["metadata"]["seed"])
        ens.location, ens.scale = obj["location"], obj["scale"]
        for model, state in zip(ens.models, obj["states"]):
            model.load_state_dict(state)
        return ens, obj["metadata"], obj["training_runtime"]

    @torch.no_grad()
    def posterior(self, features, arms):
        x = tensor(features)
        for model in self.models:
            model.eval()
        draws = torch.stack([model(x) for model in self.models])
        draws[:, :, :2] = draws[:, :, :2] * self.scale + self.location
        draws = draws.reshape(MEMBERS, -1, arms, 3)
        delta = draws[..., 1] - draws[:, :, :1, 1]
        return {"mean": draws.mean(0).tolist(), "std": draws.std(0, unbiased=False).tolist(),
                "delta_mean": delta.mean(0).tolist(), "delta_std": delta.std(0, unbiased=False).tolist()}


def main():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    ensemble = None
    for line in sys.stdin:
        try:
            msg = json.loads(line)
            command = msg["command"]
            if command == "audit":
                reply = audit()
            elif command == "train":
                ensemble = Ensemble(msg["inputs"], msg["width"], msg["metadata"]["seed"])
                ensemble.train(msg["records"], msg["epochs"], msg["lr"], pretrain=True)
                ensemble.save(msg["path"], msg["metadata"], msg["width"])
                reply = audit()
            elif command == "load":
                ensemble, metadata, trained_by = Ensemble.load(msg["path"], msg["inputs"], msg["binding"])
                reply = {"metadata": metadata, "training_runtime": trained_by}
            elif command == "update":
                ensemble.train(msg["records"], msg["epochs"], msg["lr"])
                reply = {"trained_records": len(msg["records"])}
            elif command == "predict":
                reply = ensemble.posterior(msg["features"], msg["arms"])
            else:
                raise ValueError("Unknown DeepEns worker command")
            print(json.dumps({"ok": reply}, allow_nan=False), flush=True)
        except Exception as exc:
            print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}), flush=True)


if __name__ == "__main__":
    main()

