
# JanSeva AI - Model Card

## Model Purpose

Suggest a responsible department based on the
text of a citizen grievance.

## Model Type

Supervised multiclass text classification.

## Feature Extraction

TF-IDF with unigram and bigram features.

## Supported Classes

- Water Supply
- Electricity
- Municipal Services
- Healthcare
- Transport
- Education
- Revenue Services
- Sanitation

## Training Data

Synthetic English-language complaint templates.

## Evaluation Method

Template-group-aware training and testing separation.

Model selection should use cross-validation
on the training data.

The held-out test set should be used for
final evaluation.

## Verified Evaluation Results

Selected Model: Pending verification

Accuracy: Pending verification

Macro Precision: Pending verification

Macro Recall: Pending verification

Macro F1-score: Pending verification

## Intended Use

Educational demonstrations and human-assisted
department recommendations.

## Prohibited Use

Autonomous public service decisions,
citizen eligibility decisions or production
deployment without additional validation.

## Limitations

- Synthetic data.
- Limited linguistic diversity.
- Potential classification errors.
- Ambiguous and multilingual complaints.
- Limited real-world generalization.
- Probability scores may not be calibrated.

## Human Oversight

Users should be able to review and override
the recommended department.

## Future Evaluation

Evaluate representative real-world complaints,
multilingual inputs, spelling errors,
ambiguous requests and previously unseen topics.
