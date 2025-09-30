#!/bin/bash

# Analytics API Testing Script
# Tests all 8 analytics endpoints with different parameters

echo "========================================"
echo "Analytics API Endpoints Testing"
echo "========================================"
echo ""

BASE_URL="http://localhost:8001/api/analytics"

echo "1. Testing Overview Metrics (30 days)..."
curl -s "$BASE_URL/overview?days=30" | python -m json.tool > /tmp/analytics_overview.json
echo "✓ Response saved to /tmp/analytics_overview.json"
echo ""

echo "2. Testing Feedback Summary (30 days)..."
curl -s "$BASE_URL/feedback-summary?days=30" | python -m json.tool > /tmp/analytics_feedback.json
echo "✓ Response saved to /tmp/analytics_feedback.json"
echo ""

echo "3. Testing Query Patterns (30 days, limit 50)..."
curl -s "$BASE_URL/query-patterns?days=30&limit=50" | python -m json.tool > /tmp/analytics_patterns.json
echo "✓ Response saved to /tmp/analytics_patterns.json"
echo ""

echo "4. Testing Low-Rated Queries (threshold 3, 30 days, limit 20)..."
curl -s "$BASE_URL/low-rated-queries?threshold=3&days=30&limit=20" | python -m json.tool > /tmp/analytics_low_rated.json
echo "✓ Response saved to /tmp/analytics_low_rated.json"
echo ""

echo "5. Testing Escalation Trends (30 days)..."
curl -s "$BASE_URL/escalation-trends?days=30" | python -m json.tool > /tmp/analytics_escalation.json
echo "✓ Response saved to /tmp/analytics_escalation.json"
echo ""

echo "6. Testing District-Wise Analytics (30 days)..."
curl -s "$BASE_URL/district-wise?days=30" | python -m json.tool > /tmp/analytics_district.json
echo "✓ Response saved to /tmp/analytics_district.json"
echo ""

echo "7. Testing Crop-Wise Analytics (30 days)..."
curl -s "$BASE_URL/crop-wise?days=30" | python -m json.tool > /tmp/analytics_crop.json
echo "✓ Response saved to /tmp/analytics_crop.json"
echo ""

echo "8. Testing Common Queries (30 days, limit 20)..."
curl -s "$BASE_URL/common-queries?days=30&limit=20" | python -m json.tool > /tmp/analytics_common.json
echo "✓ Response saved to /tmp/analytics_common.json"
echo ""

echo "9. Testing Daily Calculation Trigger..."
curl -s -X POST "$BASE_URL/calculate-daily" | python -m json.tool > /tmp/analytics_daily_calc.json
echo "✓ Response saved to /tmp/analytics_daily_calc.json"
echo ""

echo "10. Testing Cache Clear..."
curl -s -X DELETE "$BASE_URL/cache/clear" | python -m json.tool > /tmp/analytics_cache_clear.json
echo "✓ Response saved to /tmp/analytics_cache_clear.json"
echo ""

echo "========================================"
echo "All Tests Complete!"
echo "========================================"
echo ""
echo "Summary of Results:"
echo "-------------------"

for file in /tmp/analytics_*.json; do
    filename=$(basename "$file")
    if grep -q "error" "$file" 2>/dev/null; then
        echo "❌ $filename - Error found"
    else
        echo "✅ $filename - Success"
    fi
done

echo ""
echo "Check /tmp/analytics_*.json files for detailed responses"
