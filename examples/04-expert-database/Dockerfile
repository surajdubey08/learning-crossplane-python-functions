# syntax=docker/dockerfile:1

# Build stage
FROM python:3.11-slim AS build

# Install hatch
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install hatch

# Set working directory
WORKDIR /function

# Copy project files
COPY pyproject.toml .
COPY function function

# Build wheel
RUN --mount=type=cache,target=/root/.cache/pip \
    hatch build

# Runtime stage
FROM python:3.11-slim

# Install the function from the wheel
WORKDIR /function
COPY --from=build /function/dist/*.whl .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install *.whl && \
    rm *.whl

# Run as non-root user
RUN groupadd -r function && useradd -r -g function function
USER function

# Expose gRPC port
EXPOSE 9443

# Run the function
ENTRYPOINT ["python", "-m", "function"]
CMD ["--insecure"]

