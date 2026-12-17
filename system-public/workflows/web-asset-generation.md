# Web Asset Generation Workflow

**Purpose:** Standardized procedures for generating and deploying web assets
**Scope:** Font files, SVG icons, optimized images, and bulk data imports

## Overview

Operational workflows for common web asset generation tasks encountered during development, based on common web-development learnings.

## Workflow 1: Logo-to-Font Conversion

### When to Use
- Need custom brand logo as font character
- Icon font library creation
- Consistent vector rendering across browsers
- CSS-controllable logo styling (color, size, effects)

### Prerequisites
- Logo in high-resolution format (PNG 300+ DPI or SVG)
- IcoMoon account (free tier sufficient)
- Target font name decided
- Unicode code point allocated (if building icon font)

### Procedure

**Step 1: Prepare Source Asset**
```
1. Open logo in image editor (Photoshop/GIMP)
2. Remove background (transparent PNG)
3. Increase contrast if needed
4. Export at highest resolution
5. Save as: logo-source.png
```

**Step 2: Convert to SVG**
```
Option A: Online (Fast)
1. Navigate to https://convertio.co/png-svg/
2. Upload logo-source.png
3. Download converted SVG
4. Open in text editor to verify clean paths

Option B: Inkscape (Quality)
1. File → Open → logo-source.png
2. Select image
3. Path → Trace Bitmap
4. Mode: Brightness cutoff
5. Threshold: 0.45
6. Click Apply
7. Delete original raster layer
8. Path → Simplify (Ctrl+L)
9. File → Save As → Plain SVG
```

**Step 3: Generate Font**
```
1. Navigate to https://icomoon.io/app
2. Click "Import Icons"
3. Select logo.svg
4. Click imported icon to select
5. Click "Generate Font" (bottom)
6. Set font name: "BrandLogo-Original"
7. Set CSS prefix: "brand-logo"
8. Click "Download"
9. Extract zip to project fonts directory
```

**Step 4: Deploy to Project**
```
1. Copy fonts/ directory to public/fonts/
2. Add @font-face declaration to CSS:

@font-face {
  font-family: 'BrandLogo-Original';
  src: url('/fonts/BrandLogo-Original.woff2') format('woff2'),
       url('/fonts/BrandLogo-Original.woff') format('woff'),
       url('/fonts/BrandLogo-Original.ttf') format('truetype');
  font-weight: normal;
  font-style: normal;
  font-display: swap;
}

3. Use in HTML/React:
<span style="font-family: 'BrandLogo-Original'; font-size: 48px;">B</span>

4. Test in all target browsers
5. Verify WOFF2 loads first (Network tab)
6. Check fallback behavior
```

**Step 5: Commit to Repository**
```bash
git add public/fonts/BrandLogo-Original.*
git add src/styles/fonts.css
git commit -m "feat: add brand logo font"
git push
```

### Validation Checklist
- [ ] Font loads without CORS errors
- [ ] Renders correctly at 16px, 24px, 48px, 96px
- [ ] WOFF2 file loads first (smallest)
- [ ] Fallback font displays if custom font fails
- [ ] No console errors in browser DevTools
- [ ] Logo maintains aspect ratio at all sizes

### Troubleshooting

**Font Not Loading:**
```
1. Check file paths in @font-face
2. Verify MIME types on server:
   .woff2 → application/font-woff2
   .woff  → application/font-woff
   .ttf   → application/x-font-ttf
3. Check CORS headers if fonts on CDN
4. Clear browser cache
```

**Rendering Issues:**
```
1. Verify font-display: swap is set
2. Check for conflicting font-family declarations
3. Validate SVG had clean paths
4. Re-export from IcoMoon with higher precision
```

---

## Workflow 2: Bulk Data Import with Smart Extract

### When to Use
- Importing large datasets (records, items, parts)
- CSV/Excel data migration
- Batch entity creation
- Data synchronization from external systems

### Prerequisites
- Backend API with bulk import endpoint
- Data in structured format (CSV, JSON, Excel)
- Validation schema defined
- Duplicate detection strategy decided

