FROM apache/superset:6.1.0

USER root
COPY docker/requirements-local.txt /tmp/requirements-local.txt
# mysqlclient (MySQLdb) has no wheels, so it is compiled here. The build tools and
# headers are removed afterwards; libmariadb3 is what it needs at run time.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential default-libmysqlclient-dev pkg-config \
    && uv pip install --python /app/.venv/bin/python --no-cache -r /tmp/requirements-local.txt \
    && apt-get purge -y build-essential default-libmysqlclient-dev pkg-config \
    && apt-get autoremove -y \
    && apt-get install -y --no-install-recommends libmariadb3 \
    && rm -rf /var/lib/apt/lists/* /tmp/requirements-local.txt
USER superset
