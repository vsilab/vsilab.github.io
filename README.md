# VSI Lab website

Source for the Vision Systems and Intelligence Lab website, University of Arizona.

All content lives in plain text files in `_data/`. You edit those files directly on github.com. On every commit a GitHub Action regenerates the HTML pages (`index.html`, `research.html`, …) and commits them, and GitHub Pages publishes them within a minute or two. You do not need to install anything. Do not edit the `.html` files by hand; they are overwritten.

## One-time setup

1. Create a repository (for example `vsi-lab/vsi-lab.github.io`) and upload everything in this folder.
2. In the repository, open **Settings → Pages** and set **Source** to **Deploy from a branch**, branch **main**, folder **/ (root)** (the default).
3. Open the **Actions** tab and confirm that "Build site" finishes with a green check.

## Everyday updates

To edit a file on github.com, open it, click the pencil icon, make the change, and click **Commit changes**.

| Task | File | What to do |
|---|---|---|
| New paper accepted | `_data/publications.yml` | Copy any entry, paste it at the top, edit it, and add `status: to-appear`. It appears under **To Appear**. |
| Paper now published | `_data/publications.yml` | Delete the `status: to-appear` line and add `url:` with the DOI link. It moves to its own section. |
| New student | `_data/people.yml` | Add an entry under `members`. Upload the photo to `assets/people/` and write its file name after `photo:`. |
| Student graduates | `_data/people.yml` | Move the entry from `members` to `alumni`. Set `group`, `years`, and `now` (current position), and remove `photo`. |
| New service role or award | `_data/service.yml` | Add a line to the right group. |
| New course or program | `_data/teaching.yml` | Add an entry. |
| Research text, figures, sponsors | `_data/research.yml` | Edit the direction. Figures go in `assets/figures/`. |
| Bio, photo, CV link, contact | `_data/site.yml` | Edit the text. Upload `assets/cv.pdf` and set `cv: assets/cv.pdf` to show a CV link. |

Every file explains its own fields at the top.

## Format rules

- Keep the two-space indentation exactly as in the existing entries.
- If a value contains a colon, wrap it in double quotes, for example `title: "RVO-MIS: Robust Visual Odometry"`.
- If a build fails after a commit, the Actions tab shows the line with the problem. Fix it and commit again; the previous version of the site stays online until then.

## Photos and figures

- Portraits: a JPEG of about 640×800 pixels (4:5) keeps pages fast. The site shows photos in black and white and switches to color on hover.
- Research figures: a wide image on a white background. If a file is missing, the figure shows a quiet blank panel instead of a broken image.

## Preview on your own computer (optional)

```
pip install pyyaml
python3 _build/build.py --in-place
```

Then open `index.html`.

## Image credits (home-page visual and Research-page overview figures)

The overview figures are drawn by `_build/figures/make_figures.py`. They use:

