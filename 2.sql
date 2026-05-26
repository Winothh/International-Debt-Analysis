USE debt_analysis;


DELETE FROM allcountry
WHERE series_code IN (
    'DT.DOD.DIMF.US.CD',
    'DT.INT.DIMF.US.CD',
    'DT.INT.DSDR.CD'
);


ALTER TABLE allcountry
    ADD CONSTRAINT fk_allcountry_series
        FOREIGN KEY (series_code)
        REFERENCES seriesmeta(series_code);


SELECT
    TABLE_NAME,
    CONSTRAINT_NAME,
    CONSTRAINT_TYPE
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = 'debt_analysis'
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;


-- ============================================================

USE debt_analysis;


ALTER TABLE countryseries
    MODIFY COLUMN `Country Code` VARCHAR(150) NOT NULL,
    MODIFY COLUMN `Series Code`  VARCHAR(150) NOT NULL;

ALTER TABLE countryseries
    ADD PRIMARY KEY (`Country Code`, `Series Code`);


ALTER TABLE footnote
    MODIFY COLUMN `Country Code` VARCHAR(150) NOT NULL,
    MODIFY COLUMN `Series Code`  VARCHAR(150) NOT NULL,
    MODIFY COLUMN `Time Code`    VARCHAR(20)  NOT NULL;

ALTER TABLE footnote
    ADD PRIMARY KEY (`Country Code`, `Series Code`, `Time Code`);


SELECT
    TABLE_NAME,
    CONSTRAINT_NAME,
    CONSTRAINT_TYPE
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = 'debt_analysis'
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;



