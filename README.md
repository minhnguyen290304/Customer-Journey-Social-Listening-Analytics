# 🚆 Vexere – Customer Journey & Social Listening Analytics

> **An end-to-end data analytics solution that combines user behavioral analytics, booking funnel analysis, payment performance monitoring, and social listening to deliver actionable insights into Vexere's digital customer experience.**

---

## Project Overview

In the digital transportation industry, understanding customer behavior requires more than simply tracking the number of bookings or completed transactions. Every interaction across the booking journey generates valuable behavioral data that can reveal user preferences, conversion bottlenecks, and operational inefficiencies.

At the same time, customer reviews across digital platforms provide an additional perspective on service quality, application usability, payment experience, and customer satisfaction.

This project develops an integrated analytics solution for Vexere by combining two complementary analytical domains:

- **Customer Journey Analytics:** Processing and analyzing application tracking events to understand user behavior across the entire booking funnel.
- **Social Listening Analytics:** Analyzing customer reviews from App Store and Google Play to identify sentiment patterns, recurring complaints, and customer experience issues.

The solution leverages **PostgreSQL** for data storage and analytical querying, **SQL** for data transformation and KPI engineering, **Metabase** for interactive dashboard development, and **Docker Compose** for local infrastructure deployment.

By integrating behavioral event data and customer feedback into a unified analytical environment, the project provides both quantitative and qualitative perspectives on customer experience.

#### The project consists of 9 main parts:

```text
1. Project Objectives

2. Data Sources & Dataset Overview

3. Technical Architecture

4. Data Engineering & Database Design

5. Customer Journey Analytics
      5.1. Executive Overview
      5.2. Search Journey
      5.3. Trip Journey
      5.4. Payment Journey

6. Social Listening Analytics

7. Key Analytical Findings

8. Technology Stack & Deployment

9. Future Enhancements
```

---

# 1. Project Objectives

The primary objective is to build an integrated analytics environment capable of transforming raw behavioral events and customer feedback into structured analytical datasets and interactive business intelligence dashboards.

Specifically, the project aims to:

- Build a structured data storage environment using PostgreSQL to manage behavioral tracking events and customer review data.
- Process raw event-level data into meaningful analytical metrics using SQL.
- Reconstruct the customer booking journey through event-based behavioral analysis.
- Measure conversion rates, funnel drop-offs, booking performance, and payment tracking coverage.
- Analyze customer reviews using rating, sentiment, and aspect-level classifications.
- Develop interactive dashboards using Metabase to support operational monitoring and data-driven decision-making.
- Establish a containerized analytics infrastructure using Docker Compose.

The overall objective is to demonstrate how data engineering, SQL analytics, and business intelligence can be integrated into a practical customer experience analytics solution.

---

# 2. Data Sources & Dataset Overview

The project works with two major data domains: application behavioral tracking data and customer review data.

## 2.1. Customer Journey Tracking Dataset

The behavioral dataset contains application tracking events collected from Vexere's train booking journey.

Each record represents an individual user interaction with the application, providing information about the event type, device, timestamp, and associated booking context.

### Dataset Statistics

| Metric | Value |
|---|---:|
| Total Events | 398,121 |
| Unique Devices | 114,170 |
| Unique Orders | 4,887 |
| Data Start Date | March 1, 2026 |
| Data End Date | April 24, 2026 |
| Null Device Events | 16,360 |
| Null Device Rate | 4.11% |

### Data Dictionary

| Column | Data Type | Description |
|---|---|---|
| id | INT64 | Event identifier |
| device_id | STRING | Unique device identifier |
| device_type | STRING | Device category |
| product_type | STRING | Product category |
| event_name | STRING | Name of the tracking event |
| screen_name | STRING | Application screen associated with the event |
| event_time | DATETIME | Timestamp of the event |

### Event Taxonomy

The tracking dataset captures multiple stages of the customer booking journey.

| Event | Description |
|---|---|
| `view_load` | User loads an application page |
| `trip_select` | User selects a train trip |
| `seat_select` | User selects a seat |
| `filter_page_click` | User interacts with filtering functionality |
| `sort` | User changes sorting preferences |
| `information_fill` | User enters booking information |
| `payment_method_select` | User selects a payment method |
| `checkout` | User initiates checkout |
| `coupon_apply` | User applies a promotional coupon |
| `server_cancel` | Booking is cancelled by the server |

