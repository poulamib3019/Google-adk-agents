FROM python:3.12-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM gcr.io/distroless/python3-debian12
WORKDIR /app
COPY --from=build /install /usr/local
COPY . .
ENV PORT=8080
CMD ["-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
