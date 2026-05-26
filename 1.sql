
USE debt_analysis;



DELETE FROM allcountry
WHERE country_name = 'Data from database: International Debt Statistics'
   OR country_name = 'Europe & Central Asia (excluding high income)'
   OR country_name = 'Last Updated: 12/03/2025';



UPDATE allcountry SET country_code          = TRIM(country_code);
UPDATE allcountry SET counterpart_area_code = TRIM(counterpart_area_code);
UPDATE allcountry SET series_code           = TRIM(series_code);
UPDATE allcountry SET country_name          = TRIM(country_name);
UPDATE allcountry SET series_name           = TRIM(series_name);



UPDATE countrymeta SET country_code = TRIM(country_code);
UPDATE seriesmeta  SET series_code  = TRIM(series_code);



ALTER TABLE allcountry
    MODIFY COLUMN id BIGINT NOT NULL;

ALTER TABLE allcountry
    DROP PRIMARY KEY;

ALTER TABLE allcountry
    DROP COLUMN id;



ALTER TABLE allcountry
    ADD PRIMARY KEY (
        country_code,
        counterpart_area_code,
        series_code,
        year
    );



ALTER TABLE allcountry
    ADD CONSTRAINT fk_allcountry_country
        FOREIGN KEY (country_code)
        REFERENCES countrymeta(country_code);

ALTER TABLE allcountry
    ADD CONSTRAINT fk_allcountry_series
        FOREIGN KEY (series_code)
        REFERENCES seriesmeta(series_code);



ALTER TABLE countryseries
    ADD PRIMARY KEY (`Country Code`, `Series Code`);



ALTER TABLE footnote
    ADD PRIMARY KEY (`Country Code`, `Series Code`, `Time Code`);



SELECT
    TABLE_NAME,
    CONSTRAINT_NAME,
    CONSTRAINT_TYPE
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = 'debt_analysis'
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;


