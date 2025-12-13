#!/bin/bash

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

TESTS_PASSED=0
TESTS_FAILED=0
TESTS_TOTAL=0

print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

assert_status() {
    local status=$1
    local expected=$2
    local test_name=$3
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
    if [ "$status" = "$expected" ]; then
        echo -e "${GREEN}✅ PASS${NC}: $test_name (HTTP $status)"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}❌ FAIL${NC}: $test_name (Expected $expected, got $status)"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
}

assert_contains() {
    local response=$1
    local search_string=$2
    local test_name=$3
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
    if echo "$response" | grep -q "$search_string"; then
        echo -e "${GREEN}✅ PASS${NC}: $test_name"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}❌ FAIL${NC}: $test_name"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
}

print_header "TEST 1: INFRASTRUCTURE HEALTH"

echo "Testing Control Plane..."
RESPONSE=$(curl -s -w "%{http_code}" http://localhost:3000/health)
HTTP_STATUS="${RESPONSE: -3}"
BODY="${RESPONSE%???}"
assert_status "$HTTP_STATUS" "200" "Control Plane /health endpoint"
assert_contains "$BODY" "healthy" "Control Plane is healthy"

echo ""
echo "Testing OPA on port 8181..."
if nc -z localhost 8181 2>/dev/null; then
    echo -e "${GREEN}✅ PASS${NC}: OPA is running on port 8181"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${RED}❌ FAIL${NC}: OPA not on port 8181"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
TESTS_TOTAL=$((TESTS_TOTAL + 1))

echo ""
echo "Testing Redis..."
if docker exec mcp-redis redis-cli ping 2>/dev/null | grep -q "PONG"; then
    echo -e "${GREEN}✅ PASS${NC}: Redis is running"
    TESTS_PASSED=$((TESTS_PASSED + 1))
else
    echo -e "${RED}❌ FAIL${NC}: Redis not responding"
    TESTS_FAILED=$((TESTS_FAILED + 1))
fi
TESTS_TOTAL=$((TESTS_TOTAL + 1))

echo ""
echo "Testing Prometheus..."
RESPONSE=$(curl -s -w "%{http_code}" http://localhost:9090/-/healthy)
HTTP_STATUS="${RESPONSE: -3}"
assert_status "$HTTP_STATUS" "200" "Prometheus /healthy"

print_header "TEST 2: TEXT ANALYSIS - MAIN FEATURE"

echo "Test 2.1: Low Risk (Email)"
RESPONSE=$(curl -s -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Contact info@example.com"}')
assert_contains "$RESPONSE" "LOW_RISK" "Email → LOW_RISK"
assert_contains "$RESPONSE" "pii_detected" "PII detection works"

echo ""
echo "Test 2.2: Medium Risk"
RESPONSE=$(curl -s -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "John Smith john@company.com"}')
assert_contains "$RESPONSE" "risk_score" "Risk score calculated"

echo ""
echo "Test 2.3: High Risk (Multiple PII)"
RESPONSE=$(curl -s -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Max Mueller max@example.de DE12345678 123-45-6789"}')
assert_contains "$RESPONSE" "HIGH_RISK" "Multiple PII → HIGH_RISK"

print_header "TEST 3: ERROR HANDLING"

echo "Test 3.1: Invalid JSON"
RESPONSE=$(curl -s -w "%{http_code}" -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d 'invalid json')
HTTP_STATUS="${RESPONSE: -3}"
assert_status "$HTTP_STATUS" "400" "Invalid JSON → 400"

echo ""
echo "Test 3.2: Missing field"
RESPONSE=$(curl -s -w "%{http_code}" -X POST http://localhost:3000/analyze \
  -H "Content-Type: application/json" \
  -d '{}')
HTTP_STATUS="${RESPONSE: -3}"
assert_status "$HTTP_STATUS" "400" "Missing field → 400"

echo ""
echo "Test 3.3: Non-existent endpoint"
RESPONSE=$(curl -s -w "%{http_code}" http://localhost:3000/nonexistent)
HTTP_STATUS="${RESPONSE: -3}"
assert_status "$HTTP_STATUS" "404" "Non-existent → 404"

print_header "TEST SUMMARY"

PASS_RATE=$(( (TESTS_PASSED * 100) / TESTS_TOTAL ))

echo "Tests Passed:  ${GREEN}$TESTS_PASSED${NC}"
echo "Tests Failed:  ${RED}$TESTS_FAILED${NC}"
echo "Tests Total:   $TESTS_TOTAL"
echo "Pass Rate:     $PASS_RATE%"

if [ $TESTS_FAILED -eq 0 ]; then
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}✅ ALL TESTS PASSED!${NC}"
    echo -e "${GREEN}========================================${NC}"
    exit 0
else
    echo ""
    echo -e "${RED}========================================${NC}"
    echo -e "${RED}❌ $TESTS_FAILED TESTS FAILED${NC}"
    echo -e "${RED}========================================${NC}"
    exit 1
fi