### Semi-Structured JSON Attributes

In addition to standard event columns, the dataset contains several JSON-based attributes that provide additional behavioral context.

| JSON Attribute | Description |
|---|---|
| `product_trip` | Train trip information and pricing details |
| `sort` | Sorting configuration and user interactions |
| `filter` | Filtering conditions applied by users |
| `route_page_result` | Search results and route-related information |

These semi-structured fields provide additional analytical dimensions without requiring every attribute to be stored as an individual relational column.

---

## 2.2. Social Listening Dataset

The second dataset contains customer reviews collected from two major mobile application distribution platforms:

- App Store
- Google Play

Unlike behavioral tracking data, customer reviews provide unstructured textual information describing real user experiences, complaints, and satisfaction levels.

The dataset supports analysis across several dimensions:

| Column | Description |
|---|---|
| `platform` | Review source |
| `rating` | Customer rating |
| `aspect` | Customer experience aspect |
| `sentiment` | Sentiment classification |
| `review_content` | Original review text |

The analytical dataset also supports review status monitoring, including pending reviews.

### Customer Experience Aspects

Customer feedback is organized into multiple experience categories:

- App Usability
- Booking & Search
- Customer Support
- Payment
- Pricing & Promotion
- Refund & Cancellation
- Service Quality
- Trip & Ticket Information

These categories allow customer feedback to be analyzed beyond overall ratings, helping identify specific areas that negatively influence customer experience.

### Dataset Statistics

| Metric | Value |
|---|---:|
| Total Reviews | 211 |
| Average Rating | 3.14 |
| Negative Aspect Mentions | 120 |
| Pending Reviews | 5 |
| Review Platforms | 2 |

---

# 3. Technical Architecture

The solution is organized into two analytical pipelines that operate on different data domains and converge at the business intelligence layer.

The first pipeline focuses on behavioral event analytics. Raw tracking events are stored in PostgreSQL, where SQL queries are used to aggregate event-level information into sessions, booking funnel metrics, payment performance indicators, and other analytical measures.

The second pipeline focuses on social listening. Customer reviews are structured around platform, rating, sentiment, and experience aspects, allowing the analytical layer to monitor customer satisfaction and identify recurring negative feedback.

Both analytical domains are exposed through Metabase, providing a centralized environment for interactive dashboard development and operational monitoring.

### Architecture Overview

```mermaid
flowchart TB
    subgraph DS["DATA SOURCES"]
        A["Application Tracking Events"]
        B["App Store Reviews"]
        C["Google Play Reviews"]
    end

    subgraph DE["DATA STORAGE & ENGINEERING"]
        D["PostgreSQL"]
        E["Raw Tracking Events"]
        F["Social Listening Data"]
        G["SQL Transformation & Aggregation"]
    end

    subgraph AN["ANALYTICS LAYER"]
        H["Customer Journey Analytics"]
        I["Social Listening Analytics"]
    end

    subgraph BI["BUSINESS INTELLIGENCE"]
        J["Metabase"]
        K["Executive Overview"]
        L["Search Journey"]
        M["Trip Journey"]
        N["Payment Journey"]
        O["Social Listening Overview"]
    end

    A --> D
    B --> D
    C --> D

    D --> E
    D --> F
    E --> G
    F --> G

    G --> H
    G --> I

    H --> J
    I --> J

    J --> K
    J --> L
    J --> M
    J --> N
    J --> O

    style D fill:#336791,color:#fff
    style J fill:#509EE3,color:#fff
```

### Core Architecture Components

| Layer | Technology | Responsibility |
|---|---|---|
| Data Sources | Tracking Events, App Reviews | Raw behavioral and customer feedback data |
| Data Storage | PostgreSQL | Centralized relational data storage |
| Data Engineering | SQL | Data profiling, transformation, aggregation, KPI calculation |
| Analytics | SQL-based Analytics | Funnel analysis, conversion metrics, sentiment and aspect analysis |
| Visualization | Metabase | Interactive dashboards and analytical reporting |
| Infrastructure | Docker Compose | Containerized service deployment |

---

# 4. Data Engineering & Database Design

The data engineering layer establishes the foundation for all downstream analytical activities.

