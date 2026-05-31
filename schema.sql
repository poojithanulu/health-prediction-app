CREATE DATABASE IF NOT EXISTS health_predictor;
USE health_predictor;

DROP TABLE IF EXISTS patients;

CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    dob DATE NOT NULL,
    email VARCHAR(100) NOT NULL,
    glucose FLOAT NOT NULL,
    haemoglobin FLOAT NOT NULL,
    cholesterol FLOAT NOT NULL,
    remarks TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
