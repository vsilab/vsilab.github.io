# Experiment notes

## RVO-MIS

The [platform comparison](https://github.com/vsi-lab/RVOMIS#reproducibility-and-platform-notes) describes differences in feature matching between Windows and Linux. The Python and MATLAB backends were compared using matched feature correspondences.

## BCG-Former

The [reference implementation](https://github.com/vsi-lab/BCGFormer/tree/315aa8d5fe5d080179cbd51ea128de7e06ddc8a7) uses three transformer blocks, 50 epochs and 0.1 label smoothing as described in [Section III.A of the preprint](https://arxiv.org/pdf/2607.15639#page=3). Synthetic CPU tests covered five training runs and checkpoint loading. Accuracy on the original datasets remains unverified for this revision.

The [earlier implementation](https://github.com/vsi-lab/BCGFormer/tree/b2c6fa6263607e28dbbd64181b9d724594854322) used two blocks and no label smoothing. Its checkpoints can still be loaded with the current helper.

## FedTTA

The [archived round 50 log](https://github.com/vsi-lab/federated-tta/blob/5dc0d73cd1d083e7ba70c976d8f512a4f75726d8/checkpoints_fedtta/metrics.jsonl#L50) records 83.406% accuracy before adaptation and 89.642% afterward. The log does not identify a single severity level. The [evaluation at 5dc0d73](https://github.com/vsi-lab/federated-tta/tree/5dc0d73cd1d083e7ba70c976d8f512a4f75726d8#interpreting-results) pools all five fog severities. The archived runs lack complete training settings, so a controlled comparison requires a new run.
