# 🚆 Train Booking Intelligence Platform: Integrating Product Analytics, Social Listening, and AI-driven Decision Support

> **An end-to-end Customer Intelligence platform integrating Product
> Analytics, Social Listening, NLP-powered customer feedback analysis,
> and AI-driven decision support to transform raw behavioral and
> customer data into actionable business intelligence.**


<img src="https://storage.googleapis.com/blogvxr-uploads/2026/05/010293a2-how-to-book-train-tickets-in-vietnam-online-4583923-5082104-1250x715.jpg" width="100%">

------------------------------------------------------------------------

## Project Overview

In the digital transportation industry, understanding customer
experience requires more than monitoring booking volumes or collecting
customer reviews. Every interaction with a booking application generates
behavioral data, while customer feedback provides valuable information
about service quality, product usability, and operational issues.

However, these data sources are often analyzed independently. Behavioral
analytics explains what users do, while customer reviews explain what
users experience. Without integrating these perspectives, organizations
may struggle to identify the underlying causes of conversion problems
and customer dissatisfaction.

This project develops an integrated **Customer Intelligence platform for
Vexere**, combining data engineering, product analytics, social
listening, natural language processing, business intelligence, and
AI-powered decision support.

The platform is organized around three major analytical components:

**1. Product Analytics**

Analyzes application tracking events to reconstruct the customer booking
journey, measure funnel conversion, identify behavioral patterns, and
evaluate payment performance.

**2. Social Listening & Customer Voice Analytics**

Collects customer reviews from App Store and Google Play, processes
textual feedback using NLP, and applies sentiment analysis and
Aspect-Based Sentiment Analysis (ABSA) to identify specific customer
experience issues.

**3. AI-powered Decision Intelligence**

Connects analytical datasets with an AI-powered analytical assistant
designed to investigate business questions, synthesize cross-source
insights, generate executive reports, and identify abnormal operational
patterns.

The solution combines **Python, PostgreSQL, FastAPI, n8n, Metabase,
Gemini API, Telegram Bot, and Qwen2.5-7B-Instruct**, supported by a
containerized infrastructure using Docker Compose.

Rather than building isolated dashboards, the project aims to establish
a unified analytical architecture where data ingestion, transformation,
analytical querying, AI interpretation, and automated reporting operate
as interconnected components.

#### The project consists of 12 main parts:

``` text
1. Project Objectives

2. Data Sources & Dataset Overview

3. Technical Architecture

4. Data Engineering & Database Architecture
      4.1. PostgreSQL Infrastructure
      4.2. Raw → Processed → Analytics Architecture
      4.3. Data Quality & Deduplication
      4.4. SQL-based Data Transformation

5. Product Analytics
      5.1. Executive Overview
      5.2. Search Journey
      5.3. Trip Journey
      5.4. Payment Journey

6. Social Listening & NLP Analytics
      6.1. Data Collection & Crawling
      6.2. Text Preprocessing
      6.3. Sentiment Analysis
      6.4. Aspect-Based Sentiment Analysis
      6.5. Customer Experience Monitoring

7. Workflow Automation & Orchestration
      7.1. FastAPI Worker
      7.2. n8n Workflow Orchestration
      7.3. Scheduled Data Processing

8. AI-powered Decision Intelligence
      8.1. AI Analyst Architecture
      8.2. Analytical Tool Integration
      8.3. Cross-source Intelligence
      8.4. AI-generated Business Insights

9. Automated Reporting & Anomaly Detection
      9.1. Daily Intelligence Report
      9.2. Anomaly Alert Report
      9.3. Automated Report Delivery

10. Technology Stack & Infrastructure Deployment

11. Key Analytical Findings

12. Future Enhancements
```

------------------------------------------------------------------------

# 1. Project Objectives

The primary objective is to develop an integrated Customer Intelligence
platform that transforms raw application events and unstructured
customer feedback into structured analytical information and AI-assisted
business insights.

Specifically, the project aims to:

- Build a centralized PostgreSQL database for storing behavioral
  tracking events and customer feedback.
- Develop a structured data architecture separating raw, processed, and
  analytical datasets.
- Implement Python-based crawlers to collect customer reviews from
  digital platforms.
- Automate data ingestion, preprocessing, and analytical processing
  using n8n.
- Apply NLP, sentiment analysis, and Aspect-Based Sentiment Analysis to
  understand customer feedback.
- Reconstruct the customer booking journey using SQL-based event
  analytics.
- Measure booking funnel conversion, payment performance, and customer
  behavior.
- Develop interactive Metabase dashboards for Product Analytics and
  Social Listening.
- Integrate an AI-powered analytical assistant capable of interpreting
  structured analytical data.
- Develop automated reporting workflows for daily business intelligence
  and anomaly notifications.

Ultimately, the project demonstrates how traditional business
intelligence can evolve into an integrated decision-support platform
through the combination of data engineering, advanced analytics,
workflow automation, and generative AI.

------------------------------------------------------------------------

# 2. Data Sources & Dataset Overview

The platform integrates two primary data domains: application behavioral
tracking data and customer-generated feedback.

## 2.1. Product Analytics Dataset

The behavioral dataset contains application tracking events collected
throughout Vexere’s train booking journey.

Each record represents an individual user interaction with the
application, providing information about the event type, device,
timestamp, and associated booking context.

### Dataset Statistics

| Metric             |          Value |
|:-------------------|---------------:|
| Total Events       |        398,121 |
| Unique Devices     |        114,170 |
| Unique Orders      |          4,887 |
| Data Start Date    |  March 1, 2026 |
| Data End Date      | April 24, 2026 |
| Null Device Events |         16,360 |
| Null Device Rate   |          4.11% |

### Data Dictionary

| Column       | Data Type | Description              |
|:-------------|:----------|:-------------------------|
| id           | INT64     | Event identifier         |
| device_id    | STRING    | Unique device identifier |
| device_type  | STRING    | Device category          |
| product_type | STRING    | Product category         |
| event_name   | STRING    | Tracking event name      |
| screen_name  | STRING    | Application screen       |
| event_time   | DATETIME  | Event timestamp          |

