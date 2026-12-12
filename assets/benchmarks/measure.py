"""Run from a directory containing the two pinned Git checkouts. No dataset or trained weights required."""
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

import torch
import torchvision

repos = {"BCGFormer": "b2c6fa6263607e28dbbd64181b9d724594854322",
         "federated-tta": "5dc0d73cd1d083e7ba70c976d8f512a4f75726d8"}
for folder, sha in reversed(repos.items()):
    if subprocess.check_output(["git", "-C", folder, "rev-parse", "HEAD"], text=True).strip() != sha:
        raise ValueError(f"Check out {sha} in {folder}")
    sys.path.insert(0, str(Path(folder).resolve()))

from main import build_model as bcg
from scripts.fedtta_resnet18 import build_model as resnet

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.manual_seed(42)
cpu = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
           if line.startswith("model name"))
print(json.dumps(dict(cpu=cpu, torch=torch.__version__, torchvision=torchvision.__version__, commits=repos)))
with torch.inference_mode():
    for name, model, shape in [("BCG-Former", bcg(103, 9, 5), (1, 103, 5, 5)),
                               ("FedTTA ResNet-18", resnet("cpu"), (1, 3, 32, 32))]:
        model.eval()
        x = torch.randn(shape)
        for _ in range(50):
            model(x)
        times = []
        for _ in range(500):
            start = time.perf_counter_ns()
            model(x)
            times.append((time.perf_counter_ns() - start) / 1e6)
        print(json.dumps(dict(model=name, shape=shape, parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
                              median_ms=statistics.median(times), p95_ms=sorted(times)[474], samples_ms=times)))
