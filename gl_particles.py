import math

import moderngl
import numpy as np
import pygame


PARTICLE_VERTEX = """
#version 330
in vec3 position;
in vec3 color;
uniform vec2 rotation;
uniform vec2 pitch;
uniform vec2 camera;
uniform vec2 screen_size;
out vec3 particle_color;

void main() {
    float x = position.x * rotation.x - position.z * rotation.y;
    float z = position.x * rotation.y + position.z * rotation.x;
    float depth = position.y * pitch.y + z * pitch.x + camera.x;
    if (depth <= 0.1) {
        gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = 1.0;
        return;
    }

    float y = position.y * pitch.x - z * pitch.y - camera.y;
    float scale = 0.63 * screen_size.y / depth;
    vec2 pixel = trunc(screen_size / 2.0 + vec2(x, -y) * scale);
    if (any(lessThan(pixel, vec2(0.0))) || any(greaterThanEqual(pixel, screen_size))) {
        gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = 1.0;
        return;
    }

    vec2 clip = (2.0 * pixel / screen_size - 1.0) * vec2(1.0, -1.0);
    gl_Position = vec4(clip, depth / 32.0 - 1.0, 1.0);
    gl_PointSize = 2.0 * max(1.0, floor(3.6 - depth * 0.13));
    particle_color = color;
}
"""

PARTICLE_FRAGMENT = """
#version 330
in vec3 particle_color;
out vec4 output_color;

void main() {
    vec2 delta = 2.0 * gl_PointCoord - 1.0;
    if (dot(delta, delta) > 1.0) {
        discard;
    }
    output_color = vec4(particle_color, 1.0);
}
"""

OVERLAY_VERTEX = """
#version 330
out vec2 uv;

void main() {
    vec2 corner = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    uv = vec2(corner.x, 1.0 - corner.y);
    gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}
"""

OVERLAY_FRAGMENT = """
#version 330
uniform sampler2D image;
in vec2 uv;
out vec4 output_color;

void main() {
    output_color = texture(image, uv);
}
"""


def open_renderer(size, points, text, pitch, camera):
    try:
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        pygame.display.set_mode(size, pygame.OPENGL | pygame.DOUBLEBUF, vsync=1)
        return OpenGLParticleRenderer(size, points, text, pitch, camera)
    except (pygame.error, moderngl.Error, RuntimeError) as error:
        print(f"OpenGL unavailable, using software rendering: {error}")
        pygame.display.quit()
        pygame.display.init()
        return None


class OpenGLParticleRenderer:
    def __init__(self, size, points, text, pitch, camera):
        self.context = moderngl.create_context(require=330)
        self.context.viewport = (0, 0, *size)
        self.context.depth_func = "<="
        self.context.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

        self.particle_program = self.context.program(
            vertex_shader=PARTICLE_VERTEX, fragment_shader=PARTICLE_FRAGMENT
        )
        self.particle_program["screen_size"] = size
        self.particle_program["pitch"] = (math.cos(pitch), math.sin(pitch))
        self.particle_program["camera"] = camera
        vertices = np.array([(*point[:3], *point[3]) for point in points], dtype=np.float32)
        vertices[:, 3:] /= 255.0
        particles = self.context.buffer(vertices)
        self.particles = self.context.vertex_array(
            self.particle_program, [(particles, "3f 3f", "position", "color")]
        )

        overlay_program = self.context.program(vertex_shader=OVERLAY_VERTEX, fragment_shader=OVERLAY_FRAGMENT)
        overlay_program["image"] = 0
        self.overlay = self.context.vertex_array(overlay_program, [])
        text_surface = pygame.Surface(size, pygame.SRCALPHA)
        text_surface.blits(text)
        self.text_texture = self.context.texture(size, 4, pygame.image.tobytes(text_surface, "RGBA"))
        self.snow_texture = self.context.texture(size, 4)
        self.text_texture.filter = self.snow_texture.filter = (moderngl.NEAREST, moderngl.NEAREST)

    def draw(self, angle, snow_surface):
        self.context.enable_only(moderngl.DEPTH_TEST | moderngl.PROGRAM_POINT_SIZE)
        self.context.clear()
        self.particle_program["rotation"] = (math.cos(angle), math.sin(angle))
        self.particles.render(moderngl.POINTS)

        self.context.enable_only(moderngl.BLEND)
        self.text_texture.use()
        self.overlay.render(vertices=3)
        self.snow_texture.write(snow_surface.get_view("0"))
        self.snow_texture.use()
        self.overlay.render(vertices=3)