### Event Taxonomy

| Event                   | Description                                 |
|:------------------------|:--------------------------------------------|
| `view_load`             | User loads an application page              |
| `trip_select`           | User selects a train trip                   |
| `seat_select`           | User selects a seat                         |
| `filter_page_click`     | User interacts with filtering functionality |
| `sort`                  | User changes sorting preferences            |
| `information_fill`      | User enters booking information             |
| `payment_method_select` | User selects a payment method               |
| `checkout`              | User initiates checkout                     |
| `coupon_apply`          | User applies a promotional coupon           |
| `server_cancel`         | Booking is cancelled by the server          |

### Semi-structured JSON Attributes

The tracking dataset also contains JSON-based attributes that provide
additional context for behavioral analysis.

| JSON Attribute      | Description                          |
|:--------------------|:-------------------------------------|
| `product_trip`      | Train trip information and pricing   |
| `sort`              | Sorting configuration                |
| `filter`            | Filtering conditions                 |
| `route_page_result` | Search results and route information |

These attributes enable additional analytical dimensions without
requiring every nested field to be stored as an individual relational
column.

------------------------------------------------------------------------

## 2.2. Social Listening Dataset

The Social Listening module collects customer reviews from mobile
application distribution platforms.

### Integrated Data Sources

| Platform       | Data Type                       | Implementation Status |
|:---------------|:--------------------------------|:----------------------|
| Google Play    | Application reviews             | Implemented           |
| App Store      | Application reviews             | Implemented           |
| Facebook       | Public discussions and feedback | Future integration    |
| Threads        | Public discussions and feedback | Future integration    |
| Google Reviews | Customer reviews                | Future integration    |

The current automated collection pipeline focuses on Google Play and App
Store. Other platforms are included in the broader Social Listening
architecture but are not represented as completed integrations.

### Review Data Structure

| Column           | Description                  |
|:-----------------|:-----------------------------|
| `platform`       | Review source                |
| `rating`         | Customer rating              |
| `aspect`         | Customer experience category |
| `sentiment`      | Sentiment classification     |
| `review_content` | Original review text         |

### Customer Experience Aspects

Customer feedback is categorized into eight primary experience
dimensions:

1.  App Usability
2.  Booking & Search
3.  Customer Support
4.  Payment
5.  Pricing & Promotion
6.  Refund & Cancellation
7.  Service Quality
8.  Trip & Ticket Information

This classification enables customer feedback to be analyzed at a more
granular level than overall application ratings.

### Social Listening Dashboard Statistics

| Metric                   | Value |
|:-------------------------|------:|
| Total Reviews            |   211 |
| Average Rating           |  3.14 |
| Negative Aspect Mentions |   120 |
| Pending Reviews          |     5 |

The dashboard represents an analytical snapshot. Processing pipeline
counts may differ depending on the ingestion batch and processing stage.

------------------------------------------------------------------------

# 3. Technical Architecture

The platform is designed around three interconnected layers: Data
Engineering, Analytics, and AI-powered Decision Intelligence.

The first layer collects and stores raw data from application tracking
events and external review platforms. Python handles data crawling and
processing, while PostgreSQL serves as the centralized data storage
environment.

The second layer transforms raw information into structured analytical
datasets. SQL queries support behavioral aggregation, funnel analysis,
payment metrics, and social listening analysis. Metabase provides the
visualization layer.

The third layer extends conventional analytics through the Vexere AI
Analyst and automated reporting. The Python AI Agent manages the
conversational workflow and invokes analytical tools to retrieve
structured information from PostgreSQL. Gemini API provides the LLM
reasoning used to interpret retrieved results and generate business
responses. The Telegram Bot provides the conversational interface, while
n8n coordinates scheduled reporting and notification workflows.

Qwen2.5-7B-Instruct is used for aspect-based customer feedback analysis,
with inference executed through a Kaggle GPU environment. Gemini API
powers the AI Analyst and report-generation workflows.

## 3.1. High-level System Architecture

``` mermaid
flowchart TB
    subgraph SOURCE["DATA SOURCES"]
        A["Application Tracking Events"]
        B["Google Play Reviews"]
        C["App Store Reviews"]
        D["Future Social Sources"]
    end

    subgraph INGESTION["DATA INGESTION"]
        E["Python Tracking / Data Loaders"]
        F["Python Review Crawlers"]
        G["FastAPI Worker"]
    end

    subgraph STORAGE["POSTGRESQL DATA PLATFORM"]
        H["RAW"]
        I["PROCESSED"]
        J["ANALYTICS"]
        H --> I --> J
    end

    subgraph NLP["NLP PROCESSING"]
        K["Text Preprocessing"]
        L["Sentiment Classification"]
        M["Qwen2.5-7B-Instruct ABSA"]
    end

    subgraph BI["BUSINESS INTELLIGENCE"]
        N["Metabase"]
        O["Product Analytics"]
        P["Social Listening"]
    end

    subgraph AI["AI AGENT & DECISION INTELLIGENCE"]
        Q["Telegram Bot"]
        R["Python AI Agent"]
        S["Analytical Tool Registry"]
        T["Gemini API - LLM Reasoning"]
        U["Business Insights & Responses"]
        V["n8n Workflow Orchestration"]
        W["Daily Intelligence Report"]
        X["Anomaly Alert"]
        Y["Telegram Notifications"]
    end

    A --> E
    B --> F
    C --> F
    D -.-> F

    E --> G
    F --> G
    G --> H

    I --> K --> L --> M --> I

    J --> N
    N --> O
    N --> P

    J --> S
    Q <--> R
    R <--> S
    S <--> J
    S <--> T
    T --> U
    U --> R
    R --> Q

    J --> V
    G --> V
    V --> W
    V --> X
    W --> Y
    X --> Y
    Y --> Q

    style H fill:#336791,color:#fff
    style I fill:#336791,color:#fff
    style J fill:#336791,color:#fff
    style G fill:#009688,color:#fff
    style N fill:#509EE3,color:#fff
    style R fill:#8B75C9,color:#fff
    style T fill:#8B75C9,color:#fff
```