Instead of performing business calculations directly on raw event records, the project uses PostgreSQL as a centralized data environment to support structured querying, data profiling, and analytical transformations.

## 4.1. Database Infrastructure

The project uses PostgreSQL as the primary relational database.

The tracking dataset is stored in the `raw` schema, with the primary event table:

```sql
raw.tracking_events
```

The database supports analytical queries involving:

- Event-level aggregation
- Device-level analysis
- Order-level analysis
- Timestamp-based filtering
- JSON attribute extraction
- Behavioral sequence analysis

### Initial Data Profiling

Before developing analytical metrics, the dataset is profiled to understand its volume, temporal coverage, uniqueness, and data completeness.

Example SQL queries:

**Total Events**

```sql
SELECT COUNT(*) AS total_events
FROM raw.tracking_events;
```

**Temporal Coverage**

```sql
SELECT
    MIN(event_time) AS min_event_time,
    MAX(event_time) AS max_event_time
FROM raw.tracking_events;
```

**Unique Devices**

```sql
SELECT COUNT(DISTINCT device_id) AS unique_devices
FROM raw.tracking_events;
```

**Unique Orders**

```sql
SELECT COUNT(DISTINCT order_id) AS unique_orders
FROM raw.tracking_events;
```

**Missing Device Identifiers**

```sql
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

These profiling queries establish baseline data quality metrics before downstream analysis.

## 4.2. Event Data Transformation

Raw tracking events contain multiple event types representing different stages of the booking journey.

To support analytical reporting, events need to be interpreted according to their business meaning.

The transformation process focuses on:

- Event classification based on `event_name`.
- Temporal analysis using `event_time`.
- Device-level behavioral aggregation using `device_id`.
- Order-level aggregation using booking identifiers.
- Extraction of relevant attributes from JSON fields.
- Aggregation of event counts and distinct sessions.
- Calculation of conversion and operational performance metrics.

## 4.3. JSON Data Processing

One important technical characteristic of the tracking dataset is the presence of semi-structured JSON attributes.

PostgreSQL JSON operators can be used to extract nested attributes and transform them into analytical dimensions.

For example:

```sql
SELECT
    event_time,
    event_name,
    product_trip
FROM raw.tracking_events;
```

JSON extraction can then be applied depending on the actual nested structure:

```sql
SELECT
    product_trip ->> 'key' AS extracted_value
