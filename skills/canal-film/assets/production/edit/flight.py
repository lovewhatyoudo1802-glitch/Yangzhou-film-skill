"""Sparse, hand-placed environments. Timings remain global at the shutter."""

from moves import ease
import moderngl as gl

# mode, count, speed, opacity
GROUPS = {
    "door": (0, 135, 0.074, 0.021, 0.299),
    "sky": (0, 144, 0.073, 0.061, 0.356),
    "bamboo": (0, 211, -0.119, 0.072, 0.363),
    "qin": (0, 84, 0.061, 0.042, 0.199),
    "block": (0, 164, 0.184, -0.087, 0.196),
    "folio": (0, 96, 0.207, -0.111, 0.149),
    "leaf": (3, 116, 0.026, 0.101, 0.59),
    "tea": (0, 77, -0.031, -0.132, 0.172),
    "orange": (0, 41, -0.083, 0.039, 0.203),
    "needle": (0, 114, -0.106, -0.089, 0.213),
    "silk": (0, 117, -0.097, -0.042, 0.171),
    "lacquer": (3, 157, 0.061, 0.014, 0.715),
    "cherry": (1, 122, -0.082, 0.046, 1.0),
    "lamp": (2, 118, 0.136, -0.442, 0.69),
    "tassel": (2, 119, -0.071, -0.428, 0.596),
    "white": (0, 47, -0.094, 0.025, 0.187),
    "cut": (0, 115, 0.146, -0.142, 0.217),
    "paper": (0, 72, 0.047, -0.041, 0.159),
    "cross": (0, 86, -0.066, 0.049, 0.174),
}


def initflight(deck, src, head):
    p = deck.ctx.program(vertex_shader=head + src("flight.vert"), fragment_shader=head + src("flight"))
    deck.flightV = deck.ctx.vertex_array(p, [])
    deck.flightP = p
    deck.swift = deck.ctx.program(
        vertex_shader="#version 430\n" + src("swallow.vert"),
        fragment_shader="#version 430\n" + src("swallow"),
    )
    deck.swiftV = deck.ctx.vertex_array(deck.swift, [])


def expose(deck, k, t, opt, send):
    if k not in GROUPS:
        return
    m, n, sx, sy, g = GROUPS[k]
    p = deck.flightP
    c = deck.ctx
    from exposure import KEY

    air = (KEY[k].v / 25.0, sx, sy, opt["scene"])
    if k == "door":
        g *= ease(7.0, 18.0, t)
    if k == "tassel":
        g *= ease(710.0, 703.0, t)
    if k == "dusk":
        g *= ease(864.0, 884.0, t)
    send(p, mode=m, air=air, gain=(g, 0.0, 0.0, 0.0), fr=t)
    c.enable_only(gl.BLEND)
    c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    if m == 1:
        deck.flightV.render(mode=gl.TRIANGLES, vertices=864, instances=n)
    else:
        deck.flightV.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=n)
    c.disable(gl.BLEND)