*The diagram summarizes the platform architecture. Individual components
may operate through separate local, containerized, and remote inference
environments.*

## 3.2. Architectural Components

| Component                  | Technology      | Responsibility                                                                                                                              |
|----------------------------|-----------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| Data Collection            | Python          | Tracking data loading and review crawling                                                                                                   |
| Data Processing            | Python, NLP     | Normalization, preprocessing, sentiment classification, and ABSA                                                                            |
| API Layer                  | FastAPI         | Exposing backend worker endpoints                                                                                                           |
| Data Storage               | PostgreSQL      | Centralized raw, processed, and analytical data                                                                                             |
| GPU Inference              | Kaggle GPU / T4 | Running Qwen2.5-7B-Instruct inference for aspect-based sentiment analysis                                                                   |
| Workflow Orchestration     | n8n             | Scheduling, execution, and coordination of automated workflows                                                                              |
| Business Intelligence      | Metabase        | Dashboarding and analytical exploration                                                                                                     |
| AI Agent                   | Python AI Agent | Managing the conversational analysis flow, selecting and invoking analytical tools, and coordinating data retrieval and response generation |
| AI Intelligence / LLM      | Gemini API      | Reasoning over retrieved analytical results, interpreting business context, and generating AI Analyst responses and reports                 |
| Infrastructure             | Docker Compose  | Containerized service management                                                                                                            |
| Notification & Interaction | Telegram Bot    | Providing the conversational interface for the AI Analyst and delivering automated reports and alerts                                       |

## 4.1. PostgreSQL Infrastructure

PostgreSQL serves as the centralized relational database for both
Product Analytics and Social Listening.

The project uses PostgreSQL to support:

- Structured event storage.
- Review data persistence.
- SQL-based analytical transformations.
- JSON attribute extraction.
- Deduplication and incremental processing.
- Analytical queries for downstream AI and BI applications.

The database separates data according to processing stages.

## 4.2. Raw → Processed → Analytics Architecture

``` text
                 DATA SOURCES
                      |
          +-----------+-----------+
          |                       |
    Tracking Events          Social Reviews
          |                       |
          +-----------+-----------+
                      |
                      v
               RAW SCHEMA
          Original ingested records
                      |
                      v
             PROCESSED SCHEMA
       Normalization and NLP processing
                      |
                      v
             ANALYTICS SCHEMA
        Aggregated business metrics
                      |
          +-----------+-----------+
          |                       |
          v                       v
       METABASE               AI ANALYST
     Dashboards              Gemini / n8n
                                  |
                                  v
                         Automated Reports
```

### Raw Layer

The Raw layer stores source-level data before analytical processing.

Examples include:

- Application tracking events.
- Original App Store reviews.
- Original Google Play reviews.
- Ingestion metadata and processing identifiers.

The primary tracking table includes:

``` sql
raw.tracking_events
```

### Processed Layer

The Processed layer stores cleaned and transformed datasets.

For social listening, the implemented processing architecture includes:

``` text
processed.social_posts
processed.social_post_absa
processed.social_post_aspects
```

These tables support the separation of original review records, ABSA
processing results, and aspect-level information.

The intended processing operations include:

- Vietnamese text normalization.
- Text preprocessing.
- Sentiment classification.
- Aspect extraction.
- Aspect-level sentiment classification.
- Evidence extraction.
- Duplicate prevention.

### Analytics Layer

The Analytics layer is intended to expose business-oriented datasets and
aggregated metrics for dashboards and AI analysis.

Its analytical responsibilities include:

- Booking funnel metrics.
- Search and trip selection metrics.
- Payment performance.
- Route-level analytics.
- Customer sentiment distribution.
- Aspect-level negative mentions.
- Customer experience monitoring.

The exact set of materialized views and analytical tables should follow
the repository’s actual SQL implementation.

## 4.3. Data Quality & Deduplication

Data quality is important because application events and customer
reviews may contain missing identifiers, duplicated records, or
inconsistent attributes.

The processing architecture incorporates:

- Missing identifier validation.
- Review identifier validation.
- Batch and processing metadata validation.
- Duplicate protection.
- Aspect and sentiment validation.
- Evidence validation.
- Incremental processing.

The social review pipeline uses duplicate protection to avoid
reprocessing existing records unnecessarily.

A previously tested incremental processing run handled 210 raw reviews
and produced 210 processed records. Re-running the same processing
operation resulted in zero additional new records.

## 4.4. SQL-based Data Transformation

SQL is the primary language for analytical aggregation and business
metric generation.

Example: Total event volume.

``` sql
SELECT COUNT(*) AS total_events
FROM raw.tracking_events;
```

Example: Temporal coverage.

``` sql
SELECT
    MIN(event_time) AS min_event_time,
    MAX(event_time) AS max_event_time
FROM raw.tracking_events;
```

Example: Unique devices.

``` sql
SELECT COUNT(DISTINCT device_id) AS unique_devices
FROM raw.tracking_events;
```

Example: Unique orders.

``` sql
SELECT COUNT(DISTINCT order_id) AS unique_orders
FROM raw.tracking_events;
```

Example: Missing device identifiers.

``` sql
SELECT
    COUNT(*) AS total_events,
    COUNT(*) FILTER (
        WHERE device_id IS NULL
    ) AS null_device_events,
    ROUND(
        COUNT(*) FILTER (
            WHERE device_id IS NULL
        ) * 100.0 / COUNT(*),
        2
    ) AS null_device_rate
FROM raw.tracking_events;
```

The resulting analytical metrics are used by Metabase and are intended
to provide structured context for the AI Analyst.

------------------------------------------------------------------------

# 5. Product Analytics

The Product Analytics module reconstructs the train booking journey
using application tracking events.

