-- BrandSynapse ClickHouse Time-Series Schema Initializer (v2.0)

CREATE TABLE IF NOT EXISTS default.feedback_events_realtime
(
    event_id String,
    tenant_id String,
    source LowCardinality(String),
    timestamp DateTime64(3, 'UTC'),
    processed_at DateTime64(3, 'UTC'),
    raw_text String,
    cleaned_text String,
    sentiment_label LowCardinality(String), -- Positive, Negative, Neutral
    sentiment_score Float32,
    is_complaint UInt8,
    complaint_urgency LowCardinality(String), -- Low, Medium, High, Critical
    complaint_categories Array(String),
    keywords Array(String),
    topic_id Int32,
    topic_label String,
    processing_latency_ms Float32
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
PRIMARY KEY (tenant_id, timestamp)
ORDER BY (tenant_id, timestamp, source, event_id);

-- ClickHouse Materialized View for 1-Minute Aggregations
CREATE MATERIALIZED VIEW IF NOT EXISTS default.mv_feedback_1min_summary
ENGINE = SummingMergeTree()
PRIMARY KEY (tenant_id, window_start)
ORDER BY (tenant_id, window_start)
AS SELECT
    tenant_id,
    toStartOfMinute(timestamp) AS window_start,
    count() AS total_volume,
    countIf(sentiment_label = 'Negative') AS negative_count,
    countIf(sentiment_label = 'Positive') AS positive_count,
    countIf(sentiment_label = 'Neutral') AS neutral_count,
    countIf(is_complaint = 1) AS complaint_count,
    sum(processing_latency_ms) AS total_latency_ms
FROM default.feedback_events_realtime
GROUP BY tenant_id, window_start;
