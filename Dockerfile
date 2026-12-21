FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home portal
COPY --chown=portal:portal . .
RUN mkdir /catalogo && chown portal:portal /catalogo
ENV CATALOGO_DB=/catalogo/catalogo.sqlite3
USER portal
EXPOSE 8000
CMD ["gunicorn","--bind","0.0.0.0:8000","--workers","1","app:criar_app()"]
