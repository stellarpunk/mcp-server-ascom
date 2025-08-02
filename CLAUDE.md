# CLAUDE.md - ASCOM MCP Server (v0.5.0)

Bridge ASCOM devices to Claude via MCP. **Now with Visual Feedback & Type-Safe SDK!**

## Testing Philosophy: Hardware-First Validation

**IMPORTANT**: We follow IoT imaging device best practices - test with real hardware FIRST, then write tests based on actual behavior. This prevents "uninformed" tests that don't reflect real operations.

## What's New in v0.5.0 (Hardware Validated!)
- 👁️ **Visual Feedback WORKING**: telescope_preview returns base64 JPEG images
- 🎬 **MJPEG Streaming**: Correct URLs at port 7556 (not 5432!)
- ✅ **Movement Verification**: telescope_move_verified confirms physical movement
- 🎯 **Type-Safe SDK**: Fixed response models to handle all data types
- 📍 **Angle Mapping**: 90° = UP (altitude), not East as documented
- 🔄 **Hot-Reload**: Development with invoke dev --hot
- 🧪 **HIL Testing**: Hardware-in-the-Loop validation cycle implemented

## Quick Start

```bash
# Activate venv
source .venv/bin/activate

# Run server
python -m ascom_mcp

# Run tests
pytest tests/unit/ -v         # Unit tests (40+ passing ✅)
pytest tests/integration/ -v  # Integration tests (NEW!)
pytest tests/mcp/ -v          # MCP protocol tests
```

## Claude Code MCP Configuration

```bash
claude mcp add ascom "/path/to/.venv/bin/python" -- "/path/to/launcher.py"
```

`launcher.py` detects transport (stdio for Claude Code, HTTP for manual runs) and enables hot-reload.

## Architecture

Our server is a "USB cable" between MCP and ASCOM:

```
Claude → MCP Protocol → Our Server → HTTP/Alpaca → seestar_alp → Telescope
         (FastMCP 2.0)    (Translation)   (ASCOM)     (Community)   (Hardware)
             ↑                ↓
             └── Event Stream ←── Real-time events from devices (v0.4.0)
```

## FastMCP 2.0 Patterns

### 1. Context Parameter (Required)
```python
@mcp.tool()
async def telescope_goto(ctx: Context, device_id: str, ra: float, dec: float):
    await ctx.info(f"Slewing to RA={ra}, Dec={dec}")  # Direct logging
    # NOT ctx.logger.info() - that's wrong!
```

### 2. ToolError for User-Friendly Errors
```python
raise ToolError(
    "Device not found. Run discovery first.",
    code="device_not_found",
    recoverable=True,
    details={"suggestions": ["Try: discover_ascom_devices"]}
)
```

### 3. Structured Logging
```python
await ctx.debug("tool_called: telescope_goto")
await ctx.info(f"connected: device_id={device_id}")
await ctx.error(f"failed: {str(e)}")
```

## Key Commands (v0.4.0 IoT Patterns)

### Direct Connection (No Discovery Required!)
```python
# Connect instantly with connection string
telescope_connect(device_id="seestar@192.168.1.100:5555")

# Or use pre-configured device
telescope_connect(device_id="telescope_1")

# Discovery only when adding new devices
discover_ascom_devices(timeout=5.0)  # Optional!

# Initialize telescope (CRITICAL for Seestar!)
telescope_custom_action(
    device_id="Telescope_0",
    action="action_start_up_sequence",
    parameters={"lat": 40.745, "lon": -74.0256, "move_arm": True}
)
```

### Visual Feedback Operations (NEW! v0.5.0)
```python
# Get current view as base64 JPEG (WORKING!)
telescope_preview(device_id="telescope_1")
# Returns: {
#   "success": true,
#   "image": "base64_jpeg_data...",
#   "format": "jpeg",
#   "size_bytes": 164079
# }

# See where telescope is pointing with visual feedback
telescope_where_am_i(device_id="telescope_1")
# Returns: position + actual preview image

# Get streaming URLs (all verified endpoints)
telescope_start_streaming(device_id="telescope_1")
# Returns: {
#   "mjpeg_url": "http://localhost:7556/1/vid",
#   "web_ui": "http://localhost:5432/1/live",
#   "sse_events": "http://localhost:7556/1/events",
#   "rtsp_url": "rtsp://localhost:4554/stream"
# }

# Movement with position verification (NEW!)
telescope_move_verified(device_id="telescope_1", angle=90, speed=500, duration=3)
# Returns: {
#   "position_verified": true,
#   "initial_position": {"ra": 16.98, "dec": 29.88},
#   "final_position": {"ra": 17.03, "dec": 33.88},
#   "position_change": {"ra_change": 0.05, "dec_change": 4.0}
# }
```

