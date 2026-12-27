// The ways a hub's loose things move by themselves: they drift, flutter, circle the great tree, ride the canal... Played on the
// graphics card, for things merged by the hundred (WizardsVRCSceneBuilder.HubMerge.cs): for those that bend as they go
// (PSXHub.shader, HUB_CHARM), and for those with joints of their own, whose first joint flies like this (HubRig.cginc).
#ifndef HUB_CHARM_INCLUDED
#define HUB_CHARM_INCLUDED

// Kinds, in the order of HubCharms in WizardsVRCSceneBuilder.HubMerge.cs:
//   0 still, 1 Drift, 2 Cloud, 3 FloatingBook, 4 Spin, 5 Flutter, 6 Flock, 7 School, 8 Post, 9 Round, 10 Sway, 11 Dance, 12 Write,
//   13 Pour, 14 Sweep, 15 Knit, 16 Paint, 17 Glide, 18 Flicker, 19 Carpet, 20 Float, 21 Twinkle, 22 Comet, 23 Whale, 24 StarfallCrystal,
//   25 Wheel, 26 Tumble, 27 Lope, 28 Juggle, 29 Swirl, 30 Line, 31 Shimmer, 32 Loop, 33 Lap,
//   34 Cog, 35 CogBack, 36 Mill, 37 MillBack, 38 Piston, 39 Tram, 40 Leap, 41 Bucket, 42 Wing
// bob (metres), how fast (radians a second); spin (radians a second); how far it wanders (metres)
static const float4 CHARM_A[43] = {
    float4(0, 0, 0, 0), float4(.16, .7, .05, .22), float4(.10, .35, 0, .7), float4(.16, .9, .22, .12), float4(0, 0, .35, 0),
    float4(.22, 1.3, 0, .75), float4(.35, .8, 0, 1.3), float4(.18, .9, 0, .5), float4(.2, .9, 0, 1.7), float4(.45, .5, 0, 0),
    float4(0, 0, 0, 0), float4(.07, 5, 0, 0), float4(.012, 13, 0, .05), float4(.06, 1.1, 0, .06), float4(0, 0, 0, .35),
    float4(.02, 4, 0, 0), float4(.07, 2.7, 0, .12), float4(.1, .5, 0, 1.6), float4(0, 0, 0, 0), float4(.18, .8, 0, .3),
    float4(.035, 1.4, .02, .15), float4(.1, .5, 0, 0), float4(0, 0, 0, 0), float4(1.5, .22, 0, 0), float4(.3, .8, .2, 0),
    float4(0, 0, .9, 0), float4(.35, 2.3, 0, 8), float4(.22, 5.2, 0, 3.4), float4(.10, 1.2, 2.6, 0), float4(0, 0, 3.4, 2.4),
    float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.6, .5, 0, 8), float4(.35, .6, 0, 0), float4(0, 0, .05, 0),
    float4(0, 0, -.05, 0), float4(0, 0, .16, 0), float4(0, 0, -.16, 0), float4(.7, 1.7, 0, 0), float4(.03, 9, 0, 0),
    float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(1.3, .37, 0, 1.6) };
// how far it swings (radians), how fast; its wings' beat (metres up per metre out), how fast
static const float4 CHARM_B[43] = {
    float4(0, 0, 0, 0), float4(.03, .6, 0, 0), float4(0, 0, 0, 0), float4(.10, .7, 0, 0), float4(0, 0, 0, 0),
    float4(.10, 2.1, .85, 9), float4(.06, 1.4, .35, 6), float4(.04, 1.2, 0, 0), float4(.12, .9, .5, 5), float4(.05, .8, .12, 3),
    float4(.075, .8, 0, 0), float4(.22, 2.5, 0, 0), float4(.13, 6.5, 0, 0), float4(.05, 1.1, 0, 0), float4(.20, 1.4, 0, 0),
    float4(.10, 8, 0, 0), float4(.16, 2.2, 0, 0), float4(.05, .5, 0, 0), float4(0, 0, 0, 0), float4(.03, .8, 0, 0),
    float4(.07, 1.1, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.02, .3, .03, .6), float4(0, 0, 0, 0),
    float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.09, .7, 0, 0),
    float4(.02, .8, 0, 0), float4(0, 0, 0, 0), float4(.05, 1.2, .18, 6), float4(.03, 1.1, 0, 0), float4(0, 0, 0, 0),
    float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.01, 3, 0, 0),
    float4(0, 0, 0, 0), float4(.03, 1.3, 0, 0), float4(0, 0, 0, 0) };

