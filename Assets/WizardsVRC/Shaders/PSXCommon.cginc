// Shared PlayStation 1 tricks for the WizardsVRC shaders.
//   PsxSnap      vertex snapping to a coarse screen grid (the PS1 had no sub-pixel precision, so models wobble)
//   PsxDither    15-bit colour (32 levels per channel) with the PS1's 4x4 ordered dither, in chunky virtual pixels
//   PsxHash      a steady per-vertex random number (for hand-painted vertex colour)
//   PSX_TILED    a repeating picture that picks one of its three versions for every repeat
//   PSX_MOVING   the same for one that moves, off its sheet of frames
#ifndef PSX_COMMON_INCLUDED
#define PSX_COMMON_INCLUDED

// How many dither cells across the screen (the PS1 drew 320 pixels across; higher = finer, subtler grain).
#define PSX_DITHER_RES 480.0

// Set from the book's settings (VRCShader.SetGlobalFloat): 1 turns the wobble and texture warp on for this player.
// Unset (0) means off, the default.
float _Udon_PsxWarpOn;

static const float PsxBayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };

// The wobble fades out with distance: full up to PSX_SNAP_NEAR metres, gone by PSX_SNAP_FAR. A snapped vertex can move
// a pixel up or down the screen, which on ground seen at a low angle far away is a big jump in depth, enough to make
// stacked surfaces (paving over its base, a floor over the paving) flicker through each other. Up close, where the
// wobble shows, the jumps are small; and nothing ever moves further than PSX_SNAP_MOST metres, a quarter of the gap that
// the models are built with between one surface and the next (Tools/blender/apart.py), so that the wobble can't close it.
#define PSX_SNAP_NEAR 4.0
#define PSX_SNAP_FAR 10.0
#define PSX_SNAP_MOST 0.0025

// Snaps a clip-space position to a grid 'res' cells across half the screen's width (square cells). 0 = off.
float4 PsxSnap(float4 clip, float res)
{
    if (res <= 0 || _Udon_PsxWarpOn < 0.5) return clip;
    float w = max(clip.w, 0.0001);
    float2 grid = res * float2(1.0, _ScreenParams.y / max(_ScreenParams.x, 1.0));
    float2 jump = round(clip.xy / w * grid) / grid * w - clip.xy;
    float metres = length(jump / float2(UNITY_MATRIX_P._m00, UNITY_MATRIX_P._m11));
    clip.xy += jump * min(1.0, PSX_SNAP_MOST / max(metres, 0.00001)) * (1.0 - saturate((w - PSX_SNAP_NEAR) / (PSX_SNAP_FAR - PSX_SNAP_NEAR)));
    return clip;
}

// -0.5..0.5 from the 4x4 Bayer matrix at this pixel ('screen' from ComputeScreenPos).
float PsxBayerAt(float4 screen)
{
    float2 pix = screen.xy / max(screen.w, 0.0001) * _ScreenParams.xy;
    float cell = max(1.0, _ScreenParams.x / PSX_DITHER_RES);
    float2 p = fmod(floor(pix / cell), 4.0);
    return (PsxBayer[(int)p.y * 4 + (int)p.x] + 0.5) / 16.0 - 0.5;
}

// Cuts the colour down to 'levels' steps per channel (32 = the PS1's 15-bit colour) with ordered dithering. The steps are of
// brightness as the screen shows it, as the PS1's were: evenly spaced steps of light (which is what a linear project's
// colours are) would leave the dark half of the picture only a handful, and turn every dim corner to black speckle.
float3 PsxDither(float3 col, float4 screen, float levels)
{
    float l = max(levels, 2.0) - 1.0;
#if defined(UNITY_COLORSPACE_GAMMA)
    return floor(saturate(col) * l + 0.5 + PsxBayerAt(screen)) / l;
#else
    float3 seen = floor(sqrt(saturate(col)) * l + 0.5 + PsxBayerAt(screen)) / l;
    return seen * seen;
#endif
}

float PsxHash(float3 p)
{
    p = frac(p * 0.3183099 + 0.1);
    p *= 17.0;
    return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float PsxPermute(float x) { return fmod((34.0 * x + 1.0) * x, 289.0); }

// Every repeating picture comes in three versions (Cobble, Cobble_B, Cobble_C: Tools/make_tile_variants.py) that are the same
// along their edges, so any of them fits beside any other. This says which one (0, 1 or 2) lies at 'uv': each repeat has its
// own, picked at random but always the same, for every player and every frame. (Whole numbers only, so no two cards disagree.)
float PsxVersion(float2 uv)
{
    float2 c = floor(uv);
    c -= 289.0 * floor(c / 289.0);
    return floor(PsxPermute(PsxPermute(c.x) + c.y) * (3.0 / 289.0));
}

// col = a repeating picture at 'uv', in whichever of its versions a, b, c lies there. (dx, dy: ddx(uv) and ddy(uv), so that no
// seam shows between two. These two are macros because not every compiler takes a picture as a function's argument.)
#define PSX_TILED(col, a, b, c, uv, dx, dy) { \
    float psxVersion = PsxVersion(uv); \
    UNITY_BRANCH if (psxVersion < 0.5) col = tex2Dgrad(a, uv, dx, dy); \
    else if (psxVersion < 1.5) col = tex2Dgrad(b, uv, dx, dy); \
    else col = tex2Dgrad(c, uv, dx, dy); }

// Some of them move (molten gold, twinkling stars, cogs that turn): eight frames, played four a second, round and round.
#define PSX_FRAMES 8.0
#define PSX_FRAME_RATE 4.0

float PsxFrame()
{
    return min(PSX_FRAMES - 1.0, floor(frac(_Time.y * PSX_FRAME_RATE / PSX_FRAMES) * PSX_FRAMES));
}

// Where on its sheet (Lode_Anim: the three versions side by side, their frames from the bottom up) a moving picture is at 'uv'.
#define PSX_SHEET_CELL float2(1.0 / 3.0, 1.0 / PSX_FRAMES)

float2 PsxOnSheet(float2 uv)
{
    return (min(frac(uv), 0.9999) + float2(PsxVersion(uv), PsxFrame())) * PSX_SHEET_CELL;
}

#define PSX_MOVING(col, sheet, uv, dx, dy) { col = tex2Dgrad(sheet, PsxOnSheet(uv), (dx) * PSX_SHEET_CELL, (dy) * PSX_SHEET_CELL); }

// Affine texture warp, unless the player turned the warping off.
float PsxAffine(float amount)
{
    return amount * saturate(_Udon_PsxWarpOn);
}

#endif