### Procedure

**Step 1: Prepare API Endpoint**
```javascript
// Express.js backend
router.post('/api/v1/items/import', async (req, res) => {
  const { data, options } = req.body;

  const results = {
    success: true,
    imported: 0,
    skipped: 0,
    errors: []
  };

  for (const item of data) {
    try {
      // Check duplicates
      if (options.skipDuplicates) {
        const exists = await Item.findOne({
          name: item.name,
          year: item.year
        });
        if (exists) {
          results.skipped++;
          continue;
        }
      }

      // Validate
      const validated = await validateItem(item);

      // Create
      await Item.create(validated);
      results.imported++;

    } catch (error) {
      results.errors.push({
        item,
        error: error.message
      });
    }
  }

  res.json(results);
});
```

**Step 2: Frontend Smart Extract Button**
```jsx
// React component
const SmartExtractButton = ({ onImportComplete }) => {
  const [importing, setImporting] = useState(false);

  const handleImport = async (file) => {
    setImporting(true);

    try {
      // Parse file (CSV/Excel)
      const data = await parseFile(file);

      // Send to backend
      const response = await fetch('/api/v1/items/import', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          data,
          options: {
            skipDuplicates: true,
            updateExisting: false
          }
        })
      });

      const results = await response.json();

      // Show results
      toast.success(`Imported: ${results.imported}, Skipped: ${results.skipped}`);

      if (results.errors.length > 0) {
        console.error('Import errors:', results.errors);
      }

      onImportComplete(results);

    } catch (error) {
      toast.error(`Import failed: ${error.message}`);
    } finally {
      setImporting(false);
    }
  };

  return (
    <button
      onClick={() => document.getElementById('file-input').click()}
      disabled={importing}
    >
      {importing ? 'Importing...' : 'Smart Extract'}
      <input
        id="file-input"
        type="file"
        accept=".csv,.xlsx,.json"
        style={{ display: 'none' }}
        onChange={(e) => handleImport(e.target.files[0])}
      />
    </button>
  );
};
```

**Step 3: Data Preparation**
```
1. Export data from source system
2. Clean data:
   - Remove empty rows
   - Standardize date formats
   - Normalize text (trim whitespace)
   - Validate required fields
3. Save as CSV with headers:
   name,year,manufacturer,status
   ModelA,2024,maker,active
   ModelB,2023,maker,inactive
```

**Step 4: Execute Import**
```
1. Click "Smart Extract" button
2. Select prepared CSV/Excel file
3. Monitor import progress
4. Review results:
   - Imported count
   - Skipped count (duplicates)
   - Error list (validation failures)
5. Fix errors and re-import failed items
6. Verify data in database
```

**Step 5: Validation**
```sql
-- Check imported count
SELECT COUNT(*) FROM items WHERE created_at > NOW() - INTERVAL 1 hour;

-- Verify data integrity
SELECT name, year, manufacturer
FROM items
WHERE created_at > NOW() - INTERVAL 1 hour
ORDER BY created_at DESC;

-- Check for duplicates
SELECT name, year, COUNT(*)
FROM items
GROUP BY name, year
HAVING COUNT(*) > 1;
```

### Response Format
```json
{
  "success": true,
  "imported": 45,
  "skipped": 3,
  "errors": [
    {
      "item": { "name": "Invalid", "year": 3000 },
      "error": "Year must be between 1900 and 2030"
    }
  ],
  "duration": "2.3s"
}
```

### Error Handling

**Validation Errors:**
```
- Log to results.errors array
- Continue processing remaining items
- Don't fail entire import
- Return detailed error messages
```

**Database Errors:**
```
- Wrap in try-catch per item
- Rollback transaction if critical
- Log error with context (item data)
- Notify user of failure count
```

**File Format Errors:**
```
- Validate headers before processing
- Check data types match expected
- Handle encoding issues (UTF-8)
- Reject file early if invalid format
```

---

## Workflow 3: Backend Restart After Routing Changes

