shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled;

// Procedural water shader — animated waves, depth colour, foam at crests
// Pure GDShader (no native plugin) per R1.6 GDScript-only runtime rule.

uniform vec4 water_deep : source_color = vec4(0.02, 0.06, 0.12, 1.0);
uniform vec4 water_shallow : source_color = vec4(0.08, 0.18, 0.28, 1.0);
uniform vec4 foam_color : source_color = vec4(0.85, 0.9, 0.95, 1.0);
uniform float wave_height = 0.25;
uniform float wave_freq = 0.8;
uniform float wave_speed = 0.8;
uniform float foam_threshold = 0.7;
uniform float time_scale = 1.0;

varying float v_wave;
varying vec3 v_world_pos;

void vertex() {
    v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
    float t = TIME * wave_speed * time_scale;
    // two overlapping sine waves for natural look
    float w1 = sin(v_world_pos.x * wave_freq + t) * cos(v_world_pos.z * wave_freq * 0.8 + t * 0.9);
    float w2 = sin(v_world_pos.z * wave_freq * 1.2 + t * 1.1) * cos(v_world_pos.x * wave_freq * 0.9 + t * 0.7);
    v_wave = (w1 + w2) * 0.5;
    VERTEX.y += v_wave * wave_height;
    NORMAL = vec3(0.0, 1.0, 0.0);  // simplified normal (up)
}

void fragment() {
    // depth-based colour mix (shallow where wave is high, deep where low)
    float depth_factor = clamp(v_wave * 0.5 + 0.5, 0.0, 1.0);
    vec3 col = mix(water_deep.rgb, water_shallow.rgb, depth_factor);
    // foam at wave crests
    float foam = smoothstep(foam_threshold, 1.0, v_wave);
    col = mix(col, foam_color.rgb, foam * 0.6);
    ALBEDO = col;
    ROUGHNESS = 0.1;
    METALLIC = 0.0;
    // slight transparency at troughs
    ALPHA = mix(0.85, 0.95, depth_factor);
}
