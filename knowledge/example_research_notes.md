# Example Research Notes (Demo Material)

> **This file is example/demo content shipped with the project so you
> have something to test retrieval against immediately. Replace it
> with your own research notes, or add new files alongside it.**

## Indoor Semantic Segmentation: RGB vs RGB + Depth

Indoor scenes are difficult for pure RGB segmentation because many
objects share color and texture but differ mainly in geometry -- a
white wall and a white cabinet door can be nearly indistinguishable in
color space. Depth channels (from structured light, stereo, or ToF
sensors) add geometric cues that can help separate objects at similar
color but different distance from the camera, and can help at object
boundaries where color contrast is low.

Common indoor RGB-D benchmarks include NYU Depth V2 and SUN RGB-D.
Both provide per-pixel semantic labels alongside aligned depth maps.
Reported gains from adding depth vary substantially by architecture,
fusion strategy (early fusion, late fusion, cross-attention fusion),
and which classes are evaluated -- gains are often concentrated in a
handful of geometry-distinguishable classes (e.g. "bed" vs "floor")
rather than uniform across all classes.

## Dataset Splitting Notes

For indoor scene datasets specifically, scenes are often captured as
video sequences of the same room from many nearby viewpoints. A naive
random frame-level train/test split can put frames from the *same
physical scene* in both the training and test sets. Because
consecutive or nearby frames of the same room are highly correlated,
this inflates reported performance relative to a true held-out
generalization test. Scene-level or sequence-level splitting (holding
out entire rooms/scenes rather than individual frames) is generally
considered more representative of real generalization performance for
this kind of data.

## Data Leakage Checklist (General)

- **Train/test contamination**: any sample (or near-duplicate/frame
  from the same sequence) appearing in both splits.
- **Target leakage**: a feature that encodes the label indirectly
  (e.g. a preprocessing step that used label information).
- **Preprocessing leakage**: normalization statistics, PCA components,
  or vocabulary/tokenizers fit on the full dataset (including test
  data) before splitting.
- **Duplicate samples**: exact or near-duplicate images/rows split
  across train and test.
- **Temporal leakage**: using future information to predict the past
  in time-ordered data.

## Evaluation Metrics for Segmentation

Accuracy alone is a poor metric for semantic segmentation because
class frequency in indoor scenes is highly imbalanced (floor and wall
pixels vastly outnumber small object classes like "remote" or
"switch"). Mean Intersection-over-Union (mIoU) is the standard
aggregate metric, but it should generally be reported alongside
**per-class IoU** -- a model can post a strong mIoU while performing
poorly on the specific rare classes a project actually cares about.
Dice coefficient is common in medical/biomedical segmentation and is
closely related to IoU but weights differently at class imbalance
extremes.

## Ablation Study Notes

When claiming that a specific architectural addition (e.g. a depth
fusion branch) is responsible for a performance gain, the standard way
to isolate that effect is a controlled ablation: same backbone, same
training schedule, same data, same hyperparameter tuning budget, with
the component present vs absent as the only difference. Without this
control, an observed gain could instead come from incidental
differences -- extra parameters, a different effective learning rate
from the added branch, additional training time, or minor data
augmentation differences.

## Baselines

A "baseline" is only meaningful as a fair comparison point when it
receives comparable capacity, comparable training budget, and
comparable tuning effort to the proposed method. Comparing a
lightly-tuned baseline against an extensively-tuned proposed method
(or a much smaller baseline against a much larger proposed model)
tends to overstate the proposed method's advantage.

## Overfitting Signals

Watch for: validation loss diverging from training loss while training
loss keeps improving; large gaps between train and validation/test
metrics; performance that degrades sharply on a slightly different
data distribution (e.g. a different building, different lighting)
even though held-out metrics on the original distribution look strong.
Small held-out sets are especially prone to noisy, non-reproducible
metric swings that can be mistaken for real improvement or regression.
