FROM eclipse-temurin:17-jre-jammy

# Standard glibc-based image with JRE 21. 
# Optimized for native drivers like DuckDB.

ENV MB_DB_FILE=/metabase-data/metabase.db
ENV MB_PLUGINS_DIR=/plugins

RUN mkdir -p /app /plugins /metabase-data /database

ADD https://downloads.metabase.com/v0.50.21/metabase.jar /app/metabase.jar

EXPOSE 3000

WORKDIR /app

ENTRYPOINT ["java", "-jar", "/app/metabase.jar"]