### Basic Operations (Now with Validation!)
```python
# Safe tracking control - no more Error 207!
telescope_custom_action(device_id="telescope_1",
    action="method_sync", 
    parameters='{"method": "scope_set_track_state", "params": true}')

# Movement with validated parameters
telescope_custom_action(device_id="telescope_1",
    action="method_sync",
    parameters='{"method": "scope_speed_move", "params": {"speed": 300, "angle": 0, "dur_sec": 3}}')
```

### Classic Operations (Still Work)
```python
# Go to coordinates
telescope_goto(device_id="Telescope_0", ra=5.5, dec=-5.0)

# Go to object
telescope_goto_object(device_id="Telescope_0", object_name="M31")

# Get position
telescope_get_position(device_id="Telescope_0")

# Park telescope
telescope_park(device_id="Telescope_0")
```

### Seestar-Specific
```python
# Movement - IMPORTANT: Angle mapping differs from documentation!
# Based on real hardware testing (v0.5.0 HIL validation):
# 0° = North (horizontal pan)
# 90° = UP (altitude increase) / RIGHT (azimuth)
# 180° = South (opposite horizontal pan) 
# 270° = DOWN (altitude decrease) / LEFT (azimuth)
telescope_custom_action(
    device_id="Telescope_0",
    action="method_sync",
    parameters={
        "method": "scope_speed_move",
        "params": {"speed": 400, "angle": 90, "dur_sec": 3}  # Move UP
    }
)

# View modes
telescope_custom_action(
    device_id="Telescope_0", 
    action="method_sync",
    parameters={
        "method": "iscope_start_view",
        "params": {"mode": "scenery"}  # or "star", "moon", "sun"
    }
)
```

### Event Streaming (v0.4.0+)
```python
# Get available event types
get_event_types()
# Returns: {"PiStatus": "System status", "GotoComplete": "Movement completed", ...}

# Get event history
get_event_history(
    device_id="telescope_1",
    count=50,
    event_types=["PiStatus", "GotoComplete"],
    since_timestamp=time.time() - 3600  # Last hour
)

# Read event stream resource
# MCP clients can read: ascom://events/{device_id}/stream
# Returns current event buffer with automatic updates

# Clear event history
clear_event_history(device_id="telescope_1")
```

## Environment Variables (v0.4.0)

```bash
# Pre-configure devices for instant access
export ASCOM_DIRECT_DEVICES="telescope_1:localhost:5555:Seestar S50,telescope_99:localhost:4700:Simulator"

# Known devices (checked if device_id not found)
export ASCOM_KNOWN_DEVICES="localhost:5555:seestar_alp"

# Use simulator
export ASCOM_SIMULATOR_DEVICES="localhost:4700:seestar_simulator"

# Debug logging
export LOG_LEVEL=DEBUG
```

### Removed in v0.4.0:
- ❌ `ASCOM_SKIP_UDP_DISCOVERY` - No longer needed!
- ❌ `ASCOM_PREPOPULATE_KNOWN` - Devices resolved on-demand

## Testing

### Test Philosophy: Hardware-First Validation

We follow IoT device testing best practices:
1. **Execute workflows on real hardware** (User Acceptance Testing)
2. **Document actual behavior and gaps**
3. **Write tests based on real operations**
4. **Optimize MCP tools from findings**

This prevents writing "uninformed" tests that don't match device reality.

### Test Structure
```
tests/
├── unit/              # Core logic tests
│   └── test_seestar_operations.py    # Real device patterns
├── integration/       # Device integration tests
├── workflows/         # Real-world operation sequences
│   ├── seestar_mode_workflows.py     # Mode-specific operations
│   └── terrestrial_viewing_workflow.py # Scenery mode example
├── lifecycle/         # IoT device lifecycle tests
│   └── test_terrestrial_viewing_lifecycle.py
└── mcp/              # Protocol validation
```

### Mode-Specific Workflows

Each Seestar mode has unique operational patterns:
- **Scenery**: Terrestrial viewing, no tracking
- **Star**: Sidereal tracking, long exposures
- **Moon**: Lunar rate, lucky imaging
- **Sun**: ⚠️ REQUIRES SOLAR FILTER, safety critical

### Running Tests
```bash
# Fast unit tests
pytest tests/unit/ -v

# MCP protocol tests  
pytest tests/mcp/ -v

# With coverage
pytest --cov=ascom_mcp
```

## v0.5.0 Key Findings from HIL Testing