FROM raw.tracking_events;
```

This approach allows the analytical layer to retain the flexibility of semi-structured event data while supporting relational aggregations.

---

# 5. Customer Journey Analytics

The Customer Journey Analytics layer transforms raw tracking events into meaningful behavioral metrics that describe how users interact with Vexere's booking application.

Rather than treating every event independently, the analysis organizes user interactions into distinct journey stages.

The analytical solution consists of four Metabase dashboards.

## 5.1. Executive Overview

![Executive Overview](docs/images/executive-overview.png)

The Executive Overview dashboard consolidates the most important behavioral and transactional metrics into a single monitoring interface.

### Key Performance Indicators

| KPI | Value |
|---|---:|
| Total Events | 398,121 |
| Unique Devices | 114,170 |
| Total Orders | 4,887 |
| Successful Orders | 2,561 |
| Successful Order Rate | 52.4% |
| Server Cancel Orders | 108 |
| Successful Without Checkout | 1,388 |

### Analytical Components

**Daily Order Performance**

Monitors daily order volume and successful orders, providing visibility into changes in transaction activity over time.

**Core Booking Funnel**

Visualizes the progression of users through the main booking stages:

1. Search
2. Trip Selection
3. Seat Selection
4. Information Fill

The funnel highlights conversion rates and potential drop-off points between consecutive stages.

**Payment Event Coverage by Order**

Compares the number of orders associated with different payment events, helping identify differences between payment method selection, checkout, payment result, and successful payment.

This dashboard serves as the primary entry point for understanding overall booking performance.

---

## 5.2. Search Journey

![Search Journey](docs/images/search-journey.png)

The Search Journey dashboard focuses on user behavior during the initial stage of the booking process.

It evaluates search demand, route preferences, conversion into trip selection, and interactions with application search features.

### Key Performance Indicators

| KPI | Value |
|---|---:|
| Search Sessions | 148,888 |
| Trip Selection Sessions | 41,964 |
| Search → Trip Rate | 28.18% |
| Seat Selection Sessions | 8,125 |
| Information Fill Sessions | 3,085 |
| Trip Selection within 1 min | 67.76% |

### Analytical Components

**Daily Search Volume**

Tracks daily search sessions to identify changes in search demand and behavioral trends.

**Top Search Routes**

Ranks the most frequently searched routes, helping identify popular travel corridors and user demand patterns.

**Customer Journey Funnel**

Measures conversion across the major booking stages, including Search, Trip Selection, Seat Selection, and Information Fill.

**Time to First Trip Selection**

Analyzes the time required for users to progress from searching to selecting their first trip.

**Filter & Sort Feature Usage**

Measures how frequently users interact with filtering and sorting functionality.

This dashboard helps evaluate search experience efficiency and understand how users navigate the application's discovery process.

---

## 5.3. Trip Journey

![Trip Journey](docs/images/trip-journey.png)

The Trip Journey dashboard examines user interactions after search results have been displayed.

The analysis focuses on selected routes, train seat availability, ticket pricing, and travel preferences.

### Key Performance Indicators

| KPI | Value |
|---|---:|
| Trip Selection Events | 82,429 |
| Trip Selection Sessions | 42,189 |
| Unique Routes | 902 |
| Average Ticket Price | 779,941 VND |
| Seat Availability Rate | 57.39% |
| Average Travel Duration | 787 minutes |

### Analytical Components

**Daily Trip Selection**

Monitors daily trip selection events and unique sessions, providing insights into changes in booking consideration activity.

**Seat Availability by Type**

Compares seat availability across different seat categories:

- NGM
- NAC
- NAM

**Top Selected Routes**

Identifies routes receiving the highest number of trip selection events.

**Average Ticket Price by Route**

Compares average ticket prices across routes to understand pricing differences between travel corridors.

**Departure Time Distribution**

Analyzes the distribution of selected trips by departure hour.

**Travel Duration Distribution**

Groups train journeys into duration categories to understand customer preferences regarding travel time.

This dashboard provides a deeper understanding of user preferences after entering the trip selection stage.

---

## 5.4. Payment Journey

![Payment Journey](docs/images/payment-journey.png)

The Payment Journey dashboard focuses on the final stages of the booking process, from payment method selection to checkout and transaction results.

The analysis aims to identify payment tracking gaps, monitor transaction outcomes, and evaluate successful booking performance.

### Key Performance Indicators

| KPI | Value |
|---|---:|
| Total Orders | 4,887 |
| Orders with Payment Method Select | 3,802 |
| Orders with Checkout | 1,748 |
| Orders with Payment Result | 2,567 |
| Successful Orders | 2,561 |
| Successful Order Rate | 52.4% |
| Orders with Server Cancel | 108 |

### Analytical Components

**Daily Payment Performance**

Tracks daily payment result activity and successful orders to monitor transaction performance over time.

**Payment Event Coverage**

Compares order counts across different payment events:

- Payment Method Selected
- Checkout
- Payment Result
- Successful Payment
- Server Cancel

**Weekly Successful Order Rate**

Evaluates changes in successful order rates across weekly reporting periods.

**Checkout by Hour**

Analyzes checkout activity by hour of day to identify temporal patterns in transaction behavior.

**Payment Tracking Gaps**

Highlights differences between payment stages, including:

- No Payment Progress Recorded
- Payment Method without Checkout
- Checkout without Payment Result
- Unknown Payment Result

This dashboard helps distinguish between booking funnel abandonment and potential gaps in payment event tracking.

---

# 6. Social Listening Analytics

![Social Listening Overview](docs/images/social-listening-overview.png)

While behavioral analytics explains how customers interact with the application, social listening provides additional context about their actual experiences and perceptions.

This analytical module processes customer reviews from App Store and Google Play, organizing them into structured dimensions for monitoring customer satisfaction and identifying recurring issues.

## 6.1. Review Analytics

The dashboard provides a centralized overview of customer reviews through four key indicators.

| KPI | Value |
|---|---:|
| Total Reviews | 211 |
| Average Rating | 3.14 |
| Negative Aspect Mentions | 120 |
| Pending Reviews | 5 |

These indicators provide an initial assessment of customer feedback volume, overall rating, negative experience mentions, and review processing status.

## 6.2. Sentiment Distribution

Sentiment analysis categorizes customer feedback into three primary groups:

- Negative
- Positive
- Other

The current dashboard reports the following sentiment distribution:

| Sentiment | Share |
|---|---:|
| Negative | 60.91% |
| Positive | 38.07% |
| Other | 1.02% |

The distribution highlights the proportion of positive and negative customer feedback, allowing further investigation into customer dissatisfaction.

## 6.3. Rating Distribution by Platform

Customer ratings are compared between App Store and Google Play.

The analysis groups reviews into three rating categories:

- High: 4–5 stars
- Neutral: 3 stars
- Low: 1–2 stars

This comparison helps identify differences in customer satisfaction between distribution platforms.

## 6.4. Aspect Sentiment Analysis

Instead of evaluating reviews only through their overall sentiment, the dashboard examines customer sentiment across specific experience aspects.

The analyzed categories include:

- App Usability
- Booking & Search
- Customer Support
- Payment
- Pricing & Promotion
- Refund & Cancellation
- Service Quality
- Trip & Ticket Information

Each aspect is further segmented into sentiment categories:

- Negative
- Positive
- Neutral
- Mixed

This structure enables more granular investigation of customer experience issues.

## 6.5. Top Negative Aspects

The dashboard ranks experience categories according to the number of negative mentions.

The current analysis highlights the following areas:

| Aspect | Negative Mentions |
|---|---:|
| Customer Support | 32 |
| Service Quality | 20 |
| Refund & Cancellation | 19 |
| App Usability | 14 |
| Payment | 11 |
| Trip & Ticket Information | 9 |
| Booking & Search | 8 |
| Pricing & Promotion | 7 |

This ranking helps prioritize customer experience issues based on the frequency of negative mentions.

## 6.6. Negative Review Details

The dashboard also provides a detailed review-level table containing:

- Platform
- Rating
- Aspect
- Sentiment
- Review Content

This enables users to move from aggregated metrics to individual customer comments, supporting deeper investigation of specific complaints and customer pain points.

By combining sentiment distribution, aspect-level analysis, and review-level details, the social listening module provides a structured approach to monitoring customer feedback.

---

# 7. Key Analytical Findings

### Finding 1: Significant Drop-off Occurs During the Booking Journey

The Search Journey dashboard records 148,888 search sessions, while only 41,964 sessions progress to trip selection, representing a Search → Trip conversion rate of 28.18%.

Further conversion declines occur at subsequent stages, with 8,125 seat selection sessions and 3,085 information fill sessions.

This highlights the importance of examining user behavior beyond search activity and identifying potential friction throughout the booking funnel.

### Finding 2: Payment Events Reveal Potential Tracking Gaps

The Payment Journey dashboard shows differences between payment method selection, checkout, and payment result events.

For example, 3,802 orders have payment method selection events, compared with 1,748 orders with checkout events and 2,567 orders with payment result events.

These differences highlight the importance of analyzing event coverage and validating tracking consistency across transaction stages.

### Finding 3: Booking Performance Varies Across Routes and Travel Preferences

The Trip Journey dashboard identifies 902 unique routes and an average ticket price of 779,941 VND.

Differences in route popularity, departure times, seat availability, and travel duration provide useful information for understanding customer travel preferences.

### Finding 4: Customer Dissatisfaction Is Concentrated in Specific Experience Areas

The Social Listening dashboard records 120 negative aspect mentions.

Customer Support, Service Quality, and Refund & Cancellation represent the three highest-ranked negative aspects.

These categories should receive further investigation to understand the underlying reasons behind customer dissatisfaction.

### Finding 5: Behavioral Analytics and Social Listening Provide Complementary Perspectives

Behavioral analytics identifies where users experience friction throughout the booking journey, while social listening provides direct feedback about their experiences.

Combining these two analytical domains creates a more comprehensive view of customer experience than relying on either behavioral metrics or customer reviews independently.

---

# 8. Technology Stack & Deployment

## 8.1. Technology Stack

| Technology | Purpose | Implementation |
|---|---|---|
| PostgreSQL | Database Management | Relational data storage, analytical queries, JSON processing |
| SQL | Data Engineering & Analytics | Data profiling, aggregation, funnel analysis, KPI calculation |
| Metabase | Business Intelligence | Interactive dashboards, visualization, analytical reporting |
| Docker | Containerization | Isolated service environments |
| Docker Compose | Infrastructure Orchestration | Multi-container application deployment |
| n8n | Workflow Automation Infrastructure | Workflow orchestration environment |

### Technology Highlights

**PostgreSQL**

Used as the central database for storing and querying behavioral tracking data and structured analytical datasets.

**SQL**

Serves as the primary analytical language for event aggregation, behavioral analysis, conversion calculations, and KPI generation.

**Metabase**

Provides a self-service business intelligence environment where analytical queries are transformed into interactive dashboards.

**Docker Compose**

Simplifies local infrastructure deployment by managing the database, visualization platform, and workflow automation service through a unified configuration.

## 8.2. Docker Infrastructure

The local analytics environment is organized into three main services.

| Service | Docker Image | Port | Responsibility |
|---|---|---:|---|
| PostgreSQL | `postgres:16` | 5432 | Database |
| Metabase | `metabase/metabase:latest` | 3000 | Business Intelligence |
| n8n | `docker.n8n.io/n8nio/n8n:latest` | 5678 | Workflow Automation |

### Infrastructure Architecture

```mermaid
flowchart TB
    subgraph DC["DOCKER COMPOSE"]
        P["PostgreSQL 16<br/>Port 5432"]
        M["Metabase<br/>Port 3000"]
        N["n8n<br/>Port 5678"]
    end

    U["User / Analyst"] --> M
    M --> P
    N -.-> P

    style P fill:#336791,color:#fff
    style M fill:#509EE3,color:#fff
    style N fill:#EA4B71,color:#fff
