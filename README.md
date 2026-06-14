# titanoboa

Titanoboa is an experimental Python framework. It currently features a robust and extensible logging suite containing two main components: `BoaLogs` for general application logging, and `AuditLogger` for strict compliance and audit trails.

## General Logging (`BoaLogs`)

`BoaLogs` is a lightweight logging helper focused on colorful, readable, and flexible logs. It supports positional data, named context fields, custom themes, JSON output, level filtering, and bound contexts.

### Basic Usage

```python
from titanoboa.boalogs import BoaLogs

# Initialize with pretty console output
logs = BoaLogs(level="debug", style="pretty")

logs.info("server started", {"port": 8080}, env="dev")
logs.warning("cache is almost full", usage=0.91)
logs.error("request failed", path="/api/users", status=500)
```

`BoaLogs` supports positional data, named context fields, custom themes,
JSON output, level filtering, and bound context.
