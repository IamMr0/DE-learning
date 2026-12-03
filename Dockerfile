FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY project /app/project
RUN mkdir /work && chown 1000:1000 /work
USER 1000:1000
ENTRYPOINT ["python", "-m", "project", "--work", "/work"]
CMD ["demo"]
