# Journal of Pediatric Orthopaedics | 2006–2025

This study applies the AJSM BERTopic workflow to JPO. It measures the share of eligible journal publications devoted to each topic. It cannot establish changes in disease burden, clinical importance, or effectiveness of treatment.

## Read the study

- [Word manuscript](manuscript/JPO_Manuscript.docx) and [individual manuscript figures](manuscript/art)
- [Figure atlas](results/atlas.pdf) with screening, volume, topic, domain, sensitivity, and MeSH plots
- [Topic explorer](results/explorer.html) and [representative articles](results/topic_review.html). Download the HTML files to use them locally.
- [PMIDs](data/JPO_included_PMIDs_2006-2025.txt) and [Supplementary Table S1](data/Supplementary_Table_S1_JPO_included_records.csv)
- [Screening ledger](results/screen.csv), [date verification](results/date_audit.csv), and [PubMed queries and returned IDs](results/search.json)

The search on December 30, 2026 yielded 4,556 distinct PMIDs. Issue year governed eligibility. All 243 free-text MedlineDate years agreed with print year, volume, and issue from Crossref by DOI, including 217 eligible records. This check used publisher deposits, without correspondence with the journal. Of 134 records dated 2026 by issue, 2 were in the free-text subset. The remaining exclusions were 301 missing abstracts, 5 excluded publication types and 21 abstracts under 50 words. No records matched both normalized title and DOI. PMIDs 17195800 and 17195806 shared a DOI but concerned different subjects. PMIDs 28430703 and 30074590 had matching normalized titles but different DOIs and abstracts. All four were retained.

## Reproduce the analyses

Use Python 3.12, curl, and bash. From the repository root in a fresh copy, create an isolated environment, activate it, install the pinned dependencies and run the workflow.

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    bash run.sh

The supplied search manifest freezes the identifiers. The pipeline reuses local XML or fetches the PMIDs from NCBI, queries Crossref, and downloads the pinned Microsoft BiomedBERT abstract model. Raw abstracts, downloaded weights, and embeddings stay in the ignored private directory. Upstream records can change. Use a fresh copy with an empty cache to refresh, and archive results first. The verification checks target the original cohort. For a new search, regenerate the manifest in a separate copy and revise the checks after auditing changes.

The primary model uses seed 42, 10 UMAP neighbors, and minimum cluster size 20. See model.py for stopwords and all sensitivity settings. Topic −1 contributes to annual denominators. The sensitivity ARI includes −1 as a single group. The five-dimensional silhouette excludes it. The optional compare_metrics.py uses Gensim 4.3.0 in a separate Python 3.10 environment and reports a different metric based on sliding windows and dictionary-matched terms, plus cosine silhouette before dimensionality reduction. Use diagnostics.py for the manuscript definition of coherence.

Provisional labels in labels.csv were assigned with AI assistance. For independent review use a separate copy of results/review_template.csv per reviewer. Compare the 15 central records with a random sample of less central articles before adjudication. Topic numbers can change across fits. Check overlap against the archived PMID assignments before reusing labels or prose. The manuscript text and summary statistics describe the archived run and require editorial revision after reanalysis.