### When to Use
- Changed API routes or endpoints
- Modified middleware configuration
- Updated environment variables
- Applied database migrations
- Fixed URL routing bugs (like route mismatches)

### Prerequisites
- Changes committed to version control
- Database migrations applied (if needed)
- Environment variables updated
- No active user sessions (if possible)

### Procedure

**Step 1: Pre-Restart Checks**
```bash
# Verify no syntax errors
npm run lint
# or
dotnet build

# Run tests
npm test
# or
dotnet test

# Check environment
cat .env | grep -v "^#" | grep "="
```

**Step 2: Graceful Restart (Node.js)**
```bash
# Using PM2
pm2 restart api-server --wait-ready

# Or manual with process manager
pkill -SIGTERM -f "node.*server.js"
sleep 2
npm start

# Verify restart
ps aux | grep node
```

**Step 3: Graceful Restart (ASP.NET Core)**
```bash
# Stop service
dotnet kill <PID>
# or
Ctrl+C in terminal

# Clean build
dotnet clean
dotnet build

# Restart
dotnet run
# or in Production
systemctl restart myapp.service
```

**Step 4: Health Check**
```bash
# Wait for service to be ready
MAX_RETRIES=10
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
  if curl -s http://localhost:3000/health > /dev/null; then
    echo "Service healthy"
    break
  fi
  RETRY_COUNT=$((RETRY_COUNT + 1))
  sleep 2
done
```

**Step 5: Smoke Test Critical Endpoints**
```bash
# Test items routes (example)
curl http://localhost:3000/api/v1/items
curl http://localhost:3000/api/v1/items/1
curl -X POST http://localhost:3000/api/v1/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","year":2024}'

# Verify responses
```

**Step 6: Monitor Logs**
```bash
# Tail logs for errors
tail -f logs/server.log

# Or PM2 logs
pm2 logs api-server

# Check for:
# - Startup errors
# - Database connection issues
# - Port conflicts
# - Middleware errors
```

### Validation Checklist
- [ ] Service started without errors
- [ ] All routes respond correctly
- [ ] Database connections established
- [ ] Authentication middleware working
- [ ] CORS configured correctly
- [ ] No port conflicts
- [ ] Logs show successful startup

### Common Issues

**Port Already in Use:**
```bash
# Find process
lsof -i :3000  # Unix/Mac
netstat -ano | findstr :3000  # Windows

# Kill process
kill -9 <PID>
```

**Environment Variables Not Loading:**
```bash
# Verify .env exists
ls -la .env

# Load explicitly
node -r dotenv/config server.js
```

**Database Connection Failed:**
```bash
# Check database is running
systemctl status postgresql

# Test connection
psql -h localhost -U user -d dbname

# Restart database if needed
systemctl restart postgresql
```

---

## Integration with Project Management

### ClickUp Task Updates

After completing asset generation workflow:
```
1. Update task status to "Testing"
2. Add comment with:
   - Generated file locations
   - Deployment steps completed
   - Validation results
3. Attach screenshots if UI changes
4. Move to "Ready for Review"
```

### Documentation Updates

After workflow execution:
```
1. Update project README with new assets
2. Add to CHANGELOG.md
3. Update API documentation if routes changed
4. Document any new dependencies
5. Update deployment guide if process changed
```

### Knowledge Capture

After each workflow execution:
```
1. Note any issues encountered
2. Document solutions/workarounds
3. Update this workflow if improvements found
4. Share learnings in team standup
5. Add patterns to your knowledge base
```

---

## References

**External Resources:**
- IcoMoon App: https://icomoon.io/app
- Convertio SVG Converter: https://convertio.co/png-svg/
- PM2 Documentation: https://pm2.keymetrics.io/docs/usage/quick-start/
- Express.js Routing: https://expressjs.com/en/guide/routing.html

---
**Created:** 2026-05-18
**Last Updated:** 2026-05-18
**Status:** reference workflow

**Maintenance:**
- Review quarterly for updates
- Update after significant project milestones
- Incorporate team feedback
- Keep external tool links current
