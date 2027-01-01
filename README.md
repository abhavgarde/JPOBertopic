# Journal of Pediatric Orthopaedics | 2006–2025

This study applies the AJSM BERTopic workflow to JPO. It measures the share of eligible journal publications devoted to each topic. It cannot establish changes in disease burden, clinical importance, or effectiveness of treatment.

## Primary analysis and clinical consolidation

The 40 unsupervised topics are the primary analysis. The [primary table and clinical mapping](data/Supplementary_Table_S2_JPO_primary_topics.csv) reports every topic’s slope, 95% confidence limits, adjusted P value, trend and clinical group. The complete primary estimates are in results/raw_trends.csv. The primary models agreed on 37 of 40 classifications. Four topics were Emerging, 28 Stable and 8 Cold. None were Hot.

After review by two independent reviewers, two fracture topics were pooled. The exploratory clinical analysis uses the same frozen model, with revised assignments applied by PMID. The 38 groups contain 2,565 articles. The 1,337 unmatched articles remain in the annual denominator. Tables 3–5 and Figures 2–6 report the clinical analysis. Multiplicity adjustment is separate for the 40 primary and 38 clinical tests. See the [validation comparison](results/validation_comparison.csv).

## Read the study

- [Word manuscript](manuscript/JPO_Manuscript.docx) and [individual manuscript figures](manuscript/art)
- [Figure atlas](results/atlas.pdf) with screening, volume, topic, domain, sensitivity, and MeSH plots
- [Topic explorer](results/explorer.html) and [representative articles](results/topic_review.html). Download the HTML files to use them locally.
- [PMIDs](data/JPO_included_PMIDs_2006-2025.txt) and [Supplementary Table S1](data/Supplementary_Table_S1_JPO_included_records.csv)
- [Screening ledger](results/screen.csv), [date verification](results/date_audit.csv), and [PubMed queries and returned IDs](results/search.json)

The search on December 30, 2026 yielded 4,556 distinct PMIDs. Issue year governed eligibility. All 243 free-text MedlineDate years agreed with print year, volume, and issue from Crossref by DOI, including 202 eligible regular-issue records. This check used publisher deposits, without correspondence with the journal. Of 134 records dated 2026 by issue, 2 were in the free-text subset. The remaining exclusions were 301 missing abstracts, 5 excluded publication types, 21 abstracts under 50 words and 193 otherwise eligible supplement records. No records matched both normalized title and DOI. PMIDs 17195800 and 17195806 shared a DOI but concerned different subjects. PMIDs 28430703 and 30074590 had matching normalized titles but different DOIs and abstracts. All four were retained.

## Regular-issue analysis and clinical consolidation

Of 233 supplement records identified in PubMed volume or issue fields, 40 had already failed earlier eligibility criteria. The remaining 193 were excluded, leaving 3,902 articles. Screening and linkage to the old cohort are auditable by PMID. The archived data/original_assignments.csv is the earlier full-cohort reference, including supplements. It is not an inclusion list for this run.

UMAP and HDBSCAN were refitted from the 3,902 matching title and abstract vectors. The archived refit reused unchanged individual PubMedBERT embeddings after verifying PMID order and text equality. A clean rerun rebuilds them from source. The 40 clusters before consolidation and 1,328 unassigned articles are documented in results/raw_assignments.csv. The study team's clinical review called for combining original topics 00 and 10. Among retained articles the closest clusters by Jaccard overlap were refit clusters 0 and 9. The [crosswalk](results/topic_crosswalk.csv) gives the raw, pre-review and final assignment for each PMID. The initial fracture group comprised 338 records. IDs are preserved after removal of group 31. Table S2 shows each original cluster and its nominal clinical counterpart. Use the crosswalk for individual articles. Raw membership scores apply to the original fit only.

The clinical analysis identified 3 Emerging, 28 Stable and 7 Cold groups. Terms, representative records, domains, trends and validation statistics were recalculated. The original fit remains the reference for the 10 configurations. The [review page](https://abhavgarde.github.io/JPO-Topic-Review/) shows the 15 central articles per group (570 total) and lists additional reassigned records separately.

## Reproduce the analyses

Use Python 3.12 for the model and Python 3.10 for the Gensim comparison, plus curl and bash. Set METRICS_PYTHON to use an existing Gensim environment. From the repository root in a fresh copy, create an isolated environment, activate it, install the pinned dependencies and run the workflow.

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python3.10 -m venv .metrics
    .metrics/bin/python -m pip install -r requirements-metrics.txt
    bash run.sh

The supplied search manifest freezes the identifiers. The pipeline reuses local XML or fetches the PMIDs from NCBI, queries Crossref, and downloads the pinned Microsoft BiomedBERT abstract model. Raw abstracts, downloaded weights, and embeddings stay in the ignored private directory. Upstream records can change. Use a fresh copy with an empty cache to refresh, and archive results first. The verification checks target the original cohort. For a new search, regenerate the manifest in a separate copy and revise the checks after auditing changes.

The primary model uses seed 42, 10 UMAP neighbors, and minimum cluster size 20. See model.py for stopwords and all sensitivity settings. Topic −1 contributes to annual denominators. The sensitivity ARI includes −1 as a single group. The five-dimensional silhouette excludes it. The script compare_metrics.py uses Gensim 4.3.0 in a separate Python 3.10 environment and reports a different metric based on sliding windows and dictionary-matched terms, plus cosine silhouette before dimensionality reduction. diagnostics.py computes document-level coherence for both groupings. The two coherence definitions and the two silhouette spaces are reported separately in Table 2.

To reproduce the clinical assignments from the archived model without refitting, use the matching private corpus, embeddings and projection, then run `python consolidate.py --from-raw` and the remaining steps in run.sh starting with trends.py after consolidation. The [clinical assignments](data/clinical_moves.csv) use pre-review IDs as the source and −1 for unmatched. The script checks the source topic of every changed PMID. Do not transfer these IDs to another fit without verifying the mapping.
