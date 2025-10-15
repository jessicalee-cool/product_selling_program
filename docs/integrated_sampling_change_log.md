# INTEGRATED API Sampling Changes Summary
# Date: 2025-08-02

## Changes Made:
1. Selective sampling increase:
   - blog: 20 → 50 items
   - shopping: 20 → 50 items  
   - news: 20 → 50 items
   - web: 20 → 50 items
   - Others remain at 20 items (datalab, trend, category, shopping_insight)

2. Total limit increase:
   - Maximum items: 100 → 240

## Expected Impact:
- Better representation of main content sources
- File size increase: ~0.2MB → ~0.5MB (still manageable)
- More data for AI analysis while keeping efficiency

## Backup:
- naver_integrated_api.py.backup_20250802_sampling_increase

## Code Changes:
- Added large_sample_sources list
- Dynamic sample_size based on source type
- Increased total items limit to 240
