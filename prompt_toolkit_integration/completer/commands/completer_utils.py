import builtins
import keyword
import linecache

from core.core import Data

_grammatical = {
    **dict.fromkeys({name for name in dir(builtins) if name[0].islower()}),
    **dict.fromkeys(keyword.kwlist),
    **dict.fromkeys({e for e in dir(builtins) if "Error" in e or "Exception" in e})
}
def dynamics_completer(data: Data):
    return {
        **dict.fromkeys(data.repl_mode, None),
        **_grammatical
    }
text_mapping_complete = ("copy", "silent")
linecache_complete = lambda state: linecache.cache.keys()
plugin_list_complete = lambda state: state.data.settings["plugin"].keys()
plugin_load_complete =lambda state: state.data.plugin_list
async_plugin_load = lambda state: state.data.async_state.plugin.keys()