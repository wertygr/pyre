<details> <summary> load </summary>

plugins are loaded in sys.modules
</details>

> [!WARNING]
> there is no sandbox

<details> <summary> open file and import in plugin </summary>
Plugins open files and import modules relative to the project root

import: \
wrong
```python
import test
```
correct
```python
import plugins.test as test
```
</details>

<details> <summary> error in plugin </summary>

```python
from plugins.plugin_tools.plugin_types import (PluginData, PluginApi, CommandContext)

def main(api: PluginApi, command_context: CommandContext, plugin_space: dict) -> None:
    bad_var = 0 / 0
```

```pycon
>>> _bad_plugin_
Traceback (most recent call last):
  File ".../pyre_plug_load.py", line 45, in load_plugin
    module.main (api=api if plugin_settings.get("api", False) else {}, command_context={
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "argv": data.argv,
        ^^^^^^^^^^^^^^^^^^
        "argc": data.argc,
        ^^^^^^^^^^^^^^^^^^
        "postfix": data.postfix
        ^^^^^^^^^^^^^^^^^^^^^^^
    }, plugin_space=data.plugin_space)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File ".../plugins/test.py", line 4, in main
    bad_var = 0 / 0
              ~~^~~
ZeroDivisionError: division by zero

>>>
```

</details>

<details> <summary> hook recursion </summary>
If the plugin crashes, its traceback is output via "post"; however, if the plugin was subscribed to any of {"post", "pft", "__any__"}, 
then "post" is called with the flag `use_hook = False` to avoid recursion.

If a plugin triggers a hook (via ["hooks_dispatch"](api/api_object/hook_dispatch.md)) that it is itself subscribed to, this leads to recursion.
<details> <summary> example </summary>

```python
from plugins.plugin_tools.plugin_types import (PluginData, PluginApi, CommandContext)

def hook_run(api: PluginApi, hook: str, hook_parameter: dict, plugin_space: dict):
    hooks_dispatch = api["hook_dispatch"]
    data = api["data"]
    hooks_dispatch(data, "bad_hook", {})

def main(api: PluginApi, command_context: CommandContext, plugin_space: dict):
    hooks_dispatch = api["hook_dispatch"]
    data = api["data"]
    hooks_dispatch(data, "bad_hook", {})
```

```json
{
    "plugin": {
        "_bad_plug_": {
            "file": "bad_plug.py",
            "cache": true,
            "api": true,
            "hooks": ["bad_hook"]
        }
    }
}
```
```pycon
>>> _bad_plug_
Traceback (most recent call last):
  File ".../pyre_plug_load.py", line 92, in hooks_dispatch
    module = _plugin_cache_load(i, plugin_settings, data)
  File ".../pyre_plug_load.py", line 38, in _plugin_cache_load
    script_dir = os.path.dirname(os.path.abspath(__file__))
                                 ~~~~~~~~~~~~~~~^^^^^^^^^^
RecursionError: maximum recursion depth exceeded

>>>
```
</details>
</details>

<details> <summary> unload plugin </summary>
unload from:

- the [destructor](plugin_destructor.md) is called
- sys.modules

</details> 