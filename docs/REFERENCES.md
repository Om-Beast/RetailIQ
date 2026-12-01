# Technical references

Business data is entirely synthetic. The following primary documentation was consulted for implementation and native-tool assembly; it is not a source of retail sales or company findings.

- [Vite getting started](https://vite.dev/guide/): frontend build workflow and Node compatibility. Package versions are pinned in package.json and package-lock.json.
- [FastAPI query validation](https://fastapi.tiangolo.com/tutorial/query-params-str-validations/): validated request inputs and generated OpenAPI contracts.
- [PostgreSQL tutorial](https://www.postgresql.org/docs/16/tutorial.html): database concepts, constraints and transactions.
- [PGlite API](https://pglite.dev/docs/api): actual PostgreSQL-in-WebAssembly execution and COPY import using /dev/blob.
- [Microsoft Power BI star-schema guidance](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema): model grain and dimension/fact relationship design.
- [Microsoft date-table guidance](https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables): contiguous date columns and time-intelligence setup.
- [Microsoft DAX time-intelligence functions](https://learn.microsoft.com/en-us/dax/time-intelligence-functions-dax): DATEADD and SAMEPERIODLASTYEAR.
- [Microsoft DIVIDE guidance](https://learn.microsoft.com/en-us/power-bi/guidance/dax-divide-function-operator): missing/zero denominator behaviour.

Native Power BI and Excel feature behaviour was not inferred from these documents as a substitute for actual execution. The delivery checklist distinguishes generated assets from manual Desktop assembly.