Instead of analyzing individual events in isolation, the project
organizes user interactions into distinct journey stages to understand
conversion behavior and potential friction points.

The analytical solution consists of four Metabase dashboards.

## 5.1. Executive Overview

<figure>
<img src="docs/images/executive-overview.jpg"
alt="Executive Overview" />
<figcaption aria-hidden="true">Executive Overview</figcaption>
</figure>

The Executive Overview dashboard consolidates key behavioral and
transactional metrics into a single monitoring interface.

### Key Performance Indicators

| KPI                         |   Value |
|:----------------------------|--------:|
| Total Events                | 398,121 |
| Unique Devices              | 114,170 |
| Total Orders                |   4,887 |
| Successful Orders           |   2,561 |
| Successful Order Rate       |   52.4% |
| Server Cancel Orders        |     108 |
| Successful Without Checkout |   1,388 |

### Analytical Components

**Daily Order Performance**

Monitors daily order volume and successful orders, providing visibility
into transaction activity over time.

**Core Booking Funnel**

Visualizes the progression through four main booking stages:

1.  Search
2.  Trip Selection
3.  Seat Selection
4.  Information Fill

**Payment Event Coverage by Order**

Compares order counts across payment stages to identify differences in
tracking coverage.

This dashboard serves as the primary entry point for monitoring overall
booking performance.

------------------------------------------------------------------------

## 5.2. Search Journey

<figure>
<img src="docs/images/search-journey.png.jpg" alt="Search Journey" />
<figcaption aria-hidden="true">Search Journey</figcaption>
</figure>

The Search Journey dashboard examines user behavior during the initial
booking stage.

### Key Performance Indicators

| KPI                         |   Value |
|:----------------------------|--------:|
| Search Sessions             | 148,888 |
| Trip Selection Sessions     |  41,964 |
| Search → Trip Rate          |  28.18% |
| Seat Selection Sessions     |   8,125 |
| Information Fill Sessions   |   3,085 |
| Trip Selection within 1 min |  67.76% |

### Analytical Components

**Daily Search Volume**

Tracks daily search sessions to identify demand patterns and changes in
user activity.

**Top Search Routes**

Ranks popular routes based on search volume.

**Customer Journey Funnel**

Measures conversion across Search, Trip Selection, Seat Selection, and
Information Fill.

**Time to First Trip Selection**

Analyzes how long users take to select their first trip after searching.

**Filter & Sort Feature Usage**

Measures interactions with filtering and sorting functionality.

This dashboard helps evaluate search experience efficiency and user
navigation behavior.

------------------------------------------------------------------------

## 5.3. Trip Journey

<figure>
<img src="docs/images/trip-journey.png.jpg" alt="Trip Journey" />
<figcaption aria-hidden="true">Trip Journey</figcaption>
</figure>

The Trip Journey dashboard analyzes user interactions after search
results are displayed.

### Key Performance Indicators

| KPI                     |       Value |
|:------------------------|------------:|
| Trip Selection Events   |      82,429 |
| Trip Selection Sessions |      42,189 |
| Unique Routes           |         902 |
| Average Ticket Price    | 779,941 VND |
| Seat Availability Rate  |      57.39% |
| Average Travel Duration | 787 minutes |

### Analytical Components

**Daily Trip Selection**

Tracks daily trip selection events and unique sessions.

**Seat Availability by Type**

Compares seat availability across NGM, NAC, and NAM categories.

**Top Selected Routes**

Ranks the most frequently selected routes.

**Average Ticket Price by Route**

Compares ticket prices across travel corridors.

**Departure Time Distribution**

Analyzes the distribution of selected trips by departure hour.

**Travel Duration Distribution**

Groups journeys by travel duration to understand customer preferences.

------------------------------------------------------------------------

## 5.4. Payment Journey

<figure>
<img src="docs/images/payment-journey.jpg" alt="Payment Journey" />
<figcaption aria-hidden="true">Payment Journey</figcaption>
</figure>

The Payment Journey dashboard evaluates the final stages of the booking
process.

### Key Performance Indicators

| KPI                               | Value |
|:----------------------------------|------:|
| Total Orders                      | 4,887 |
| Orders with Payment Method Select | 3,802 |
| Orders with Checkout              | 1,748 |
| Orders with Payment Result        | 2,567 |
| Successful Orders                 | 2,561 |
| Successful Order Rate             | 52.4% |
| Orders with Server Cancel         |   108 |

### Analytical Components

**Daily Payment Performance**

Tracks daily payment results and successful orders.

**Payment Event Coverage**

Compares payment method selection, checkout, payment result, successful
payment, and server cancellation events.

**Weekly Successful Order Rate**

Evaluates changes in successful booking rates over time.

**Checkout by Hour**

Identifies temporal patterns in checkout activity.

**Payment Tracking Gaps**

Highlights discrepancies between:

- No Payment Progress Recorded.
- Payment Method without Checkout.
- Checkout without Payment Result.
- Unknown Payment Result.

This dashboard supports both payment performance monitoring and tracking
consistency investigation.

------------------------------------------------------------------------

# 6. Social Listening & NLP Analytics

The Social Listening module transforms unstructured customer reviews
into structured analytical information.

The pipeline combines Python-based crawling, text preprocessing,
sentiment classification, and Aspect-Based Sentiment Analysis.

Its primary objective is to understand not only whether customers are
satisfied or dissatisfied, but also which specific aspects of the
application contribute to their experiences.

## 6.1. Data Collection & Crawling

Python crawlers are responsible for retrieving customer reviews from
external platforms.

### Implemented Crawlers

``` text
crawler_google_play.py
crawler_app_store.py
```

The crawlers collect review information and pass it to the data loading
layer.

The ingestion process is designed to support incremental collection and
prevent duplicate review records.

### Additional Processing Utilities

The project includes supporting scripts for data loading and processing:

``` text
normalize_vietnamese.py
predict_real_reviews.py
load_absa_to_db.py
import_absa_results.py
run_absa_pipeline.py
```

