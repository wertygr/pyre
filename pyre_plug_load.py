import importlib.util
import os
import sys
from types import ModuleType
from typing import Any, Callable

from plugins.plugin_tools.lib.base import PluginExit, base_destructor

from pyre_async import async_del
from core.core import (
    Data,
    post,
)

def _plugin_load(plugin: str, f_locate: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(plugin, f_locate)
    if spec is None or spec.loader is None:
        raise ImportError(f"[_plugin_load]: {plugin} not found(f_locat: {f_locate})")
    module = importlib.util.module_from_spec(spec)
    sys.modules[plugin] = module
    spec.loader.exec_module(module)
    return module

def _destructor_call(module: ModuleType|None, data: Data) -> None:
    if module is None:
        return
    if isinstance(getattr(module, "destructor", None), Callable):
        try:
            module.destructor(plugin_space=data.plugin_space)
        except PluginExit:
            ...
        except Exception as e:
            post(e, data)
    else:
        base_destructor(getattr(module, "__package__", None))

def _plugin_cache_load(plugin: str, plugin_settings: dict, data: Data) -> ModuleType:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if plugin_settings.get("cache", False) and plugin in sys.modules:
        module = sys.modules[plugin]
    else:
        _destructor_call(sys.modules.pop(plugin, None), data)
        file_name = plugin_settings.get("file", None)
        module = _plugin_load(plugin, f"{script_dir}/plugins/{file_name}")
    return module

def load_module(data: Data, plugin_name: str):
    plugin_settings = data.settings["plugin"].get(plugin_name, {})
    module = _plugin_cache_load(plugin_name, plugin_settings, data)
    data.plugin_list.add(plugin_name)
    return module

def load_plugin(data: Data, plugin_name: str) -> None:
    plugin_settings = data.settings["plugin"].get(plugin_name, {})
    try:
        module = load_module(data, plugin_name)
        module.main(api=data.api if plugin_settings.get("api", False) else {}, command_context={
            "argv": data.argv,
            "argc": data.argc,
            "postfix": data.postfix
        }, plugin_space=data.plugin_space)
    except PluginExit:
        ...
    except Exception as e:
        post(e, data)

def unload_plugin(plugin_name: str, data: Data) -> None:
    async_del(data, plugin_name)
    in_sys = plugin_name in sys.modules
    in_repl = plugin_name in data.repl_mode

    if not in_sys and not in_repl:
        e = f"[unload_plugin] plugin {plugin_name} not found anywhere"
        post(e, data)
        return
    if in_repl:
        data.repl_mode.pop(plugin_name, None)
    if in_sys:
        _destructor_call(sys.modules.pop(plugin_name, None), data)
    data.plugin_list.discard(plugin_name)

def hooks_dispatch(data: Data, hook_name: str, hook_parameter: dict) -> list[Any]:
    api = data.api
    name_space = data.repl_mode
    result = []
    for i in data.settings["plugin"]:
        plugin_settings = data.settings["plugin"][i]
        hooks = plugin_settings.get("hooks", [])
        if (not hook_name in hooks) and (not "__any__" in hooks):
            continue
        try:
            module = _plugin_cache_load(i, plugin_settings, data)
            name_space[i] = module
            result_plug_load = module.hook_run(
                api=api if plugin_settings.get("api", False) else {} ,
                hook=hook_name,
                hook_parameter=hook_parameter,
                plugin_space=data.plugin_space
            )
            data.plugin_list.add(i)
            result.append(result_plug_load)
        except PluginExit:
            ...
        except Exception as e:
            post(e, data, use_hook=False if hook_name in {"pft", "post", "__any__"} else True)
    return result