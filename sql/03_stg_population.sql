-- Mid-2024 population by area, from ONS sheet MYE4 (exported to CSV by src/build.py).
CREATE OR REPLACE TABLE stg_population AS
SELECT Code AS ons_code, Name AS area_name, Geography AS geography,
       TRY_CAST("Mid-2024" AS DOUBLE) AS population_2024
FROM read_csv('data/raw/pop_mye4.csv', all_varchar = true)
WHERE Code IS NOT NULL;
