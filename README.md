
# Chinese Statistics Research Pipeline

An end-to-end research data management pipeline for extracting, reconstructing, validating, and exploring Chinese statistical data from document images.

The project combines Chinese-language OCR, spatial clustering, semantic table reconstruction, relational databases, and interactive data visualization.

## Key Results

| Metric | Result |
|---|---:|
| Recognized OCR elements | 1,063 |
| Statistical indicators | 109 |
| Research categories | 21 |
| Numerical observations | 830 |
| Total database observation records | 981 |
| Methodological notes preserved | 6 |
| Manually validated OCR elements | 100 |
| Sample-based OCR exact match | 100% |
| Duplicate indicator paths | 0 |

## Research Motivation

Historical statistical publications often contain valuable research data in formats that are difficult to process automatically.

Digitizing these documents requires more than text recognition. Table structures, measurement units, hierarchical relationships, missing values, and methodological notes must also be preserved.

This project explores how OCR and data engineering techniques can support the transformation of Chinese statistical documents into structured, research-ready datasets.

## Data Source

- Publisher: National Bureau of Statistics of China
- Publication: China Statistical Yearbook 2025
- Table: 1-2
- Original title: 国民经济和社会发展总量与速度指标
- Historical reference years: 1978, 2000, 2023, 2024

