import linecache

text_mapping_complete = ("copy", "silent")
linecache_complete = lambda state: linecache.cache.keys()
plugin_list_complete = lambda state: state.data.settings["plugin"].keys()
plugin_load_complete =lambda state: state.data.plugin_list
async_plugin_load = lambda state: state.data.async_state.plugin.keys()