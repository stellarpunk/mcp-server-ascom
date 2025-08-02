# Known Issues - v0.5.0

## ConnectedDevice Attribute Errors

### Issue
Several MCP tools fail with attribute errors:
- `telescope_preview`: `'ConnectedDevice' object has no attribute 'host'`
- `telescope_custom_action`: `'ConnectedDevice' object has no attribute 'device'`

### Root Cause
The ConnectedDevice class structure doesn't match what the tools expect. The device info is nested differently than anticipated.

### Workaround
Use direct HTTP calls via curl or the simulator for affected operations.

### Fix for v0.6.0
Need to review and fix the ConnectedDevice class structure in `devices/manager.py`.

## Altitude/Azimuth Always Return 0

### Issue
`telescope_get_position` always shows altitude: 0, azimuth: 0

### Root Cause
Seestar tracks in RA/Dec coordinates and doesn't provide alt/az through ASCOM interface.

### Impact
Cannot determine telescope's physical orientation relative to horizon.

### Potential Solutions
- Calculate alt/az from RA/Dec using observer location
- Use Seestar-specific methods if available
- Document this limitation

## Parking Uses Seestar-Specific Method

### Issue
Standard ASCOM `telescope_park` fails with "Telescope cannot park"

### Solution
Use `telescope_custom_action` with `method: "pi_shutdown"` instead

### Documentation
Added to CLAUDE.md for reference

## No Skyline Demo Images

### Issue
Couldn't capture Manhattan skyline - telescope was indoors pointing at wall/ceiling

### Impact
Visual feedback works but demo images are just brown surfaces

### Next Session
Plan outdoor or window-facing session for proper demo images