### Image Capture
- `save_image` API returns success code but no image data
- Images available via MJPEG stream at `http://host:7556/1/vid`
- Must extract JPEG frames from MJPEG stream
- `get_current_img` returns error 103 (method not found)

### Movement Angles
- Documentation says: 0°=North, 90°=East, 180°=South, 270°=West
- **Reality**: 90°=UP (altitude increase), 270°=DOWN (altitude decrease)
- Horizontal pan still follows N/S convention
- Always verify movement with position check

### Streaming Endpoints
- Port 7556: SSE events, MJPEG video (`/1/vid`)
- Port 5432: Web UI (`/1/live`)
- Port 4554: RTSP stream (when active)
- Port 5555: ASCOM/Alpaca API

### SDK Issues Fixed
- Response model too restrictive (expected int, got dict/str)
- Async context manager implementation error
- Connection check looking for wrong field in response

## Common Issues

### alpyca Import Error
The `alpyca` package installs as module name `alpaca`:
```python
# WRONG:
from alpyca import Camera  # ImportError!

# CORRECT:
from alpaca.camera import Camera
from alpaca.telescope import Telescope
from alpaca.filterwheel import FilterWheel
from alpaca import discovery
```

### "Device not found" (v0.4.0)
Helpful error messages now guide you:
1. Use direct connection: `telescope_connect device_id="seestar@host:port"`
2. Add to ASCOM_DIRECT_DEVICES environment
3. Run discovery (only if needed): `discover_ascom_devices`

### Connection Examples
```python
# Direct connection (no setup)
telescope_connect(device_id="seestar@192.168.1.100:5555")

# Pre-configured
telescope_connect(device_id="telescope_1")  # From ASCOM_DIRECT_DEVICES

# After discovery
discover_ascom_devices()  # Only needed once!
telescope_connect(device_id="telescope_0")
```

### Tests hanging
- MCP tests use mocked discovery - no network calls
- If hanging, check for unmocked network operations

### Context errors
- All tools need Context as first parameter
- Use `await ctx.info()` not `ctx.logger.info()`

## Safety Notes

1. **Always initialize Seestar** with `action_start_up_sequence` after connecting
2. **Solar observation** requires explicit mode change and safety protocols
3. **Park before disconnect** to protect equipment

## Development Workflow

```bash
# 1. Make changes
vim src/ascom_mcp/server_fastmcp.py

# 2. Run tests
pytest tests/unit/ -v        # Fast feedback
pytest tests/mcp/ -v         # Protocol validation

# 3. Test with simulator
export ASCOM_SIMULATOR_DEVICES="localhost:4700:seestar_simulator"
python -m ascom_mcp

# 4. Test with real device
cd ../seestar_alp && python root_app.py  # Terminal 1
python -m ascom_mcp                      # Terminal 2
```

### Hot-Reload Development (NEW!)

```bash
# Standard development (manual restart)
invoke dev

# With hot-reload (auto-restart on file changes)
invoke dev --hot

# Hot-reload with HTTP transport (for Claude Code)
invoke dev --hot --transport=streamable-http

# The dev task automatically:
# - Sets PYTHONPATH correctly
# - Configures ASCOM_DIRECT_DEVICES
# - Watches Python files for changes
# - Restarts on modifications
```

### Version Management

Version is now dynamically read from package metadata:
```python
# In __init__.py - no more manual version updates!
from importlib.metadata import version
__version__ = version("mcp-server-ascom")
```

This ensures version consistency between pyproject.toml and runtime.

## Release Process

```bash
# Update version
python scripts/release.py --version X.Y.Z

# Build and publish
python -m build
twine upload dist/*
```

## Key Files

- `src/ascom_mcp/server_fastmcp.py` - Main server with all tools
- `src/ascom_mcp/tools/` - Tool implementations
  - `events.py` - Event history and management (NEW!)
- `src/ascom_mcp/resources/` - MCP resources (NEW!)
  - `event_stream.py` - Real-time event streaming
- `src/ascom_mcp/devices/` - Device management
  - `device_resolver.py` - Smart device ID resolution
  - `state_persistence.py` - Device memory across sessions
  - `seestar_event_bridge.py` - Seestar event integration (NEW!)
- `tests/conftest.py` - Shared test fixtures
- `docs/MCP_CONFIGURATION_GUIDE.md` - Complete config reference

## Documentation

- `README.md` - User guide
- `docs/development.md` - Developer guide
- `docs/SDK_GUIDE.md` - Python SDK documentation
- `docs/api/` - OpenAPI specification from seestar_alp
- `docs/PRODUCTION_DEPLOYMENT.md` - Deployment guide
- `tests/README.md` - Testing guide
- `tests/mcp/README.md` - MCP patterns for AI