These utilities support Vietnamese text normalization, review
processing, ABSA integration, and database loading.

## 6.2. Text Preprocessing

Raw customer reviews often contain inconsistent formatting, emojis,
informal expressions, and Vietnamese-specific linguistic
characteristics.

The preprocessing pipeline standardizes review content before analytical
processing.

The processing stages include:

1.  Text cleaning.
2.  Vietnamese text normalization.
3.  Handling special characters and formatting.
4.  Review validation.
5.  Preparation for sentiment and aspect-level analysis.

Vietnamese text normalization is particularly important because
variations in spelling and informal expressions can affect downstream
classification quality.

## 6.3. Sentiment Analysis

The sentiment analysis layer classifies customer feedback into sentiment
categories.

The current analytical environment uses sentiment classification to
support:

- Positive review identification.
- Negative review identification.
- Neutral or other feedback identification.
- Sentiment distribution analysis.
- Customer experience monitoring.

The resulting classifications are used in Metabase to compare sentiment
across platforms and customer experience aspects.

## 6.4. Aspect-Based Sentiment Analysis (ABSA)

Traditional sentiment analysis assigns a general sentiment to an entire
review.

However, a customer may express both positive and negative opinions
about different aspects of the same application.

For example, a review may describe a convenient search experience while
complaining about payment failures.

To capture these differences, the project incorporates **Aspect-Based
Sentiment Analysis (ABSA)**.

### Model Architecture

The project uses:

**Qwen2.5-7B-Instruct**

ABSA inference is executed through a Kaggle GPU environment using a T4
accelerator.

The model is used to analyze customer reviews and extract structured
information, including:

- Mentioned aspects.
- Aspect-level sentiment.
- Supporting evidence from review content.

### ABSA Processing Architecture

``` text
Raw Customer Reviews
        |
        v
Text Normalization
        |
        v
Review Validation
        |
        v
Prepare Inference Batch
        |
        v
Kaggle GPU Environment
        |
        v
Qwen2.5-7B-Instruct
        |
        v
ABSA Inference
        |
        v
Structured JSON Output
        |
        v
Validation & Deduplication
        |
        v
PostgreSQL Integration
        |
        v
Aspect-level Analytics
```

### ABSA Database Integration

The database integration layer uses dedicated tables:

``` text
processed.social_posts
processed.social_post_absa
processed.social_post_aspects
```

The import utility:

``` text
import_absa_results.py
```

is designed to validate inference results before database insertion.

Validation includes:

- Batch identifier validation.
- Post identifier validation.
- Aspect validation.
- Sentiment validation.
- Evidence validation.
- Duplicate protection.

Database insertion uses transaction-based processing to maintain
consistency across ABSA and aspect-level records.

The pipeline is designed to support structured JSON output and
subsequent SQL-based analytical aggregation.

*Implementation status: Qwen2.5-7B-Instruct inference has been tested
successfully in the Kaggle environment. The complete automated return
and database import integration is still being finalized.*

## 6.5. Customer Experience Monitoring

<figure>
<img src="docs/images/social-listening-overview.jpg"
alt="Social Listening Overview" />
<figcaption aria-hidden="true">Social Listening Overview</figcaption>
</figure>

The Social Listening dashboard consolidates customer feedback into
several analytical dimensions.

### Key Performance Indicators

| KPI                      | Value |
|:-------------------------|------:|
| Total Reviews            |   211 |
| Average Rating           |  3.14 |
| Negative Aspect Mentions |   120 |
| Pending Reviews          |     5 |

### Sentiment Distribution

| Sentiment |  Share |
|:----------|-------:|
| Negative  | 60.91% |
| Positive  | 38.07% |
| Other     |  1.02% |

### Rating Distribution by Platform

Compares App Store and Google Play ratings across three groups:

- High: 4–5 stars.
- Neutral: 3 stars.
- Low: 1–2 stars.

### Aspect Sentiment Analysis

Analyzes customer sentiment across eight experience dimensions:

- App Usability.
- Booking & Search.
- Customer Support.
- Payment.
- Pricing & Promotion.
- Refund & Cancellation.
- Service Quality.
- Trip & Ticket Information.

### Top Negative Aspects

| Aspect                    | Negative Mentions |
|:--------------------------|------------------:|
| Customer Support          |                32 |
| Service Quality           |                20 |
| Refund & Cancellation     |                19 |
| App Usability             |                14 |
| Payment                   |                11 |
| Trip & Ticket Information |                 9 |
| Booking & Search          |                 8 |
| Pricing & Promotion       |                 7 |

### Negative Review Details

The dashboard also provides review-level information containing:

- Platform.
- Rating.
- Aspect.
- Sentiment.
- Original review content.

This allows analysts to investigate individual customer complaints
instead of relying exclusively on aggregated metrics.

------------------------------------------------------------------------

# 7. Workflow Automation & Orchestration

The workflow automation layer coordinates the execution of data
collection, loading, processing, and downstream analytical operations.

The project uses n8n as its workflow orchestration platform and FastAPI
as the backend interface for Python processing tasks.

This separation allows Python to handle data-intensive operations while
n8n manages scheduling, execution order, and workflow coordination.

## 7.1. FastAPI Worker

The FastAPI Worker acts as an API layer between n8n and Python-based
data processing scripts.

Instead of implementing crawling and NLP operations directly inside n8n,
the workflow sends HTTP requests to the worker, which executes the
corresponding Python functions.

### Worker Responsibilities

- Trigger Google Play review crawling.
- Trigger App Store review crawling.
- Load collected reviews into PostgreSQL.
- Execute preprocessing operations.
- Coordinate ABSA processing.
- Expose backend processing endpoints.

### API Endpoints

| Method | Endpoint             | Responsibility              |
|:-------|:---------------------|:----------------------------|
| POST   | `/crawl/google-play` | Collect Google Play reviews |
| POST   | `/crawl/app-store`   | Collect App Store reviews   |
| POST   | `/load/google-play`  | Load Google Play data       |
| POST   | `/load/app-store`    | Load App Store data         |
| POST   | `/process`           | Execute review processing   |

