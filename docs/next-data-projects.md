# Next Data Projects Archive

Date: 2026-05-08

This file archives the alternative dataset ideas considered before selecting the main Chicago Food Inspections project.

## 1. Library Demand & Cultural Trends Observatory
**Dataset:** Seattle Public Library — Checkouts by Title

### Why it was shortlisted
- Distinct from your existing public portfolio themes
- Rich long-history dataset with monthly title-level consumption since 2005
- Strong storytelling potential around format shifts, subject trends, and cultural demand
- Good fit for catalog analytics, exploratory dashboards, and behavioral segmentation

### Core project idea
Build a public-library demand observatory that tracks how reading and media consumption evolve over time across subjects, creators, material formats, and digital vs physical channels.

### Example business / analytical questions
- Which subjects or creators show durable long-tail demand?
- How has digital consumption changed relative to physical media?
- Which categories spike seasonally or structurally over time?
- Which items have unusual longevity versus one-time popularity?

### Potential outputs
- title lifecycle curves
- digital vs physical trend dashboards
- subject/topic clustering
- seasonality analysis
- popularity persistence scoring

### Why archived instead of chosen now
Strong project, but the food inspections dataset offered a better mix of operational analytics, geospatial analysis, and text mining in one package.

## 2. Exoplanet Discovery Intelligence
**Dataset:** NASA Exoplanet Archive

### Why it was shortlisted
- Highly distinctive science-facing portfolio project
- Good fit for exploratory analytics and visually compelling storytelling
- Strong opportunity for clustering, segmentation, and discovery-method comparison
- Clearly different from the forecasting-heavy and risk-model-heavy projects already on your GitHub

### Core project idea
Build an exoplanet discovery intelligence app that explores how planetary discoveries have changed over time, which detection methods bias what kinds of planets are found, and what structural clusters exist across observed planetary systems.

### Example analytical questions
- How have discovery methods changed over time?
- Which methods tend to discover different classes of planets?
- What clusters of exoplanets emerge by mass, radius, orbit, and host-star features?
- Where are the likely observational blind spots in current discoveries?

### Potential outputs
- discovery trend visualizations
- detection-method comparison views
- exoplanet clustering maps
- interpretable science dashboard
- anomaly or outlier planet explorer

### Why archived instead of chosen now
Very strong uniqueness and storytelling, but slightly less natural than food inspections for a practical, decision-oriented local-first data product.

## 3. OpenAlex Research Landscape Mapper
**Dataset:** OpenAlex scholarly works API

### Why it was considered
- Useful for knowledge graphs, topic trend analysis, and scientific landscape mapping
- Good fit for entity linking, citation analytics, and exploratory network work
- Could evolve into a research intelligence platform

### Core project idea
Build a research landscape mapper that tracks publication growth, topic clusters, collaboration patterns, and citation structures for a chosen scientific or technical domain.

### Example analytical questions
- Which topics are accelerating fastest?
- Which institutions or authors dominate a research niche?
- How do topic clusters connect across disciplines?
- Which subfields appear underexplored or fragmented?

### Why archived instead of chosen now
Still attractive, but heavier on API design and graph-analysis choices, and less immediately concrete than the selected food safety platform for a from-scratch build.

## Selection note
The active project selected for immediate build is:

**Food Safety Intel Platform**
- Dataset: Chicago Food Inspections
- Primary pipeline: `dataanalyst -> dataengineer -> datascientist -> bi -> reviewer`