- Fundus photograph: Mikael Häggström, Wikimedia Commons, CC0 (distributed with scikit-image).
- Coffee photograph: Rachel Michetti, CC0; rocket launch photograph: SpaceX, public domain (both distributed with scikit-image).
- Brain template: MNI ICBM152 2009 nonlinear symmetric template, © McConnell Brain Imaging Centre, Montreal Neurological Institute; region coordinates from Seitzman et al. (2018). Both are distributed with nilearn.
- OCT B-scan and retinal layer annotations: NR206 dataset sample (He et al., "Exploiting multi-granularity visual features for retinal layer segmentation in human eyes," Front. Bioeng. Biotechnol. 11:1191803, 2023; github.com/Medical-Image-Analysis/Retinal-layer-segmentation).
- Distribution-shift panel (Research): accuracy and confidence of a classifier on ViT-B/16 features as scikit-learn handwritten digits degrade; script in _build/figures/sources/shift_eval_digits.py.
- Token pruning on the home banner: computed with a pretrained ViT-B/16 (Dosovitskiy et al., 2021; weights from the timm release, Apache-2.0) using EViT-style pruning (Liang et al., ICLR 2022); script in _build/pruning/.
- Team portraits: each student photo is shown with a small zoom and anchor (`_data/portrait-framing.json`, applied with CSS) so heads appear at one size with the eyes at one height; the photo files are not changed. After adding or replacing a photo, measure it and refresh the framing with `python3 _build/portraits/frame.py` (head size and eye position come from `_build/portraits/faces.json`); a photo without an entry is shown as it is.
- Research page pictures: drawn by _build/figures/make_works.py (light and dark versions). Multimodal sentiment: the four neutral subtypes of the lab's hierarchical neutral supervision study (Fig. 1b). DVT deferral: the four categories of the lab's compression ultrasound dataset and the selective-prediction scheme of the lab's DVT selective-prediction study (Fig. 1). Ocular deferral: held-out operating points of the lab's selective prelabeling study. Slide patch selection: the lab's efficient WSI classification study (TCGA-BRCA, Fig. 5). Endoscope motion: a frame of SCARED sequence 1 and the camera path (x, y, z) over its 197 frames for the ground truth and RVO-MIS, origin-aligned, read from Figs. 3 and 6 of the lab's RVO-MIS paper (MIDL 2026), lightly smoothed to remove pixel read-out noise, and drawn as a top view (x-z plane) at equal scale. Test-time adaptation: accuracy on CIFAR-10-C fog (severity 5) after 50 communication rounds (3 clients), for FedAvg and for FedTTA before and after label-free adaptation, from the metrics in github.com/vsi-lab/federated-tta (SPIE DCS 2026), drawn as bars on a scale from 80% to 90% that is marked under them; the fog, snow and frost pictures are made with the ImageNet-C corruption code (imagecorruptions; fog and snow shown at severity 3, frost at severity 1) on the scikit-image launch-pad photograph. Rehabilitation exercise: illustrative sit-to-stand frames from C-MHAD (Fig. 1 of the lab's repetition-counting study; faces blurred by the authors and softened here) with pose keypoints estimated on them by YOLOv8-pose; the count under each frame illustrates how the VLM path (a temporal head on frozen Qwen3-VL features) adds one repetition once the stand is complete; the 75% exact-count rate in its line on the Research page is the study's leave-one-subject-out result (60 recordings of 120 s). Brain connectivity: region graph on the MNI template (below); the graph-transformer attention (node shade) is a schematic; the subject embedding is the t-SNE of graph-level representations from the lab's structure-guided transformer study (ABIDE, Fig. 3, k = 2), point centres read from the figure, converted to t-SNE units with its axis ticks and drawn at equal aspect.
- Ultrasound images: compression ultrasound frames (Lee and Srivastav, DVT selective prediction) and ocular B-scan views (Poonkundran et al., selective prelabeling), Fig. 1 of each. Home slide II: the stack of training clips from Fig. 2b (overview) of the lab's DVT video-classification study, each card one clip sampled uniformly from the same examination video; beside it, one embedding vector per clip (a frozen VideoMAE encoder and a token mean give one vector per clip, which the temporal fusion then reads in order). The vectors are a schematic: their values are not model output, five cells stand for each vector, and the paper uses eight clips per video.
- Home slide II, endoscope motion: a frame of SCARED sequence 1 and the RVO-MIS camera path with ground truth (same source as the Research page picture). Functional connectome: the region graph of the Research page picture, on the MNI template.
- Robot 3D mapping images: DeBough, Koh, and Lee, Gaussian splatting SLAM on a TurtleBot 4, Figs. 1 and 2 (camera frame, online map from the same pose, and full-room map).
- Home-page photographs (The Thinker, Musée Rodin garden, Paris; Winged Victory of Samothrace, Louvre; both taken September 30, 2026, and credited on their slides) and multimodal input photographs: Eungjoo Lee. The home-page fundus photograph is the CC0 image credited below.
- Token pruning photograph (Winged Victory of Samothrace, Louvre): Eungjoo Lee.
- Robot photographs: Koh et al., language-guided object retrieval, Fig. 1; the robot is in Shinkyu Park's lab at KAUST.
- EB Garamond typeface: SIL Open Font License.
