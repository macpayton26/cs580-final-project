SET @start = NOW(6);

SELECT R1.A1, R1.A2, R2.A3, R3.A4, R4.A5
FROM R1
JOIN R2 ON R1.A2 = R2.A2
JOIN R3 ON R2.A3 = R3.A3
JOIN R4 ON R3.A4 = R4.A4;

SET @end = NOW(6);

SELECT @start AS start_time, @end AS end_time,
       TIMESTAMPDIFF(MICROSECOND, @start, @end) / 1e6 AS elapsed_sec;