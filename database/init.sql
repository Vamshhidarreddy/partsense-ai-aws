CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS documents (
 document_id BIGSERIAL PRIMARY KEY, filename TEXT NOT NULL,
 sha256 TEXT NOT NULL UNIQUE, authority TEXT NOT NULL DEFAULT 'unknown',
 revision TEXT, ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS document_chunks (
 chunk_id BIGSERIAL PRIMARY KEY,
 document_id BIGINT NOT NULL REFERENCES documents(document_id) ON DELETE CASCADE,
 chunk_index INTEGER NOT NULL, content TEXT NOT NULL, page_number INTEGER,
 embedding vector(384) NOT NULL, embedding_model TEXT NOT NULL,
 UNIQUE(document_id,chunk_index)
);
CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON document_chunks
 USING ivfflat (embedding vector_cosine_ops) WITH (lists=50);
CREATE TABLE IF NOT EXISTS vehicles (
 vehicle_id TEXT PRIMARY KEY, make TEXT NOT NULL, model TEXT NOT NULL,
 year INTEGER NOT NULL, engine TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS parts (
 part_id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
 description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS compatibility (
 part_id TEXT REFERENCES parts(part_id), vehicle_id TEXT REFERENCES vehicles(vehicle_id),
 PRIMARY KEY(part_id,vehicle_id)
);
CREATE TABLE IF NOT EXISTS escalation_events (
 event_id BIGSERIAL PRIMARY KEY, question TEXT NOT NULL, reason TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'open', created_at TIMESTAMPTZ DEFAULT now()
);
INSERT INTO vehicles VALUES
('V001','Aurex','Compact',2019,'1.2L Petrol'),
('V002','Aurex','Compact',2021,'1.5L Diesel'),
('V003','Norvik','Sedan',2018,'1.6L Petrol'),
('V004','Norvik','Sedan',2022,'2.0L Diesel'),
('V005','Tarso','SUV',2020,'1.4L Turbo Petrol'),
('V006','Tarso','SUV',2023,'2.2L Diesel')
ON CONFLICT DO NOTHING;
INSERT INTO parts VALUES
('P001','Engine air filter','Filtration','Filters intake air.'),
('P002','Thermostat','Cooling','Regulates coolant flow.'),
('P003','Radiator hose','Cooling','Carries coolant between engine and radiator.'),
('P004','Front brake pad set','Brakes','Friction components for front disc brakes.'),
('P005','Clutch kit','Transmission','Friction disc, pressure plate and release bearing.')
ON CONFLICT DO NOTHING;
