# UCS551 submission audit

The assignment asks for one ZIP. For evaluation, use the project files under thaparsathi. Never include credentials, databases or virtual environments. Add group members and roll numbers according to your instructor's directions.

| Task | Implementation and evidence |
| --- | --- |
| 1. Collection and annotation | research/topics.txt, prepare.py, raw.csv and processed.csv document a synthetic demonstration. Web consent form, export.py and research/collect.py support voluntary collection. Genuine student data collection, annotation and reviewer agreement remain outstanding. |
| 2. EDA | 01_Preprocessing.ipynb handles missing and duplicate queries, NFC normalization, case and punctuation, tokens, class counts and splits. Stopwords remain for short mixed sentences. Template groups stay together. |
| 3. Representations | common.py and ml.py compare word counts, word TF-IDF and character 3–5-grams, with and without top-120 chi-square selection. |
| 4. Traditional ML | 02_Machine_Learning.ipynb compares KNN, CART, Random Forest and multinomial NB with three training folds grouped by topic. |
| 5. DNN | 03_NumPy_DNN.ipynb and network.py implement configurable widths, random/Xavier/He weights, four hidden activations, softmax, cross-entropy, shuffled batches and manual gradients. verify.py uses finite differences. |
| 6. Optimizers | optimizers.py and experiments.py use full batch, stochastic, mini-batch, momentum, RMSProp and Adam. Same initial seed and partitions. dnn.csv includes rates, steps, budgets, time and final loss-change variability. |
| 7. Tuning | experiments.py uses a systematic validation search across depth, width, activation, initialization, rate, batch size, epochs and momentum. |
| 8. Regularization | L1, L2, inverted dropout, early stopping with best-weight restoration and unregularized comparison. Report pages 3–4 and history.csv. |
| 9. Evaluation | results/ml.csv and dnn.csv contain accuracy, macro precision and recall, macro and weighted F1, one-vs-rest AUC and timings. Individual prediction CSVs and challenge.csv support error analysis. |

The report includes class counts and lengths, feature selection, optimizer loss and time, training/validation loss, activation curves, rates, batch sizes, regularization, confusion matrices and ML versus DNN comparisons. Page 5 discusses errors. The original lab archive supplied examples of preprocessing, NB, KNN, CART, feature selection and a binary scratch network. The new notebooks adapt these topics to multilingual campus intent routing.

The synthetic split is 960 training, 240 validation and 240 test questions with repeated frames. The initial trials also explored reduced character inputs before selecting full word TF-IDF for the reported neural comparisons. Treat these results as exploratory. Before making real-world claims, lock the design and evaluate once on new independent student questions. Do not claim survey results from the generated rows.