[Original publication](https://www.stats.gov.cn/sj/ndsj/2025/indexch.htm)

## Pipeline Architecture

```mermaid
flowchart TD
    A[Source Document Image] --> B[PaddleOCR]
    B --> C[OCR Text, Coordinates and Confidence]
    C --> D[Human-in-the-loop Validation]
    D --> E[OCR Quality Evaluation]
    C --> F[DBSCAN Spatial Clustering]
    F --> G[Table Reconstruction]
    G --> H[Semantic Reconstruction]
    H --> I[Data Quality Audit]
    I --> J[Data Normalization]
    J --> K[SQLite Database]
    K --> L[Streamlit Research Dashboard]
```

## Methodology

### 1. OCR Extraction

PaddleOCR is used to recognize Chinese text and numerical values.

The extracted information includes:

- Recognized text
- Confidence scores
- Bounding boxes
- Spatial coordinates

### 2. OCR Quality Assessment

A human-in-the-loop annotation interface was developed using Streamlit.

A stratified sample of 100 detected OCR elements was manually verified:

- 60 numerical elements
- 30 Chinese text elements
- 10 measurement units

All 100 sampled elements matched the manually verified reference text.

### 3. Spatial Table Reconstruction

DBSCAN clustering is applied to OCR bounding-box coordinates to reconstruct table rows and identify numerical columns.

Numerical values are assigned to columns based on their spatial positions rather than their sequence within a row.

This approach helps preserve missing cells and prevents column shifts.

### 4. Semantic Reconstruction

The pipeline reconstructs:

- Statistical categories and subcategories
- Parent-child relationships between indicators
- Measurement units
- Unique hierarchical indicator paths
- Methodological notes

For example, railway passenger traffic and railway freight traffic are represented as separate indicators despite sharing the same Chinese label.

### 5. Data Quality Management

The pipeline includes:

- OCR confidence analysis
- Manual validation
- Duplicate detection
- Missing-value analysis
- Reconstruction issue logging
- Source element identifiers
- Preservation of methodological notes

Missing numerical values are retained as NULL rather than replaced with estimated values.

### 6. Data Normalization and Storage

The reconstructed table is transformed from wide to long format and stored in a relational SQLite database.

The database contains four tables:

| Table | Description |
|---|---|
| documents | Source document metadata |
| indicators | Statistical indicators, hierarchy and units |
| observations | Numerical values, indices and growth rates |
| source_notes | Original methodological notes |

The database preserves 981 observation records, including 830 available numerical values and 151 missing values.


## Research Dashboard

### Interactive Data Explorer

![Research Dashboard](screenshots/dashboard.png)

### Data Quality Assessment

![Data Quality](screenshots/data_quality.png)

### Source Metadata and Provenance

![Source Metadata](screenshots/source_metadata.png)


The Streamlit application provides an interactive interface for exploring the reconstructed statistical data.

Features include:

- Category-based filtering
- Chinese-language indicator search
- Historical data visualization
- CSV export
- Source metadata
- Methodological notes
- Data quality statistics

The dashboard retrieves data directly from SQLite using parameterized SQL queries.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Pipeline development |
| PaddleOCR | Chinese-language OCR |
| PaddlePaddle | Deep learning inference |
| OpenCV | Image processing |
| pandas | Data transformation |
| NumPy | Numerical processing |
| scikit-learn | DBSCAN spatial clustering |
| SQLite | Relational data storage |
| Streamlit | Interactive research interface |
| Pillow | Image processing and annotation |

## Installation

Create a dedicated Python environment:

```bash
conda create -n chinese-stats python=3.11
conda activate chinese-stats
pip install -r requirements.txt
```

## Reproducing the Pipeline

Download table 1-2 from the original China Statistical Yearbook 2025 website and prepare the source image at:

`data/raw/C01-02.png`

The pipeline consists of the following steps.

### Step 1: OCR Extraction

```bash
python test_ocr.py
python evaluate_ocr.py
```

Extract text, bounding boxes, and confidence scores.

### Step 2: Human-in-the-loop Validation

```bash
python create_ground_truth.py
streamlit run annotation_app.py
```

Manually verify the sampled OCR elements using the annotation interface.

After completing the annotation:

```bash
python calculate_metrics.py
```

### Step 3: Spatial Table Reconstruction

```bash
python reconstruct_table.py
python analyze_columns.py
python build_table.py
```

Reconstruct rows and columns using spatial clustering and coordinate-based assignment.

### Step 4: Data Quality Audit and Semantic Refinement

```bash
python audit_table.py
python refine_table.py
```

Inspect reconstruction issues, resolve hierarchical relationships, normalize measurement units, and preserve methodological notes.

### Step 5: Database Creation

```bash
python create_database.py
```

Transform the reconstructed data into a relational SQLite database.

### Step 6: Interactive Data Exploration

```bash
streamlit run research_dashboard.py
```

Explore statistical indicators, historical observations, source metadata, and data quality metrics.

## Data Provenance

The original statistical publication remains the authoritative source.

The pipeline preserves source document metadata, OCR coordinates, source element identifiers, indicator hierarchies, measurement units, and methodological notes.

Original source images and raw OCR outputs are not included in the repository.


## Running the Dashboard

Once the SQLite database has been generated and placed in the data directory:

```bash
streamlit run research_dashboard.py
```

## Limitations

- The current implementation is a proof of concept based on one statistical table.
- The source is a modern statistical publication containing historical data, rather than an original twentieth-century archival scan.
- OCR accuracy was evaluated on 100 detected elements and does not measure document-level detection recall.
- Semantic reconstruction includes document-specific rules.
- Data provenance is currently maintained at the row level.
- Historical observations may not be directly comparable due to changes in statistical methodology.
- Installation in a clean environment has not yet been independently verified.

## Future Work

- Evaluation on original twentieth-century Chinese statistical documents
- Processing of degraded and low-resolution archival scans
- Generalization of table reconstruction algorithms
- Cell-level data provenance
- Automated semantic hierarchy reconstruction
- Multi-document and multi-yearbook integration
- Improved OCR detection and recognition evaluation
- Standardized research metadata and FAIR-oriented data management

## Data Attribution and Usage

Source: National Bureau of Statistics of China (国家统计局).

Data reproduced from the National Bureau of Statistics website
(https://www.stats.gov.cn/).

Publication: China Statistical Yearbook 2025, Table 1-2.

This independent, non-commercial research project demonstrates
OCR, data reconstruction, and research data management methods.

The reconstructed data may contain OCR or processing errors.
The original publication remains the authoritative source.

No ownership of the original statistical data is claimed.

The source data remains subject to the publisher's terms of use:
https://www.stats.gov.cn/wzgl/202302/t20230217_1912857.html