The worker runs as a local Windows-hosted service and is accessed by n8n
through HTTP requests.

The project workspace is organized around:

``` text
C:\Users\minhn\vexere-analytics
```

## 7.2. n8n Workflow Orchestration

n8n is used to coordinate the data pipeline through scheduled execution
and HTTP-based communication with the FastAPI Worker.

### Social Listening Workflow

The current automated ingestion workflow follows this sequence:

``` text
             Schedule Trigger
                    |
                    v
          Crawl Google Play Reviews
                    |
                    v
           Crawl App Store Reviews
                    |
                    v
            Load Review Data
                    |
                    v
          Normalize & Preprocess
                    |
                    v
          Store Processed Records
                    |
                    v
             PostgreSQL
```

### Scheduled Execution

The configured social ingestion workflow is scheduled to execute daily
at:

**02:00 AM – Asia/Ho_Chi_Minh (UTC+7)**

The schedule supports recurring data collection and processing without
requiring manual execution.

### Workflow Design Principles

**Separation of Concerns**

n8n handles orchestration, while Python handles crawling and data
processing.

**Incremental Processing**

New records are processed without unnecessarily duplicating previously
stored reviews.

**API-based Integration**

HTTP requests connect workflow nodes with the FastAPI Worker.

**Extensibility**

Additional data sources and processing stages can be integrated without
redesigning the entire architecture.

## 7.3. AI Processing Orchestration

The broader workflow architecture also includes GPU-based ABSA
inference.

Because Qwen2.5-7B-Instruct inference is executed in a Kaggle GPU
environment, the workflow requires coordination between the local
processing environment and the remote inference environment.

The intended sequence is:

``` text
PostgreSQL Processed Reviews
           |
           v
      Prepare Batch
           |
           v
     Kaggle Upload
           |
           v
 Qwen2.5-7B-Instruct
           |
           v
   ABSA JSON Output
           |
           v
  Local Result Retrieval
           |
           v
  Validation & Import
           |
           v
       PostgreSQL
```

This architecture separates large-model inference from the local
application environment while retaining PostgreSQL as the centralized
analytical storage layer.

------------------------------------------------------------------------

# 8. AI-powered Decision Intelligence

The AI Decision Intelligence layer is designed to extend the platform
beyond traditional dashboard-based reporting.

Instead of requiring analysts to manually inspect multiple dashboards
and interpret individual metrics, the system introduces an AI-powered
analytical assistant capable of retrieving structured information,
interpreting analytical results, and generating business-oriented
insights.

The intended architecture combines:

- PostgreSQL as the analytical data source.
- FastAPI as the backend execution layer.
- n8n as the orchestration engine.
- Gemini API as the reasoning and report-generation model.

## 8.1. AI Analyst Architecture

The Vexere AI Analyst is an AI Agent-based conversational intelligence
layer connecting Product Analytics and Social Listening through
analytical tools.

The Python AI Agent manages the interaction flow: it receives user
questions through the Telegram Bot, determines which analytical tools
are relevant, invokes those tools to retrieve evidence from PostgreSQL,
and coordinates the response. Gemini API serves as the LLM reasoning
layer that interprets the retrieved results and generates contextual,
business-oriented explanations. The Telegram Bot provides the current
conversational access point.

### Target Architecture

``` mermaid
flowchart TB
    U["Business User"] --> A["Telegram Bot"]

    A --> B["Python AI Analyst"]

    B --> C["Analytical Tool Registry"]

    C --> D["Product Analytics Tools"]
    C --> E["Social Listening Tools"]
    C --> F["Data Quality / SQL Tools"]

    D --> P["PostgreSQL"]
    E --> P
    F --> P

    P --> C

    C --> I["Gemini API"]
    I --> J["Business Interpretation"]
    J --> K["Insights & Recommendations"]

    K --> A
    M["n8n Workflow Orchestration"] --> L["Daily Intelligence Report"]
    M --> R["Anomaly Alert"]
    L --> N["Telegram"]
    R --> N

    style I fill:#8B75C9,color:#fff
    style P fill:#336791,color:#fff
    style M fill:#EA4B71,color:#fff
```

*This diagram represents the AI Analyst architecture. The Telegram Bot
and core analytical tool integration are implemented; additional
analytical capabilities can be extended over time.*

## 8.2. Analytical Tool Integration

The AI Analyst capabilities are organized into five analytical tool
groups.

| Tool Group            | Responsibility                                                           |
|:----------------------|:-------------------------------------------------------------------------|
| Product Analytics     | Retrieve booking funnel, search, trip, and payment metrics               |
| Social Listening      | Retrieve sentiment, ratings, aspects, and customer complaints            |
| Cross-source Analysis | Connect behavioral trends with customer feedback                         |
| Data Quality          | Investigate missing data, tracking inconsistencies, and abnormal records |
| Reporting             | Generate structured summaries, insights, and recommendations             |

These tools provide the AI model with relevant analytical context rather
than relying exclusively on general language-model knowledge. Tool
availability and returned data determine which analyses can be supported
in a given interaction.

## 8.3. Cross-source Intelligence

One of the key objectives of the AI Analyst is to combine behavioral
metrics with customer feedback.

For example:

**Scenario 1: Booking Conversion Investigation**

The analyst can investigate declining Search → Trip Selection conversion
and retrieve relevant customer feedback related to search usability,
route information, and application performance.

**Scenario 2: Payment Experience Investigation**

The analyst can compare payment tracking metrics with negative customer
reviews related to payment failures, transaction status, and refund
issues.

**Scenario 3: Customer Support Investigation**

The analyst can identify frequently mentioned customer support
complaints and compare them with changes in booking activity or
service-related metrics.

**Scenario 4: Product Experience Monitoring**

The analyst can combine application ratings, sentiment distribution, and
aspect-level complaints to identify areas requiring product
improvements.

These scenarios illustrate the intended use of cross-source analytical
intelligence.