float2 Turn(float2 p, float a)      // clockwise seen from above, as Unity's yaw
{
    float s, c;
    sincos(a, s, c);
    return float2(p.x * c + p.y * s, p.y * c - p.x * s);
}

// k: its heading, its phase, its size. own: 1 for a thing with joints of its own (its wings and its tail are its own business).
float3 Charmed(float3 wp, float3 at, float kind, float4 k, float own)
{
    int i = (int)(kind + 0.5);
    float4 a = CHARM_A[i], b = CHARM_B[i];
    float t = _Time.y + k.y * 61.0, ph = k.y * 6.2832, size = clamp(k.z, 0.3, 3.0);
    float3 l = wp - at;
    float2 fwd = float2(sin(k.x), cos(k.x)), right = float2(fwd.y, -fwd.x);
    float along = dot(l.xz, fwd), out_ = dot(l.xz, right);

    // some turn over first: a wind pump's wheel and juggled horseshoes round their own nose, a tumbleweed as far as it rolls, a fox as it bounds
    float run = i == 26 ? a.w * sin(t * 0.23 + ph) : 0;
    bool rolls = i == 25 || i == 28 || i == 36 || i == 37;          // (about its own axle, or its nose)
    if (rolls || i == 26 || i == 27)
    {
        float s, c;
        sincos(i == 26 ? run / max(0.2, size * 0.5) : i == 27 ? 0.20 * cos(t * a.y) : a.z * t, s, c);
        if (rolls) { float o = out_ * c - l.y * s; l.y = out_ * s + l.y * c; out_ = o; }
        else { float o = along * c + l.y * s; l.y = l.y * c - along * s; along = o; }
        l.xz = fwd * along + right * out_;
    }

    // wings, tails and cloth: the piece bends
    l.y += abs(out_) * b.z * sin(t * b.w + ph) * (1.0 - own);
    if ((i == 7 || i == 23 || i == 33) && own < 0.5) l.xz += right * sin(along * 3.0 / size - t * (i == 23 ? 0.9 : 5.0)) * 0.10 * abs(along);
    if (i == 31) l.xz += right * sin(l.y * 1.6 + t * 3.2) * 0.06;
    if (i == 19) l.y += 0.07 * sin(along * 4.0 - t * 5.0);
    if (i == 18) l.y *= 1.0 + 0.16 * sin(t * 11.0) * sin(t * 7.3 + ph);
    if (i == 21) l *= 1.0 + 0.16 * sin(t * 2.4);

    if (i == 42)                    // a bird, leaning into the turn
    {
        float s, c;
        sincos(0.24 + 0.08 * sin(t * 0.6), s, c);
        l = float3(0, l.y * c - out_ * s, 0) + float3(right.x, 0, right.y) * (out_ * c + l.y * s) + float3(fwd.x, 0, fwd.y) * along;
    }

    // it swings about its hold (a lamp from above, a broom from below), and tips
    float2 sw = b.x * float2(sin(t * b.y + ph), sin(t * b.y * 0.83 + ph * 2.0));
    if (i == 13) sw = fwd * 0.55 * smoothstep(0.1, 0.9, sin(t * 0.9)) + sw * 0.2;
    if (i == 14) sw = right * 0.30 * sin(t * 1.4);
    l.xz += l.y * sw;

    // it turns
    float yaw = a.z * t;
    if (i == 11) yaw = 0.5 * sin(t * 1.25);
    if (rolls) yaw = 0;
    l.xz = Turn(l.xz, yaw);

    // it bobs and wanders
    float3 go = float3(0, a.x * sin(t * a.y + ph) * (i <= 3 ? size * 0.6 : 1.0), 0);
    go.xz += a.w * float2(sin(t * (i == 12 ? 7.0 : 0.43) + ph), sin(t * (i == 12 ? 11.0 : 0.31) + ph * 3.0));
    if (i == 14) go.xz = right * 0.45 * sin(t * 1.4 - 0.6) + fwd * a.w * sin(t * 0.21);
    if (i == 16) go = float3(right.x, 0, right.y) * a.w * sin(t * 2.2) + float3(0, a.x * sin(t * 3.1), 0);
    if (i == 8)                     // post on the wing: round and round a spot, leaning in
    {
        float r = t * 0.75;
        l.xz = Turn(l.xz, r + 1.5708 - k.x);
        go.xz = a.w * float2(sin(r), cos(r));
    }
    if (i == 26) go = float3(fwd.x * run, a.x * abs(sin(t * a.y)), fwd.y * run);
    if (i == 27 || i == 32)         // running, or flying, in a ring of its own
    {
        float r = t * (i == 27 ? 1.05 : 0.34);
        l.xz = Turn(l.xz, r + 1.5708 - k.x);
        go = float3(a.w * sin(r), a.x * (i == 27 ? abs(sin(t * a.y)) : sin(t * a.y + ph)), a.w * cos(r));
    }
    if (i == 33)                    // up Archrock's river and down again, round the steamer (its course is laid out in Tools/blender/lay_archrock_out.py)
    {
        const float R = 12.4, H = 40.0, half_ = 2.0 * H + 3.14159 * R;
        float s = frac(_Time.y * 2.1 / (2.0 * half_) + k.y) * 2.0 * half_, side = s < half_ ? 1.0 : -1.0;
        s -= s < half_ ? 0.0 : half_;
        float q = max(0.0, s - 2.0 * H) / R;
        float2 c = side * float2(cos(q), sin(q)) * (R + 1.2 * sin(k.y * 91.0)) + float2(0, side * (min(s, 2.0 * H) - H) - 10.0);
        l.xz = Turn(l.xz, (side > 0 ? 0.0 : 3.14159) - q - k.x);
        at.xz = c;
    }
    if (i == 40)                    // out of the gold, over, and back in, every so often
    {
        float u = frac(t * 0.11) * 3.2, up = saturate(u);
        go = float3(fwd.x, 0, fwd.y) * (up - 0.5) * 7.0 + float3(0, 15.0 * up * (1.0 - up) - 1.6, 0);
        float s, c;
        sincos((0.5 - up) * 2.2, s, c);
        along = dot(l.xz, fwd); out_ = dot(l.xz, right);
        float o = along * c - l.y * s; l.y = along * s + l.y * c; l.xz = fwd * o + right * out_;
        if (u >= 1.0) l = 0;
    }
    if (i == 41)                    // a bucket on an endless chain: up one side, over, and down the other (28 m of it, 1.8 across)
    {
        float u = frac(t * 0.022 + k.x * 0.159) * 2.0, side = u < 1.0 ? -1.0 : 1.0;
        go = float3(right.x, 0, right.y) * side * 0.9 + float3(0, (u < 1.0 ? u : 2.0 - u) * 28.0, 0);
    }
    if (i == 22)                    // a shooting star: across the sky and gone
    {
        float u = frac(t * 0.045);
        go = float3(fwd.x, -0.12, fwd.y) * (u - 0.5) * 190.0;
        l *= saturate(u * 9.0) * saturate((1.0 - u) * 9.0);
    }
    float3 p = at + l + go;
    if (i == 9 || i == 23 || i == 39 || i == 42)          // round the great tree, or the drill, clockwise
    {
        float3 hub = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
        hub.xz = 0;                 // (the hub stands round the world's middle)
        p.xz = Turn(p.xz, _Time.y * (i == 9 ? 1.6 / max(12.0, length(at.xz)) : i == 39 ? 5.2 / max(12.0, length(at.xz)) : i == 42 ? 6.5 / max(12.0, length(at.xz)) : 0.018));
    }
    return p;
}

#endif
