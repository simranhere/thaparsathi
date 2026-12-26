# ThaparSathi | UCS551

Open ThaparSathi.html in a browser after extracting the ZIP. No server, API key or Python installation is needed for chat. Try “Hostel di fees kinni aa?”, “When will my MST start?” or “ਲਾਇਬ੍ਰੇਰੀ ਦਾ ਸਮਾਂ”. Links need internet. This unofficial guide classifies one question at a time and shows fixed English responses. It does not access student records.

## Read the experiment

Start with Report.pdf. The three numbered Jupyter notebooks contain the implementation. Run them in sequence, each in a fresh kernel, from this directory. Alternatively, reproduce all outputs in a working copy from Terminal on macOS with Python 3.12 installed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Optional notebook interface: install jupyterlab into this environment and run jupyter lab. The command-line version needs no Jupyter. Running the pipeline replaces generated outputs. Keep the original ZIP. Timings vary by processor and library build.

## Data and submission status

The assignment requires collection and annotation. The supplied run demonstrates the software on synthetic examples. No real student messages were provided or collected. Do not describe this as survey research. Confirm whether your instructor accepts generated data before submission. Add your group details and review your course's disclosure rules.

topics.txt stores one service, reference URL and guidance card followed by paired English and Punjabi topic lists. These links support the directory only. They are not sources of verbatim student queries. prepare.py expands the lists using four frames per style and assigns labels by construction. raw.csv includes the original synthetic strings. processed.csv adds normalized text and lengths. challenge.csv contains separately written synthetic probes kept out of tuning. Counts represent examples, not independent participants.

## Replacing the demo with donated questions

1. In a working copy, run python collect.py once per volunteer. Intake is local and voluntary. Ask students to phrase a question naturally without names, phone numbers, account details or personal disclosures. Never use private counselling messages. Review every row for identifiers. Exclude any sensitive data.
2. Copy reviewed intake.csv to survey.csv. Keep query, group and consent. Fill label, style and split. Have two reviewers assign the intended service independently and resolve disagreements. Separate mixed requests or exclude unresolved cases. Use the labels below exactly.
3. Choose English, Mixed or Gurmukhi for style. Keep all questions from a participant and any close paraphrases together. Assign train, validation or test by group, targeting about 70/15/15 while retaining all ten labels in each split. Collect enough distinct groups per class for three training folds and at least nine training examples per fold for KNN. Aim for diverse phrasing, not repeated templates.
4. Run python run.py. With survey.csv present it replaces synthetic training data. Review the new report, especially the illustrative error examples and the fixed synthetic challenge. Update narratives and the demo data notice in screen.html to reflect the new source, then run python build.py. Inspect errors and revise the report before submitting any new experiment. Never include identifiable intake files.

## Label guide

- Admissions covers entry criteria, seat allocation and applications.
- Fees covers tuition, payments, refunds and scholarships. Room charges go to Hostel.
- Hostel covers residence, mess and room changes.
- Exams covers test dates, seating and rechecking. Regular class schedules go to Academics.
- Placements covers recruitment by employers and internships.
- Attendance covers absences, attendance records and leave.
- Academics covers credits, electives, syllabi and registration for courses.
- Library covers books, catalogue access and library hours.
- Societies covers student clubs, festivals and club recruitment.
- Support covers TICC and counselling service navigation.

## Reproducibility and viva

The supplied lab materials informed the sequence of preprocessing, chi-square selection, KNN, Naive Bayes, trees and scratch neural training. The multiclass code is an independent NumPy implementation. No automatic differentiation is used.

- ml.py uses grouped three-fold grid search. BoW denotes word counts, Word denotes word TF-IDF, Char denotes within-word character TF-IDF and chi denotes 120 selected features.
- network.py and optimizers.py implement the neural model. experiments.py performs systematic tuning. Compare validation scores before looking at test results. Optimizer rates differ, so avoid claiming a universally superior optimizer.
- results/ml.csv and results/dnn.csv give metrics, seconds for refit or training and milliseconds for batch inference. Precision and recall are macro averages. AUC uses one-vs-rest. results/history.csv records each epoch. Files named after runs contain test predictions. verify.py checks gradients and recomputes accuracies.
- model.json contains the Naive Bayes parameters used by the browser. build.py embeds them in the HTML. The deployed model was chosen for simple offline inference. The validation winner is separately identified in the report. Scores are not calibrated probabilities. An unrelated question can still trigger a wrong card.
- challenge.py tests the clarification margin separately from the main test scores. Inspect results/challenge.csv for mistakes, including campus recruitment versus society recruitment.
