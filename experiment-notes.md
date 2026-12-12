# Experiment notes

## RVO-MIS

The [platform comparison](https://github.com/vsi-lab/RVOMIS#reproducibility-and-platform-notes) describes differences in feature matching between Windows and Linux. The Python and MATLAB backends were compared using matched feature correspondences.

## BCG-Former

The [preprint, Section III.A](https://arxiv.org/pdf/2607.15639#page=3) reports three transformer blocks, 50 epochs and 0.1 label smoothing on an NVIDIA RTX A6000. The [public implementation at b2c6fa6](https://github.com/vsi-lab/BCGFormer/tree/b2c6fa6263607e28dbbd64181b9d724594854322) uses two blocks and no label smoothing. Its example benchmark runs for 100 epochs. These settings differ from those used for the reported accuracy.

## FedTTA

The [archived round 50 log](https://github.com/vsi-lab/federated-tta/blob/5dc0d73cd1d083e7ba70c976d8f512a4f75726d8/checkpoints_fedtta/metrics.jsonl#L50) records 83.406% accuracy before adaptation and 89.642% afterward. The log does not identify a single severity level. The [evaluation at 5dc0d73](https://github.com/vsi-lab/federated-tta/tree/5dc0d73cd1d083e7ba70c976d8f512a4f75726d8#interpreting-results) pools all five fog severities. The archived runs lack complete training settings, so a controlled comparison requires a new run.
