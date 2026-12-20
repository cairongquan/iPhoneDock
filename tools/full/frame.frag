#version 450
layout(location=0) out vec4 pixel;
layout(push_constant) uniform Shift { uint offset; };
void main() {
    uvec2 p = uvec2(gl_FragCoord.xy);
    p.x += offset;
    pixel = vec4(p.x & 255u, p.y & 255u, ((p.x ^ p.y) & 32u) * 7u, 255) / 255.;
}
