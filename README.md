# Journal of Pediatric Orthopaedics | 2006–2025

This study applies the AJSM BERTopic workflow to JPO. It measures the share of eligible journal publications devoted to each topic. It cannot establish changes in disease burden, clinical importance, or effectiveness of treatment.

## Primary analysis and clinical consolidation

The 40 unsupervised topics are the primary analysis. The [primary table and clinical mapping](data/Supplementary_Table_S2_JPO_primary_topics.csv) reports every topic’s slope, 95% confidence limits, adjusted P value, trend and clinical group. The complete primary estimates are in results/raw_trends.csv. The primary models agreed on 37 of 40 classifications. Four topics were Emerging, 28 Stable and 8 Cold. None were Hot.

After clinical review, we consolidated two fracture topics and repeated the analysis across 39 clinical groups. The two Stable fracture topics had 272 and 66 articles. Combining them left 27 Stable groups, with no reclassification of the other 38 topics. The main figures, clinical review site and unprefixed topic files describe this grouping. Tables 4 and 5 use adjusted P values from the 40 primary tests. See [validation comparison](results/validation_comparison.csv) for both groupings, including the same 338 fracture articles before and after consolidation.

## Read the study

- [Word manuscript](manuscript/JPO_Manuscript.docx) and [individual manuscript figures](manuscript/art)
- [Figure atlas](results/atlas.pdf) with screening, volume, topic, domain, sensitivity, and MeSH plots
- [Topic explorer](results/explorer.html) and [representative articles](results/topic_review.html). Download the HTML files to use them locally.
- [PMIDs](data/JPO_included_PMIDs_2006-2025.txt) and [Supplementary Table S1](data/Supplementary_Table_S1_JPO_included_records.csv)
- [Screening ledger](results/screen.csv), [date verification](results/date_audit.csv), and [PubMed queries and returned IDs](results/search.json)

The search on December 30, 2026 yielded 4,556 distinct PMIDs. Issue year governed eligibility. All 243 free-text MedlineDate years agreed with print year, volume, and issue from Crossref by DOI, including 202 eligible regular-issue records. This check used publisher deposits, without correspondence with the journal. Of 134 records dated 2026 by issue, 2 were in the free-text subset. The remaining exclusions were 301 missing abstracts, 5 excluded publication types, 21 abstracts under 50 words and 193 otherwise eligible supplement records. No records matched both normalized title and DOI. PMIDs 17195800 and 17195806 shared a DOI but concerned different subjects. PMIDs 28430703 and 30074590 had matching normalized titles but different DOIs and abstracts. All four were retained.

## Regular-issue analysis and clinical consolidation

Of 233 supplement records identified in PubMed volume or issue fields, 40 had already failed earlier eligibility criteria. The remaining 193 were excluded, leaving 3,902 articles. Screening and linkage to the old cohort are auditable by PMID. The archived data/original_assignments.csv is the earlier full-cohort reference, including supplements. It is not an inclusion list for this run.

UMAP and HDBSCAN were refitted from the 3,902 matching title and abstract vectors. The archived refit reused unchanged individual PubMedBERT embeddings after verifying PMID order and text equality. A clean rerun rebuilds them from source. The 40 clusters before consolidation and 1,328 unassigned articles are documented in results/raw_assignments.csv. The study team's clinical review called for combining original topics 00 and 10. Among retained articles the closest clusters by Jaccard overlap were refit clusters 0 and 9. Both entire clusters were combined into reported topic 0 (338 articles). The remaining IDs were renumbered consecutively. See results/topic_crosswalk.csv and results/old_to_refit.csv. The raw membership score refers to the original HDBSCAN fit, not a probability of membership in a combined topic.

The 39 clinical groups include 4 Emerging, 27 Stable and 8 Cold topics. Terms, representatives, trends, and multiplicity adjustments were recalculated after consolidation. The primary unmerged model is the reference for the 10-configuration sensitivity table and raw_window_check.csv. Reported-topic overlap against the nine unmerged alternatives is in alternative_matches.csv. A zero match means no shared assigned articles. Figures 1 and 6 are the study flow and the clinical domain distribution. The [public reviewer page](https://abhavgarde.github.io/JPO-Topic-Review/) contains 585 links.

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

Two independent reviewers assessed topic content and agreed on revised labels for clinical groups 03, 17, 20, 26, 31, 34, and 37. The changes affect names only. Model parameters, assignments, domain mappings, and trend estimates are unchanged. Group 31 is clinically heterogeneous. Its trend applies to the whole group. For independent review use a separate copy of results/review_template.csv per reviewer. Compare the 15 central records with a random sample of less central articles before adjudication. Topic numbers can change across fits. Check overlap against the archived PMID assignments before reusing labels or prose. The manuscript text and summary statistics describe the archived run and require editorial revision after reanalysis.
