CREATE DATABASE IF NOT EXISTS motorcycle_db;
USE motorcycle_db;

CREATE TABLE IF NOT EXISTS motorcycles (
    bike_id INT AUTO_INCREMENT PRIMARY KEY,
    brand VARCHAR(50) NOT NULL,
    model_name VARCHAR(80) NOT NULL,
    engine_cc INT NOT NULL,
    horsepower_bhp DECIMAL(6,2) NOT NULL,
    torque_nm DECIMAL(6,2) NOT NULL,
    top_speed_kmph INT NOT NULL,
    zero_to_hundred_sec DECIMAL(4,2) NOT NULL,
    mileage_kmpl DECIMAL(5,2) NOT NULL
);

-- Initial sample records
INSERT INTO motorcycles 
(brand, model_name, engine_cc, horsepower_bhp, torque_nm, top_speed_kmph, zero_to_hundred_sec, mileage_kmpl)
VALUES
('Royal Enfield', 'Continental GT 650', 648, 47.00, 52.30, 169, 6.50, 25.00),
('KTM', 'RC 390', 373, 43.50, 37.00, 179, 5.40, 28.00),
('Yamaha', 'YZF R15 V4', 155, 18.40, 14.20, 140, 10.50, 45.00),
('Kawasaki', 'Ninja ZX-10R', 998, 203.00, 114.90, 299, 2.90, 12.00);
