# CIFAR-10 Image Classifier: A Small CNN and What Augmentation Changed

A 3-block CNN built in PyTorch and trained from scratch on CIFAR-10.

- **Final test accuracy: 78.2%** (7,820 of 10,000 images; macro F1 0.78)
- Data augmentation raised validation accuracy from 73% to 79% and cut the best validation loss from 0.79 to 0.61
- Adding weight decay on top gave no clear improvement

---

## Problem and Metric

Predict which of 10 classes a 32×32 RGB image belongs to: airplane, automobile, bird, cat, deer, dog, frog, horse, ship or truck.

The classes are balanced, so **accuracy** is the main metric (random guessing gives about 10%). Per-class precision, recall and F1 are also reported, because overall accuracy hides weak classes such as cat.

---

## Data

| Split | Images | Used for |
| --- | --- | --- |
| Train | 40,000 | Learning the weights |
| Validation | 10,000 | Choosing the checkpoint and the experiment |
| Test | 10,000 | Final evaluation of the selected model |

Training and validation come from the Kaggle version of CIFAR-10 (stratified 80/20 split, `random_state=42`). Kaggle's test images have no public labels, so the final evaluation uses the official labelled test set from `torchvision`.

---

## Model

| Stage | Output shape |
| --- | --- |
| Input | 3 × 32 × 32 |
| Conv 3×3 → ReLU → MaxPool | 32 × 16 × 16 |
| Conv 3×3 → ReLU → MaxPool | 64 × 8 × 8 |
| Conv 3×3 → ReLU → MaxPool | 128 × 4 × 4 |
| Flatten → Linear | 10 |

113,738 trainable parameters.

**Training setup (same for all experiments):** Adam, learning rate 1e-3, batch size 256, 30 epochs, cross-entropy loss. The checkpoint with the lowest validation loss is kept.

---

## Experiments

Each experiment changes one thing from the previous one. Epochs are counted from 0.

| Experiment | What changed | Best val loss (epoch) | Best val accuracy (epoch) | Highest train accuracy (epoch) | Saved checkpoint: val accuracy / macro F1 |
| --- | --- | --- | --- | --- | --- |
| A. Baseline | No augmentation | 0.7911 (8) | 74.25% (12) | 98.31% (26) | 73% / 0.73 |
| **B. Augmentation (selected)** | Random crop (padding 4) + horizontal flip (p = 0.2) | **0.6144 (27)** | about 79.3% (27) | 81.38% (29) | **79% / 0.79** |
| C. Augmentation + weight decay | B + `weight_decay=1e-4` | 0.6225 (28) | 79.31% (27) | 80.80% (29) | 79% / 0.79 |

Training accuracy for B and C is measured on augmented images, which are harder than the originals.

- **A** overfits: validation loss rises after epoch 8 while training loss keeps falling.
- **B** reduces the overfitting and improves validation accuracy by about 6 percentage points.
- **C** performs about the same as B, so the simpler model B was selected.

**Baseline**

![Baseline loss and accuracy curves](images/baseline_curves.png)

**With augmentation**

![Augmented model loss and accuracy curves](images/augmented_curves.png)

---

## Final Test Results

Only the selected model (B) was evaluated on the test set.

| Accuracy | Macro precision | Macro recall | Macro F1 |
| --- | --- | --- | --- |
| **78.2%** | 0.78 | 0.78 | 0.78 |

### F1 by class

| Class | A. Baseline (val) | B. Augmentation (val) | C. + weight decay (val) | B. Final model (test) |
| --- | --- | --- | --- | --- |
| airplane | 0.74 | 0.81 | 0.80 | 0.80 |
| automobile | 0.84 | 0.89 | 0.89 | 0.90 |
| bird | 0.63 | 0.70 | 0.70 | 0.69 |
| cat | 0.56 | 0.64 | 0.64 | 0.60 |
| deer | 0.70 | 0.76 | 0.77 | 0.74 |
| dog | 0.64 | 0.70 | 0.70 | 0.70 |
| frog | 0.80 | 0.84 | 0.84 | 0.83 |
| horse | 0.77 | 0.82 | 0.81 | 0.83 |
| ship | 0.81 | 0.90 | 0.89 | 0.87 |
| truck | 0.82 | 0.88 | 0.87 | 0.87 |

### Error analysis

![Confusion matrix on the test set](images/confusion_matrix.png)

- **Cat and dog** are confused most: 192 cats were predicted as dogs and 119 dogs as cats. Cat has the lowest recall (0.58). The two have similar body shapes, and the details that separate them are mostly lost at 32×32.
- **Automobile and truck** (106 errors in total) and **horse → deer** (68) may also come from similar shapes.
- **Untested hypothesis:** ship/airplane errors (119 in total) may come from shared blue backgrounds, and bird → deer (85) from similar outdoor scenes.

---

## Limitations and Next Steps

- Training accuracy reached only about 81% and training loss was still falling at the last epoch, so the model is probably too small or undertrained. Next: longer training, more capacity, batch normalization and a learning-rate schedule.
- Each experiment was run once without a fixed training seed, so small differences, such as B vs C, are not meaningful.
- The explanations for the errors have not been tested. Viewing the misclassified images would be a first check.

---

## How to Run

Requires Python 3.11 and a CUDA GPU.

1. Install the packages:

   ```bash
   pip install torch torchvision pandas numpy scikit-learn matplotlib pillow jupyter
   ```

2. Download the [Kaggle CIFAR-10 data](https://www.kaggle.com/c/cifar-10/data) and place it at the repository root:

   ```
   datasets/cifar-10/train/            # extracted PNG images
   datasets/cifar-10/trainLabels.csv
   ```

3. Run `notebooks/analysis.ipynb` from top to bottom. The official test set downloads automatically.

Checkpoints are not included in the repository, so the first run trains all three models. Exact numbers will vary slightly between runs.

---

## Project Structure

```
cifar10_image_classifier
├── images
│   ├── baseline_curves.png
│   ├── augmented_curves.png
│   └── confusion_matrix.png
├── notebooks
│   └── analysis.ipynb
└── README.md
```