```

### Running the Environment

**1. Clone the repository**

```bash
git clone <repository-url>
cd <project-directory>
```

**2. Start the Docker services**

```bash
docker compose up -d
```

**3. Verify running containers**

```bash
docker compose ps
```

**4. Access the applications**

| Application | URL |
|---|---|
| Metabase | http://localhost:3000 |
| n8n | http://localhost:5678 |
| PostgreSQL | localhost:5432 |

**5. View service logs**

```bash
docker compose logs -f
```

**6. Stop the environment**

```bash
docker compose down
```

> Note: Database credentials, environment variables, volume configuration, and connection settings should be defined in the project's Docker Compose configuration. The commands above assume the services and required configurations have already been prepared.

## 8.3. Connecting Metabase to PostgreSQL

After starting the environment:

1. Open Metabase at `http://localhost:3000`.
2. Complete the initial setup.
3. Navigate to Admin → Databases.
4. Add a PostgreSQL database connection.
5. Configure the database host, port, database name, username, and password.
6. Select the relevant schemas and synchronize the database metadata.

Once connected, PostgreSQL tables and SQL queries can be used as data sources for Metabase questions and dashboards.

---

# 9. Future Enhancements

### Automated Data Ingestion

Develop automated ingestion pipelines for behavioral tracking events and customer reviews, reducing manual data preparation and enabling more frequent analytical updates.

### Advanced Sessionization

Implement more robust session identification and event sequencing to reconstruct user journeys accurately across devices and application sessions.

### Incremental Data Processing

Introduce incremental loading and transformation strategies to avoid repeatedly processing the entire tracking dataset as data volume increases.

### Data Quality Monitoring

Establish automated validation checks for missing identifiers, duplicate events, invalid timestamps, inconsistent event sequences, and incomplete payment tracking.

### Advanced Customer Voice Analytics

Extend the existing social listening module with more advanced NLP techniques, including aspect-based sentiment analysis, topic modeling, and automated complaint categorization.

### Automated Operational Reporting

Extend the analytics infrastructure with n8n workflows to schedule reporting, monitor critical metrics, and distribute automated analytical summaries.

### Predictive Customer Journey Analytics

Explore machine learning approaches for predicting booking conversion, identifying potential abandonment behavior, and detecting abnormal changes in customer activity.

---

## Author

**Minh Nguyen** 🐧

## 📫 Connect With Me

- LinkedIn: https://www.linkedin.com/in/minhnguyen293/
- Email: minhnguyen29p304@gmail.com

---

⭐ Nothing is impossible.

💫 Learn, learn more, learn forever.
