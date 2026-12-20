"""FBO → CPU → private X11 pixmap or a temporary test window."""
import argparse
import json
import sys

import scene


def matches(copy, data, w, h):
    if not copy or copy.get_width() != w or copy.get_height() != h:
        return False
    got = copy.get_pixels()
    step, stride = copy.get_n_channels(), copy.get_rowstride()
    for y in range(h):
        for x in range(w):
            i, j = 4*(w*y+x), stride*y+step*x
            if got[j:j+3] != data[i:i+3]:
                return False
    return True


def present(agx, window, linear=False):
    if agx and not scene._pick_render():
        return dict(error='no_agx_render_node')
    w, h = 160, 96
    result = scene.run(0, w, h, software=not agx, capture=True, linear=linear)
    if 'error' in result:
        return result
    data = result.pop('rgba')
    if agx and (not result['opened_render'] or 'g11p' not in result['renderer'].lower()):
        return dict(result, error='unconfirmed_renderer')
    if len(set(data[1::4])) < 8 or any(abs(r-204)>3 for r in data[::4]):
        return dict(result, error='invalid_full_frame')
    return display_frame(data, w, h, window, result)


def display_frame(data, w, h, window, result, origin=(48, 64)):
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, Gdk, GdkPixbuf, GLib
    pix = GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(data), GdkPixbuf.Colorspace.RGB,
                                          True, 8, w, h, 4*w)
    if not window:
        import cairo
        backing = Gdk.get_default_root_window().create_similar_surface(cairo.CONTENT_COLOR, w, h)
        result['surface'] = type(backing).__name__
        ctx = cairo.Context(backing)
        Gdk.cairo_set_source_pixbuf(ctx, pix, 0, 0)
        ctx.paint()
        backing.flush()
        copy = Gdk.pixbuf_get_from_surface(backing, 0, 0, w, h)
        if not isinstance(backing, cairo.XlibSurface) or not matches(copy, data, w, h):
            return dict(result, error='pixmap_readback')
        return dict(result, x11_pixmap_pixels=w*h)
    win = Gtk.Window(type=Gtk.WindowType.POPUP)
    win.set_accept_focus(False)
    win.move(*origin)
    win.add(Gtk.Image.new_from_pixbuf(pix))
    win.show_all()
    result['error'] = 'window_readback'
    def verify():
        try:
            surface = win.get_window()
            result["geometry"] = [surface.get_width(), surface.get_height(), surface.get_scale_factor()]
            if surface.get_scale_factor() != 1:
                return False
            copy = Gdk.pixbuf_get_from_window(surface, 0, 0, w, h)
            if not matches(copy, data, w, h):
                return False
            result.pop('error')
            result['x11_rgb_pixels'] = w*h
        finally:
            win.destroy()
            Gtk.main_quit()
        return False
    GLib.timeout_add(400, verify)
    Gtk.main()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--agx', action='store_true', help='only after checking kernel health')
    parser.add_argument('--window', action='store_true', help='requires an active visible session')
    parser.add_argument('--linear', action='store_true', help='map a linear DMA-BUF instead of glReadPixels')
    args = parser.parse_args()
    if args.linear and not args.agx:
        parser.error('--linear requires --agx')
    report = present(args.agx, args.window, args.linear)
    print(json.dumps(report))
    sys.exit(int('error' in report))
