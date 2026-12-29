CREATE DATABASE IF NOT EXISTS coldchain CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE coldchain;
CREATE TABLE IF NOT EXISTS readings (
  id INTEGER NOT NULL AUTO_INCREMENT PRIMARY KEY,
  topic VARCHAR(120) NOT NULL,
  device_id VARCHAR(40) NOT NULL,
  run_id VARCHAR(128) NOT NULL,
  sequence BIGINT NOT NULL,
  timestamp VARCHAR(40) NOT NULL,
  payload TEXT NOT NULL,
  excursion_seconds FLOAT NOT NULL,
  CONSTRAINT uq_reading_identity UNIQUE (topic, run_id, sequence),
  INDEX ix_readings_device_id (device_id),
  INDEX ix_readings_timestamp (timestamp)
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER NOT NULL AUTO_INCREMENT PRIMARY KEY,
  reading_id INTEGER NOT NULL,
  device_id VARCHAR(40) NOT NULL,
  timestamp VARCHAR(40) NOT NULL,
  kind VARCHAR(40) NOT NULL,
  INDEX ix_events_reading_id (reading_id),
  INDEX ix_events_timestamp (timestamp)
);
