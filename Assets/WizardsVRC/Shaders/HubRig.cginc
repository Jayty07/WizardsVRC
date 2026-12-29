// Rigs for a hub's props, played on the graphics card. Every prop is modelled with joints of its own and moves keyed on them
// (Tools/blender/psxkit/rig.py); when a hub's things are merged (WizardsVRCSceneBuilder.HubRigs.cs) each corner remembers
// which joint it hangs on, and everything the joints do goes on one sheet of numbers, _Rigs, four texels a joint:
//   where it is (in the hub's space), and the joint it hangs on itself (0 = none, otherwise its number, from 1)
//   how it lies (a turn; its length squared is the prop's size)
//   what it does by itself: which clip, every how many seconds, how long a go takes, and how far along this one is
//     (or, for something that flies, on the joint all of it hangs on: -10 less the way it goes (HubCharm.cginc), its heading, its phase, its size)
//   what it does when somebody's near: a clip the same way (or -1 looks at them, -2 leans to them, -3 gives under them), and how near
// A clip is RIG_KEYS keys of two texels: a turn (axis times angle) and how much bigger; a step and how much taller.
// No script, no animator and no draw call of their own, however many there are.
#ifndef HUB_RIG_INCLUDED
#define HUB_RIG_INCLUDED
// (HubCharm.cginc first)

#define RIG_KEYS 24
#define RIG_FOLK 16

Texture2D<float4> _Rigs;
// Where the people nearest this player stand, in the world (w = 1 if there's one). Set by Scripts/HubFolk.cs.
float4 _UdonHubFolk[RIG_FOLK];

float4 RigTexel(int i) { return _Rigs.Load(int3(i & 1023, i >> 10, 0)); }
// The first texel of the clips (x) and of the effects (y, PSXHubFx.shader): where a joint numbered 0 would be, the sheet says so
// itself. (Never a number of the material's: one that Properties don't name isn't saved, and Unity forgets it whenever a picture
// or a shader is imported again. Everything here was then read from the wrong place, and every spark was a kilometre wide.)
int2 RigStarts() { return (int2)(RigTexel(0).xy + 0.5); }

float3 RigTurn(float4 q, float3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
float4 RigBack(float4 q) { return float4(-q.xyz, q.w); }

// v turned about an axis by its length in radians.
float3 RigSpin(float3 v, float3 turn)
{
    float a = length(turn);
    if (a < 0.0001) return v;
    float3 k = turn / a;
    float s, c;
    sincos(a, s, c);
    return v * c + cross(k, v) * s + k * dot(k, v) * (1.0 - c);
}

struct RigPose { float4 turn, go; };    // (turn, bigger), (step, taller)

// clips: RigStarts().x
RigPose RigClip(int clips, float clip, float t, float every, float lasts)
{
    float f = saturate(frac(t / every) * every / lasts) * (RIG_KEYS - 1.001);
    int k = (int)f, at = clips + ((int)(clip + 0.5) * RIG_KEYS + k) * 2;
    f -= k;
    RigPose p;
    p.turn = lerp(RigTexel(at), RigTexel(at + 2), f);
    p.go = lerp(RigTexel(at + 1), RigTexel(at + 3), f);
    return p;
}

// The way to whoever is nearest a place in the world, and how far that is.
float4 RigNearest(float3 at)
{
    float4 best = float4(0, 0, 1, 1e8);
    for (int i = 0; i < RIG_FOLK; i++)
    {
        float3 d = _UdonHubFolk[i].xyz - at;
        float r = dot(d, d) + (1.0 - _UdonHubFolk[i].w) * 1e8;
        if (r < best.w) best = float4(d, r);
    }
    best.w = sqrt(best.w);
    return best;
}

// 1 when somebody's well within reach, 0 when nobody is.
float RigClose(float gap, float reach) { return 1.0 - smoothstep(reach * 0.55, reach, gap); }

float3 RigMoved(float3 p, float joint)
{
    int b = (int)(joint + 0.5), clips = RigStarts().x;
    [loop] for (int depth = 0; depth < 5 && b > 0; depth++)
    {
        int at = b * 4;
        float4 a = RigTexel(at), q = RigTexel(at + 1), idle = RigTexel(at + 2), met = RigTexel(at + 3);
        float size = max(dot(q, q), 0.0001);
        q /= sqrt(size);
        if (idle.x < -5)
        {
            float3 w = Charmed(mul(unity_ObjectToWorld, float4(p, 1)).xyz, mul(unity_ObjectToWorld, float4(a.xyz, 1)).xyz, -idle.x - 10.0, float4(idle.y, idle.z, idle.w, 0), 1);
            p = mul(unity_WorldToObject, float4(w, 1)).xyz;
            break;
        }
        RigPose m;
        m.turn = m.go = 0;
        if (idle.x >= 0) m = RigClip(clips, idle.x, _Time.y + idle.w, idle.y, idle.z);
        if (met.w > 0)
        {
            float4 n = RigNearest(mul(unity_ObjectToWorld, float4(a.xyz, 1)).xyz);
            float close = RigClose(n.w, met.w);
            if (close > 0.001)
            {
                if (met.x > -0.5)
                {
                    RigPose c = RigClip(clips, met.x, _Time.y + idle.w, met.y, met.z);
                    m.turn = lerp(m.turn, c.turn, close);
                    m.go = lerp(m.go, c.go, close);
                }
                else if (met.x > -1.5)
                {
                    float3 to = RigTurn(RigBack(q), n.xyz + float3(0, 1.2, 0));
                    float yaw = atan2(to.x, to.z), flat_ = length(to.xz);
                    // (somebody right behind it is looked for over whichever shoulder is nearer, not both at once)
                    m.turn.y += clamp(yaw, -met.y, met.y) * close * (1.0 - smoothstep(2.6, 3.14, abs(yaw)));
                    m.turn.x -= clamp(atan2(to.y, max(flat_, 0.1)), -met.z, met.z) * close;
                }
                else if (met.x > -2.5)
                {
                    float3 to = RigTurn(RigBack(q), n.xyz);
                    float2 h = to.xz / max(length(to.xz), 0.05);
                    m.turn.xz += float2(h.y, -h.x) * met.y * close;
                }
                else m.go.w -= met.y * close;
            }
        }
        float3 l = RigTurn(RigBack(q), p - a.xyz);
        float tall = max(0.05, 1.0 + m.go.w);
        l *= (1.0 + m.turn.w) * float3(rsqrt(tall), tall, rsqrt(tall));
        p = a.xyz + RigTurn(q, RigSpin(l, m.turn.xyz) + m.go.xyz * size);
        b = (int)(a.w + 0.5);
    }
    return p;
}

// rig: the joint a corner hangs on, another it's pulled by, and how much (each of 65535; Unity gives them as 0 to 1)
float3 RigCorner(float3 p, float4 rig)
{
    float3 m = RigMoved(p, rig.x * 65535.0);
    if (rig.z > 0.002) m = lerp(m, RigMoved(p, rig.y * 65535.0), rig.z);
    return m;
}

#endif
