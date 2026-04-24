INSERT OR IGNORE INTO blood_inventory (blood_group, units_available, last_updated) VALUES
('A+', 22, '2026-04-10'),
('A-', 8, '2026-04-10'),
('B+', 18, '2026-04-10'),
('B-', 6, '2026-04-10'),
('AB+', 10, '2026-04-10'),
('AB-', 4, '2026-04-10'),
('O+', 30, '2026-04-10'),
('O-', 7, '2026-04-10');

INSERT INTO donors (full_name, age, gender, blood_group, phone, email, city, donation_date) VALUES
('Ayesha Khan', 25, 'Female', 'A+', '03001234567', 'ayesha.khan@example.com', 'Lahore', '2026-03-12'),
('Bilal Ahmed', 29, 'Male', 'O+', '03017654321', 'bilal.ahmed@example.com', 'Rawalpindi', '2026-03-20'),
('Fatima Noor', 31, 'Female', 'B-', '03025553333', 'fatima.noor@example.com', 'Faisalabad', '2026-02-25'),
('Hassan Raza', 34, 'Male', 'AB+', '03034445555', 'hassan.raza@example.com', 'Multan', '2026-03-28'),
('Imran Ali', 27, 'Male', 'O-', '03046667777', 'imran.ali@example.com', 'Karachi', '2026-04-01'),
('Mariam Tariq', 23, 'Female', 'A-', '03058889999', 'mariam.tariq@example.com', 'Islamabad', '2026-03-30'),
('Nida Aslam', 30, 'Female', 'B+', '03061112222', 'nida.aslam@example.com', 'Sialkot', '2026-03-18'),
('Usman Javed', 36, 'Male', 'AB-', '03073334444', 'usman.javed@example.com', 'Peshawar', '2026-02-14');

INSERT INTO blood_requests (patient_name, hospital_name, blood_group, units_requested, contact_number, status, request_date) VALUES
('Muhammad Zain', 'PU Medical Center', 'O+', 2, '03110001111', 'Pending', '2026-04-12'),
('Sara Iqbal', 'Jinnah Hospital', 'A-', 1, '03112223333', 'Approved', '2026-04-11'),
('Ali Haider', 'Mayo Hospital', 'B+', 3, '03114445555', 'Rejected', '2026-04-09'),
('Hina Rehman', 'Services Hospital', 'AB+', 2, '03116667777', 'Pending', '2026-04-13');