## 8.4. AI-generated Business Insights

The AI Analyst uses Gemini to interpret structured analytical
information retrieved by its tools and produce business-oriented
explanations.

The report and analysis output structure includes:

- Executive Summary.
- Key Performance Indicators.
- Significant Changes.
- Detected Issues.
- Supporting Analytical Evidence.
- Business Implications.
- Recommended Actions.

The goal is to transform technical metrics into concise, understandable
insights that can support management decision-making, while keeping
conclusions grounded in the retrieved data.

------------------------------------------------------------------------

# 9. Automated Reporting & Anomaly Detection

The reporting layer transforms analytical results into automatically
generated business reports.

Instead of requiring users to access multiple dashboards and manually
prepare summaries, the system aims to retrieve relevant metrics,
identify significant changes, and generate structured reports for
stakeholders.

Two primary report types are defined.

## 9.1. Daily Intelligence Report

The Daily Intelligence Report provides a consolidated overview of
business performance using retrieved Product Analytics and Social
Listening metrics.

### Reporting Scope

**Product Analytics**

- Search volume and conversion performance.
- Trip selection activity.
- Booking funnel progression.
- Payment performance.
- Successful order rate.
- Significant changes in behavioral metrics.

**Social Listening**

- New customer review volume.
- Average rating.
- Positive and negative sentiment distribution.
- Top negative experience aspects.
- Emerging customer complaints.

**AI-generated Insights**

- Executive Summary.
- Key Performance Highlights.
- Cross-source Findings.
- Business Implications.
- Recommended Actions.

### Target Workflow

``` text
        Daily Schedule
               |
               v
      Retrieve PostgreSQL Data
               |
               v
      Aggregate Analytical KPIs
               |
               v
       Prepare AI Context
               |
               v
          Gemini API
               |
               v
      Generate Daily Report
               |
               v
          Format Output
               |
               v
         n8n Delivery
               |
               v
            Telegram
```

The intended reporting schedule is:

**08:00 AM – Asia/Ho_Chi_Minh (UTC+7)**

## 9.2. Anomaly Alert Report

The Anomaly Alert workflow identifies unusual changes in key analytical
metrics and sends notifications when configured alert conditions are
triggered.

Unlike the daily report, which provides a broad overview, the anomaly
report focuses on potentially important deviations requiring further
investigation.

### Target Monitoring Dimensions

| Category            | Monitoring Metrics                                                  |
|:--------------------|:--------------------------------------------------------------------|
| Product Analytics   | Search volume, funnel conversion, successful order rate             |
| Payment             | Payment event coverage, payment results, server cancellations       |
| Social Listening    | Negative review volume, average rating                              |
| Customer Experience | Negative aspect mentions, sentiment distribution                    |
| Data Quality        | Missing identifiers, unexpected event patterns, processing failures |

### Anomaly Detection Workflow

``` text
       Pipeline Execution
               |
               v
      Retrieve Latest Metrics
               |
               v
       Calculate KPI Changes
               |
               v
      Evaluate Alert Conditions
               |
               v
       Anomaly Detected?
               |
          +----+----+
          |         |
         No        Yes
          |         |
          v         v
       Continue  Prepare Alert
                    |
                    v
                 Gemini API
                    |
                    v
             Generate Explanation
                    |
                    v
                 n8n
                    |
                    v
                 Telegram
```

The monitoring workflow distinguishes metric deviations from potentially
meaningful operational issues. Alerts should be interpreted alongside
the underlying KPI evidence.

AI-generated explanations should be grounded in retrieved metrics and
supporting evidence rather than treating every statistical fluctuation
as a confirmed business incident.

## 9.3. Automated Report API

The planned FastAPI analyst service exposes dedicated endpoints for
report retrieval and generation.

| Method | Endpoint                  | Responsibility                       |
|:-------|:--------------------------|:-------------------------------------|
| POST   | `/analyst/daily-report`   | Generate Daily Intelligence Report   |
| POST   | `/analyst/anomaly-alert`  | Generate Anomaly Alert Report        |
| GET    | `/analyst/reports/latest` | Retrieve the latest available report |

These endpoints describe the report API design where applicable. The
implemented reporting workflow retrieves analytical data, uses Gemini to
generate business-oriented explanations, and delivers report messages
through Telegram.

## 9.4. Report Delivery

Telegram is selected as the intended notification channel for automated
reporting.

The implemented delivery workflow provides:

- Scheduled Daily Intelligence Reports.
- Event-triggered Anomaly Alerts.
- Executive-friendly summaries.
- Supporting KPI information.
- Recommended investigation and corrective actions.

*Implementation status: Daily Intelligence Report and Anomaly Alert are
treated as completed project components. They support automated
analytical reporting and alert delivery through the configured workflow.
This describes the current project implementation, not a claim of
enterprise-scale production deployment.*

------------------------------------------------------------------------

# 10. Technology Stack & Infrastructure Deployment

## 10.1. Technology Stack

| Technology          | Purpose                      | Key Implementation                                            |
|:--------------------|:-----------------------------|:--------------------------------------------------------------|
| Python              | Data Engineering             | Crawlers, loaders, preprocessing, data validation             |
| PostgreSQL          | Database Management          | Raw, processed, and analytical data storage                   |
| SQL                 | Data Analytics               | Event aggregation, funnel analysis, KPI calculation           |
| FastAPI             | Backend API                  | Python worker endpoints and analytical services               |
| n8n                 | Workflow Automation          | Scheduled ingestion and workflow orchestration                |
| Metabase            | Business Intelligence        | Interactive Product Analytics and Social Listening dashboards |
| Qwen2.5-7B-Instruct | Large Language Model         | Aspect-Based Sentiment Analysis                               |
| Gemini API          | Generative AI                | Business interpretation and report generation                 |
| Kaggle GPU / T4     | Model Inference              | Remote GPU execution for ABSA                                 |
| Docker              | Containerization             | Isolated application services                                 |
| Docker Compose      | Infrastructure Orchestration | Multi-container environment deployment                        |
| Telegram Bot        | Interaction & Notification   | AI Analyst conversations and automated report/alert delivery  |

