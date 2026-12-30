# Module Insight

**NLP-powered course review analysis and personalised module recommendations**

Module Insight is a research-led educational analytics application developed as my final-year Computer Science project at the University of Warwick (2024–2025). It combines natural language processing, topic modelling and recommendation logic with an interactive web and mobile application.

## Overview

Student reviews contain useful information about teaching quality, assessment, course content and learning experiences, but interpreting thousands of free-text reviews is difficult. Module Insight investigates how NLP can transform this unstructured feedback into actionable information for two audiences:

- **Students:** explore module-level and topic-level feedback, compare modules and receive recommendations tailored to their preferences.
- **Educators:** explore feedback for modules they teach, identify recurring strengths and concerns, and review suggested improvements informed by student feedback.

The project spans the full applied ML workflow, from exploratory data analysis and model experimentation to data aggregation, backend integration and a cross-platform interface.

## Research methodology

### Dataset and preprocessing

The analysis uses [Course Reviews on Coursera](https://www.kaggle.com/datasets/imuhammad/course-reviews-on-coursera), an existing course and review dataset. Initial exploration retained 58,729 university-course reviews (as reported in the academic poster) after joining metadata, removing duplicates, excluding missing and very short reviews, and filtering to relevant institutions. Further preprocessing and filtering were applied in later experiments.

The dataset is used as a proxy for university module feedback; it is not a collection of Warwick student evaluations.

### NLP pipeline

| Stage | Approach |
| --- | --- |
| Sentiment | Pretrained multilingual BERT sentiment model (`nlptown/bert-base-multilingual-uncased-sentiment`), compared with rating-derived sentiment labels. |
| Emotion | Pretrained GoEmotions BERT model (`monologg/bert-base-cased-goemotions-original`) to identify emotional responses. |
| Topic discovery | Gensim Latent Dirichlet Allocation (LDA), with experiments across topic counts, preprocessing strategies and coherence scores. |
| Topic and subtopic labelling | BART zero-shot classification (`facebook/bart-large-mnli`) alongside LDA-based topic discovery and labelling experiments. |
| Feedback aggregation | Module- and topic-level sentiment, emotion distributions, summaries and feedback features. |
| Educator guidance | Google Gemini used in preprocessing notebooks to generate summaries and improvement suggestions from structured feedback. |

The notebooks investigate alternative topic modelling approaches and evaluate their suitability for interpreting review themes. Pretrained transformer models are used for inference; this project does not claim to have trained them from scratch.

## Experimental evaluation

The following results are recorded in the original research notebooks or reported in the academic poster summarising the 2025 project. The poster distinguishes the original evaluation from the later interface redesign.

| Experiment | Recorded result | Interpretation |
| --- | ---: | --- |
| [Sentiment evaluation](Data_Preprocessing_Labelling/sentiment_performance.ipynb) | 98.49% agreement | Agreement between text-based sentiment and rating-derived labels on the notebook's training partition; ratings are a proxy, not independently annotated ground truth. |
| [Emotion evaluation](Data_Preprocessing_Labelling/emotion_performance.ipynb) | 88% | Manual inspection of 100 examples. Confusion between closely related emotion classes was observed. |
| BART zero-shot topic classification (2025 project report, as summarised in the academic poster) | 91% | Manual assessment on 100 reviews; not a held-out benchmark. |
| [Subtopic evaluation](Data_Preprocessing_Labelling/subtopics_LDA.ipynb) | 85% | Manual evaluation of a random subset of 100 reviews. Topic misclassification can propagate to subtopics. |
| [LDA experiments](Data_Preprocessing_Labelling/topic_modelling_unsupervised_improved.ipynb) | Coherence and perplexity | Multiple topic counts and text processing strategies were compared to investigate interpretability and model fit. |

These are exploratory evaluations, not independently reproduced held-out benchmark results. The small manual evaluation samples and proxy sentiment labels limit conclusions about generalisation.

### Application evaluation (2025 prototype)

The academic poster reports these small-scale evaluations of the original prototype:

- A preliminary survey of 10 students informed the requirements.
- Student recommendation logic achieved 100% precision and recall in three exact-match test scenarios; this validates those rule-based scenarios, not general recommendation performance.
- Educator guidance covered the identified improvement areas and averaged 22 actionable suggestions across three sets.
- Six student testers found navigation easy and selection insights useful; five found educator guidance useful.

These results relate to the 2025 prototype, not to a new user study of the 2026 interface. They demonstrate feasibility and perceived usefulness, not causal learning or teaching improvements.

## System architecture

```mermaid
flowchart TD
    A["Course reviews + course metadata"] --> B["Exploration and preprocessing"]
    B --> C["BERT sentiment and emotion inference"]
    B --> D["LDA and BART topic experiments"]
    C --> E["Module and topic aggregation"]
    D --> E
    E --> F["Gemini-assisted summarisation and educator feedback"]
    F --> G["Processed data and SQLite"]
    G --> H["Flask REST API"]
    H --> I["React Native / Expo"]
    I --> J["Student recommendations and review insights"]
    I --> K["Educator feedback and improvement suggestions"]
```

Research and inference are primarily performed offline in Jupyter notebooks. The application consumes precomputed module and topic analyses through the Flask backend rather than executing the NLP models each time a user loads a page.

### Student recommendation logic

The recommendation endpoint filters candidate modules according to user preferences for subject categories, overall feedback and selected topics. The submitted priority order determines the sequence of filters.

In the current application code, the sentiment-based filter uses a 70% positive-review threshold when feedback is prioritised, while topic filtering accepts modules with a matching selected aspect and at least 70% positive topic-level reviews. Recommendations use rules over precomputed NLP-derived and demonstration features rather than collaborative filtering or a learned ranking model. Topic statistics remain legacy estimates because exact review-level topic membership has not been revalidated.

### Educator feedback

Educators can select taught modules and explore stored aggregate feedback, topics and illustrative Gemini-generated improvement suggestions. Identifiable trend-dependent passages are omitted from the displayed advice; the remaining model-generated advice is not independently verified. The Gemini calls live in the preprocessing notebooks, not in the deployed application backend.

## Technology stack

| Area | Technologies |
| --- | --- |
| ML and NLP | Python, pandas, Hugging Face Transformers, PyTorch, Gensim, NLTK, scikit-learn |
| Research and exploration | Jupyter notebooks, Matplotlib |
| Backend | Flask, Flask-Login, SQLAlchemy |
| Database | SQLite |
| Frontend | React Native, Expo SDK 52, React Navigation, Axios |
| Generative AI | Google Gemini (offline feedback generation) |

## Repository structure

```text
.
├── Data_Preprocessing_Labelling/
│   ├── data_analysis.ipynb
│   ├── sentiment_emotion_labelling.ipynb
│   ├── sentiment_performance.ipynb
│   ├── emotion_performance.ipynb
│   ├── topic_modelling_*.ipynb
│   ├── subtopics_LDA.ipynb
│   ├── Module_Recommendations_Students_Initial.ipynb
│   ├── Teacher_Recommendations_Feedback.ipynb
│   └── app_data_preprocessing.ipynb
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── feedback_display.py   # Non-temporal display projection
│   ├── models.py
│   ├── routes/                 # Authentication, modules and recommendations
│   ├── processed_data.py      # Original module-import helpers
│   ├── populate_db.py         # Import processed module/topic CSVs
│   ├── seed/database4.db     # Account-free demo database
│   └── instance/              # Local runtime database (gitignored)
├── frontend/MyApp/
│   ├── App.js
│   ├── Screens/
│   ├── api/apiService.js
│   ├── UserContext.js
│   ├── ui/                    # Shared design, theme and summary presentation
│   └── package.json
├── ui-screenshot/            # Approved wireframes and tested web interface
├── tests/
└── requirements.txt
```

### Suggested notebook reading order

1. [Exploratory data analysis](Data_Preprocessing_Labelling/data_analysis.ipynb)
2. [Sentiment and emotion labelling](Data_Preprocessing_Labelling/sentiment_emotion_labelling.ipynb)
3. [Sentiment evaluation](Data_Preprocessing_Labelling/sentiment_performance.ipynb) and [emotion evaluation](Data_Preprocessing_Labelling/emotion_performance.ipynb)
4. [Topic experiments](Data_Preprocessing_Labelling/topic_modelling_experiments.ipynb), [improved unsupervised LDA](Data_Preprocessing_Labelling/topic_modelling_unsupervised_improved.ipynb) and [subtopic classification](Data_Preprocessing_Labelling/subtopics_LDA.ipynb)
5. [Student recommendation experiments](Data_Preprocessing_Labelling/Module_Recommendations_Students_Initial.ipynb), [educator feedback experiments](Data_Preprocessing_Labelling/Teacher_Recommendations_Feedback.ipynb) and [application data preparation](Data_Preprocessing_Labelling/app_data_preprocessing.ipynb)

## Running the application locally

This is an academic prototype intended for local development, not a production-ready service. Use a compatible Python environment (Python 3.11 is a reasonable starting point) and Node.js/Expo tooling compatible with the pinned Expo SDK 52 dependencies.

### 1. Backend

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd backend
python app.py
```

On Windows, activate the virtual environment with `.venv\Scripts\activate`.

The Flask development server runs on port 5000 and expects the active SQLite database at `backend/instance/database4.db`.

On first start, Flask copies the account-free seed database from `backend/seed/database4.db` into `backend/instance/database4.db`. The seed contains 36 module records and 343 topic records, but no previous user accounts. Register a new student or teacher account to explore the app. The runtime database is ignored by Git.

For local environment configuration, copy `backend/.env.example` to `backend/.env` (optional for the default localhost setup). Set a strong `FLASK_SECRET_KEY` if sessions should survive server restarts.

If rebuilding the local database, `populate_db.py` imports `mix_range_reviews2.csv` and `topics_by_module.csv` from `backend/reviews_data_processing/data/`. The two necessary processed CSVs are retained. Run `python populate_db.py` from the backend directory after installing pandas. **The import clears existing module and topic tables; back up the runtime database first.**

### 2. Frontend

In a second terminal, from the repository root:

```bash
cd frontend/MyApp
npm ci
EXPO_PUBLIC_API_URL=http://127.0.0.1:5000 npx expo start --web --clear
```

Open `http://127.0.0.1:8081` in your browser. Use the same hostname for the frontend and backend so the Flask session cookie is sent with authenticated requests. In particular, do not mix localhost and 127.0.0.1.

To change the API URL, copy `frontend/MyApp/.env.example` to `frontend/MyApp/.env` and set `EXPO_PUBLIC_API_URL`. For a physical mobile device on a trusted LAN, use your computer's LAN IP and set `FLASK_HOST=0.0.0.0` in the backend environment. Use a compatible Expo development client for mobile. The local Flask CORS configuration allows credentialed requests from localhost and 127.0.0.1 on port 8081; update `CORS_ORIGINS` if the web origin differs.

The application uses precomputed data, so a Gemini API key is not required simply to browse that data. Re-running the Gemini notebooks requires authorised API access and securely supplied credentials.

## Reproducibility and limitations

- The notebooks retain their original research structure, including local and Colab file paths. Cached outputs containing potentially identifying review text or other unreviewed artefacts were cleared; selected numeric results and original evaluation notes are retained. The full raw dataset and intermediate artefacts are not bundled. To reproduce the entire pipeline, obtain the source data under its terms, configure notebook paths and install the notebook-specific ML dependencies separately.
- Some processed module records were supplemented with mock data to demonstrate a broader range of feedback scenarios. Application examples should not be interpreted as exclusively observed student feedback.
- The recommendation filters are deterministic heuristics; the evaluation does not establish improved educational outcomes or recommendation quality in a real-world deployment.
- The system was developed as a prototype. Greater reproducibility would require a unified notebook environment, documented intermediate artefacts, automated tests and a separate held-out evaluation protocol.
- Historical time-series plots are excluded. Original module and topic summaries are displayed as unvalidated historical prototype output; their temporal claims and topic-level estimates may be inaccurate. See [the validation audit](TESTING.md#temporal-data-audit).
- Confirm dataset redistribution permissions before making the repository public. Never commit real user records or API credentials.

## Academic poster

The academic poster summarises the research gap, NLP methodology, model selection, student and educator evaluation, and architecture. Its reported results describe the original 2025 prototype; the 2026 interface is a later redesign. Refer to the poster already included in the GitHub repository for the visual research overview.

## Screenshots

![Module search in the web interface](ui-screenshot/interface/student-search.png)

![Module summary page](ui-screenshot/interface/module-summary.png)

![Teacher feedback in dark mode](ui-screenshot/interface/teacher-feedback-dark.png)

The [light wireframes](ui-screenshot/wireframes/light) and [dark wireframes](ui-screenshot/wireframes/dark) document the earlier approved design for all 14 screen variants; they are historical mock-ups, not evidence of the current feature set or research findings. The [interface screenshots](ui-screenshot/interface) show the implemented Expo web app using fictional test accounts and the bundled seed data.

See [TESTING.md](TESTING.md) for validation and a local smoke-test checklist.

## Author

**Fanta Kebe**  
BSc (Hons) Computer Science, University of Warwick  
Final-year project, 2024–2025
