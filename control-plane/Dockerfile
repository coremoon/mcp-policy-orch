# Build stage
FROM rust:1.82-alpine AS builder

WORKDIR /build

# Install dependencies
RUN apk add --no-cache \
    musl-dev \
    pkgconfig \
    openssl-dev \
    sqlite-dev

# Copy Cargo files
COPY control-plane/Cargo.toml .
COPY control-plane/Cargo.lock* .
COPY control-plane/src ./src
COPY control-plane/policies ./policies

# Build the application
RUN cargo build --release

# Runtime stage
FROM alpine:latest

RUN apk add --no-cache \
    ca-certificates \
    sqlite \
    curl

WORKDIR /app

# Copy compiled binary from builder
COPY --from=builder /build/target/release/mcp-orchestrator .
COPY control-plane/policies ./policies

# Create audit data directory
RUN mkdir -p /app/audit_data

# Health check
HEALTHCHECK --interval=10s --timeout=5s --retries=5 \
    CMD curl -f http://localhost:3000/health || exit 1

# Expose port
EXPOSE 3000

# Set environment variables
ENV RUST_LOG=mcp_orchestrator=info,tower_http=debug
ENV DATABASE_URL=sqlite:///app/audit_data/audit.db

# Run the application
CMD ["./mcp-orchestrator"]