## 10.2. Docker Infrastructure

The local environment is organized around three primary containerized
services.

| Service    | Docker Image                     |                Port | Responsibility        |
|:-----------|:---------------------------------|--------------------:|:----------------------|
| PostgreSQL | `postgres:16`                    | 5433 (host mapping) | Database              |
| Metabase   | `metabase/metabase:latest`       |                3000 | Business Intelligence |
| n8n        | `docker.n8n.io/n8nio/n8n:latest` |                5678 | Workflow Automation   |

The FastAPI Worker operates separately in the local Windows environment
and communicates with n8n through HTTP requests. The AI Analyst also
uses its Python analytical tools to query PostgreSQL.

### Infrastructure Architecture

``` mermaid
flowchart TB
    subgraph LOCAL["LOCAL DEVELOPMENT ENVIRONMENT"]
        subgraph DOCKER["DOCKER COMPOSE"]
            P["PostgreSQL 16"]
            M["Metabase"]
            N["n8n"]
        end

        F["FastAPI Worker<br/>Windows Host"]
        C["Python Crawlers & Processing"]
    end

    K["Kaggle GPU / T4"]
    G["Gemini API"]
    T["Telegram"]

    N --> F
    F --> C
    C --> P
    M --> P

    N --> K
    N --> G
    N --> T

    style P fill:#336791,color:#fff
    style M fill:#509EE3,color:#fff
    style N fill:#EA4B71,color:#fff
    style G fill:#8B75C9,color:#fff
```

*The diagram shows the local infrastructure and its connections to
remote AI inference and notification services.*

## 10.3. Running the Environment

### 1. Clone the Repository

``` bash
git clone <repository-url>
cd <project-directory>
```

### 2. Start Docker Services

``` bash
docker compose up -d
```

### 3. Verify Running Containers

``` bash
docker compose ps
```

### 4. Access Applications

| Application | URL                   |
|:------------|:----------------------|
| Metabase    | http://localhost:3000 |
| n8n         | http://localhost:5678 |
| PostgreSQL  | localhost:5433        |

### 5. Start FastAPI Worker

Activate the project’s Python environment and run the FastAPI
application.

``` bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The command assumes the FastAPI entry point is `main.py` and the
application object is named `app`; adjust it according to the actual
project structure.

### 6. View Container Logs

``` bash
docker compose logs -f
```

### 7. Stop the Environment

``` bash
docker compose down
```

------------------------------------------------------------------------

# 11. Key Analytical Findings

### Finding 1: Significant Conversion Drop-off Occurs During the Booking Journey

The Search Journey dashboard records 148,888 search sessions, while only
41,964 sessions progress to trip selection, representing a Search → Trip
conversion rate of 28.18%.

Further conversion declines occur at subsequent stages, highlighting the
importance of investigating user friction throughout the booking
process.

### Finding 2: Payment Event Coverage Reveals Potential Tracking Gaps

The Payment Journey dashboard identifies differences between payment
method selection, checkout, and payment result events.

These differences highlight the importance of investigating both booking
abandonment and tracking consistency.

### Finding 3: Customer Dissatisfaction Is Concentrated in Specific Experience Areas

The Social Listening dashboard records 120 negative aspect mentions.

Customer Support, Service Quality, and Refund & Cancellation are the
three most frequently mentioned negative experience categories.

### Finding 4: Behavioral Analytics and Customer Feedback Provide Complementary Insights

Product Analytics explains where customers interact with or abandon the
booking journey, while Social Listening provides additional context
about their experiences.

Combining these data sources creates opportunities for more
comprehensive customer experience investigation.

### Finding 5: AI Creates Opportunities for Proactive Decision Intelligence

Traditional dashboards require analysts to manually inspect metrics and
identify significant changes.

The proposed AI-powered reporting architecture extends this process by
connecting structured analytical data with generative AI, enabling
automated insight generation and more proactive operational monitoring.

------------------------------------------------------------------------

# 12. Future Enhancements

### Advanced Customer Journey Analytics

Improve sessionization, event sequencing, and cross-device behavioral
analysis to reconstruct customer journeys more accurately.

### Automated Data Quality Monitoring

Introduce systematic validation for missing identifiers, duplicate
events, inconsistent timestamps, and incomplete tracking sequences.

### Expanded Social Listening Coverage

Integrate additional sources such as Facebook, Threads, Google Reviews,
and other relevant customer feedback platforms.

### Fully Automated ABSA Pipeline

Complete the end-to-end integration between Kaggle GPU inference,
FastAPI, and PostgreSQL to automate the entire aspect-based sentiment
processing lifecycle.

### AI-powered Natural Language Analytics

Expand the AI Analyst with additional analytical tools, stronger
temporal trend analysis, more detailed aspect-level investigation,
SQL-based data retrieval, and evidence-grounded explanations.

### Advanced Anomaly Detection

Develop more sophisticated detection techniques using historical
baselines, statistical thresholds, and machine learning to identify
unusual changes in booking and customer experience metrics.

### Expanded Automated Executive Reporting

Extend the completed Daily Intelligence Report and Anomaly Alert
workflows with richer metrics, clearer evidence summaries, improved
monitoring coverage, and more robust delivery handling.

### Predictive Customer Analytics

Explore machine learning models for booking conversion prediction,
abandonment risk estimation, and customer experience trend forecasting.

### Production-ready Deployment

Extend the current local infrastructure toward a production environment
with improved monitoring, security, service reliability, and scalable
data processing.

------------------------------------------------------------------------

## Author

**Minh Nguyen** 🐧

## 📫 Connect With Me

- LinkedIn: https://www.linkedin.com/in/minhnguyen293/
- Email: minhnguyen29p304@gmail.com

------------------------------------------------------------------------

⭐ Nothing is impossible.

💫 Learn, learn more, learn forever.
