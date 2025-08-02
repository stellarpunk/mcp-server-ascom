# v0.5.0 Release Checklist

## ✅ Pre-Release Validation

### Visual Feedback System Working
- [x] Fixed telescope_preview to use FastMCP Image class
- [x] MJPEG stream extraction verified (port 7556)
- [x] Successfully captured telescope images
- [x] Can SEE what telescope sees (closed HIL feedback loop)

### Hardware Testing Complete
- [x] Tested with real Seestar S50
- [x] Movement commands working
- [x] Mode switching (star → scenery) verified
- [x] Image capture in different modes

### Code Quality
- [x] All unit tests passing (40+)
- [x] Fixed Context.info() logging issues
- [x] Updated to use FastMCP Image helper
- [x] Documentation updated (CLAUDE.md, README.md)

## 📦 Release Steps

### 1. Build Package (COMPLETE)
```bash
.venv/bin/python -m build
```
- Created: dist/mcp_server_ascom-0.5.0-py3-none-any.whl
- Created: dist/mcp_server_ascom-0.5.0.tar.gz

### 2. Publish to PyPI
```bash
# Set PyPI token
export TWINE_USERNAME=__token__
export TWINE_PASSWORD=<your-pypi-token>

# Upload
.venv/bin/twine upload dist/*
```

### 3. Create GitHub Release
1. Commit all changes:
   ```bash
   git add -A
   git commit -m "feat: v0.5.0 - Visual feedback with FastMCP Image class"
   ```

2. Tag release:
   ```bash
   git tag v0.5.0
   git push origin main
   git push origin v0.5.0
   ```

3. Create release on GitHub:
   - Use RELEASE_NOTES_v0.5.0.md content
   - Attach wheel and source distributions
   - Include sample telescope images

## 🐛 Known Issues for v0.6.0
- ConnectedDevice attribute errors in some MCP tools
- SSE event timeout needs investigation
- Need to point telescope at actual skyline for demo images

## 🎉 Key Achievements
- Visual feedback loop closed!
- Type-safe SDK with all data types supported
- Hardware-validated angle mapping documented
- MJPEG streaming endpoints verified