# One window with WebKit's engine (WebKitGTK), led line by line from tools/webkit/webkit.mjs. A relative of Safari, not Safari on a phone.
#   python3.12 tools/webkit/window.py <width> <height> <folder for its memory, or - for none>       wants a screen (Xvfb), python3-gi and gir1.2-webkit2-4.1
# In: {"id":1,"do":"open|js|tap|size|key|quit", ...}   Out: {"id":1,"ok":…} and {"say":"console …"}, one line each.
import json, os, sys, gi
gi.require_version('Gtk', '3.0'); gi.require_version('Gdk', '3.0'); gi.require_version('WebKit2', '4.1')
from gi.repository import Gdk, Gio, GLib, Gtk, WebKit2
W, H, box = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
def out(o): sys.stdout.write(json.dumps(o) + '\n'); sys.stdout.flush()
data = WebKit2.WebsiteDataManager.new_ephemeral() if box == '-' else WebKit2.WebsiteDataManager(base_data_directory=f'{box}/data', base_cache_directory=f'{box}/cache')
ctx = WebKit2.WebContext.new_with_website_data_manager(data)
if box != '-': ctx.get_cookie_manager().set_persistent_storage(f'{box}/cookies.txt', WebKit2.CookiePersistentStorage.TEXT)
data.set_tls_errors_policy(WebKit2.TLSErrorsPolicy.IGNORE)
if os.environ.get('WK_PROXY'): data.set_network_proxy_settings(WebKit2.NetworkProxyMode.CUSTOM, WebKit2.NetworkProxySettings.new(os.environ['WK_PROXY'], ['localhost', '127.0.0.1']))
user = WebKit2.UserContentManager(); view = WebKit2.WebView(web_context=ctx, user_content_manager=user); s = view.get_settings()
s.set_enable_webgl(True); s.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.ALWAYS); s.set_enable_write_console_messages_to_stdout(False); s.set_media_playback_requires_user_gesture(True); s.set_enable_developer_extras(True)
# Everything the page complains about, from its first line on.
user.register_script_message_handler('say'); user.connect('script-message-received::say', lambda _, r: out({'say': r.get_js_value().to_string()}))
user.add_script(WebKit2.UserScript.new('''(() => { const say = (k, a) => { try { webkit.messageHandlers.say.postMessage(k + ' ' + a.map((x) => x instanceof Error ? x.stack && !String(x.stack).includes(x.message) ? x.message + ' @ ' + x.stack : String(x) + ' @ ' + x.stack : typeof x === 'object' ? JSON.stringify(x) : String(x)).join(' ')); } catch {} };
for (const k of ['error', 'warn']) { const was = console[k].bind(console); console[k] = (...a) => { say(k, a); was(...a); }; }
addEventListener('error', (e) => say('uncaught', [e.message ? `${e.message} ${e.filename}:${e.lineno}` : `not loaded: ${e.target?.src ?? e.target?.href}`]), true); addEventListener('unhandledrejection', (e) => say('rejected', [e.reason])); })()''', WebKit2.UserContentInjectedFrames.TOP_FRAME, WebKit2.UserScriptInjectionTime.START, None, None))
if os.environ.get('WK_INIT'): user.add_script(WebKit2.UserScript.new(os.environ['WK_INIT'], WebKit2.UserContentInjectedFrames.TOP_FRAME, WebKit2.UserScriptInjectionTime.START, None, None)) # what a robot wants to be true before the page begins
view.connect('web-process-terminated', lambda _, why: out({'say': f'crashed {why.value_nick}'}))
win = Gtk.Window(); win.set_decorated(False); win.set_default_size(W, H); win.add(view); win.move(0, 0); win.show_all(); view.grab_focus()
def js(m):
    def done(v, r):
        try: x = v.call_async_javascript_function_finish(r); out({'id': m['id'], 'ok': json.loads(x.to_json(0)) if x and not x.is_undefined() else None})
        except GLib.Error as e: out({'id': m['id'], 'bad': e.message})
    view.call_async_javascript_function(m['code'], -1, None, None, None, None, done)
def mouse(kind, x, y):
    e = Gdk.Event.new(kind); e.window = view.get_window(); e.send_event = True; e.time = Gtk.get_current_event_time() or int(GLib.get_monotonic_time() / 1000) & 0x7fffffff; o = e.motion if kind == Gdk.EventType.MOTION_NOTIFY else e.button
    o.x = x; o.y = y; o.x_root = x; o.y_root = y; e.set_device(Gdk.Display.get_default().get_default_seat().get_pointer())
    if kind == Gdk.EventType.MOTION_NOTIFY: o.state = Gdk.ModifierType.BUTTON1_MASK if mouse.down else 0
    else: o.button = 1; mouse.down = kind == Gdk.EventType.BUTTON_PRESS; o.state = 0 if mouse.down else Gdk.ModifierType.BUTTON1_MASK
    Gtk.main_do_event(e)
mouse.down = False
def step(m, l, i=0): # a way of the finger: press at the first place, over the others, let go at the last
    if i == 0: mouse(Gdk.EventType.MOTION_NOTIFY, *l[0]); mouse(Gdk.EventType.BUTTON_PRESS, *l[0])
    elif i < len(l): mouse(Gdk.EventType.MOTION_NOTIFY, *l[i])
    else: mouse(Gdk.EventType.BUTTON_RELEASE, *l[-1]); out({'id': m['id'], 'ok': True}); return False
    GLib.timeout_add(40, step, m, l, i + 1); return False
def read(src, cond):
    t = src.readline()
    if not t: Gtk.main_quit(); return False
    m = json.loads(t)
    if m['do'] == 'open': view.load_uri(m['url']); out({'id': m['id'], 'ok': True})
    elif m['do'] == 'js': js(m)
    elif m['do'] == 'tap': step(m, m['way'])
    elif m['do'] == 'size': win.resize(m['w'], m['h']); out({'id': m['id'], 'ok': True})
    elif m['do'] == 'quit': out({'id': m['id'], 'ok': True}); view.try_close(); GLib.timeout_add(300, Gtk.main_quit); return False
    return True
GLib.io_add_watch(sys.stdin, GLib.IO_IN | GLib.IO_HUP, read); out({'say': f'ready {WebKit2.get_major_version()}.{WebKit2.get_minor_version()}.{WebKit2.get_micro_version()}'}); Gtk.main()
