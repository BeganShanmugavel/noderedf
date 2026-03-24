CREATE DATABASE IF NOT EXISTS industrial_solar;
USE industrial_solar;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(120) NOT NULL,
  role ENUM('admin','user') NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_email (email)
);

CREATE TABLE plants (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  site_name VARCHAR(200) NOT NULL,
  location VARCHAR(200) NOT NULL,
  capacity_kw FLOAT NOT NULL,
  timezone VARCHAR(64) NOT NULL DEFAULT 'UTC',
  status VARCHAR(40) NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_plants_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_plants_user (user_id)
);

CREATE TABLE telemetry_logs (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT NOT NULL,
  timestamp DATETIME NOT NULL,
  voltage FLOAT NOT NULL,
  current FLOAT NOT NULL,
  power FLOAT NOT NULL,
  irradiance FLOAT NOT NULL,
  temperature FLOAT NOT NULL,
  efficiency FLOAT NOT NULL,
  source VARCHAR(24) NOT NULL DEFAULT 'simulator',
  CONSTRAINT fk_telemetry_plant FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE,
  INDEX idx_telemetry_plant_ts (plant_id, timestamp)
);

CREATE TABLE alerts (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT NOT NULL,
  severity ENUM('low','medium','high') NOT NULL,
  category VARCHAR(64) NOT NULL,
  message VARCHAR(500) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_alerts_plant FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE,
  INDEX idx_alerts_plant (plant_id)
);

CREATE TABLE ai_analysis_logs (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT NOT NULL,
  predicted_power FLOAT NOT NULL,
  efficiency_score FLOAT NOT NULL,
  anomaly_score FLOAT NOT NULL,
  fault_risk_score FLOAT NOT NULL,
  summary VARCHAR(500) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_ai_plant FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE,
  INDEX idx_ai_plant (plant_id)
);

CREATE TABLE expenses (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT NOT NULL,
  amount FLOAT NOT NULL,
  category VARCHAR(120) NOT NULL,
  note VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_expenses_plant FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE,
  INDEX idx_expenses_plant (plant_id)
);

CREATE TABLE work_orders (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT NOT NULL,
  title VARCHAR(180) NOT NULL,
  priority ENUM('low','medium','high') NOT NULL DEFAULT 'medium',
  status ENUM('open','in_progress','closed') NOT NULL DEFAULT 'open',
  assigned_team VARCHAR(120) NOT NULL DEFAULT 'Field Ops',
  notes VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_work_orders_plant FOREIGN KEY (plant_id) REFERENCES plants(id) ON DELETE CASCADE,
  INDEX idx_work_orders_plant (plant_id)
);
