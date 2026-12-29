// The full-screen wave background used on every public page.
//
// A small WebGL shader draws round terraces whose rings are born in the middle of
// the screen and travel outward, while a slower swell raises and lowers them. Shadows
// are worked out from the height of the rings, so light and depth stay consistent.
// Without WebGL the still rings in app.css remain visible instead.
const backdrop = document.querySelector("[data-waves]");
const canvas = backdrop?.querySelector("canvas");

// After this many swells every ring is back where another one started, so the loop has no seam.
const LOOP = 9;

const VERTEX = "attribute vec2 corner; void main() { gl_Position = vec4(corner, 0.0, 1.0); }";

const FRAGMENT = `
precision highp float;
uniform vec2 size;
uniform vec2 tilt;
uniform float ringWidth, cycle, wave, shadow;
uniform vec3 surface, shade;

const float LOOP = ${LOOP}.0;
const float DRIFT = 2.0;                        // Rings travelled outward per swell.
const vec2 LIGHT = vec2(-0.93, 0.37);           // Towards the light: upper left.
const vec3 SILVER = vec3(0.75, 0.785, 0.83);

// Height of one ring. Distances and heights are measured in ring widths.
float level(float ring) {
  float a = 6.2831853 * (ring - (LOOP - DRIFT) * cycle) / LOOP;
  return wave * (0.95 * sin(a) + 0.16 * sin(2.0 * a + 1.0));
}

float height(float radius) {
  float x = radius - DRIFT * cycle;
  float ring = floor(x);
  float bevel = max(0.045, 2.5 / ringWidth);
  return mix(level(ring), level(ring + 1.0), smoothstep(1.0 - bevel, 1.0, x - ring));
}

// Words sit on top, so a dark colour chosen in the CMS is lightened to about a soft blue.
vec3 readable(vec3 colour) {
  float light = dot(pow(colour, vec3(2.2)), vec3(0.2126, 0.7152, 0.0722));
  return mix(colour, vec3(1.0), clamp((0.44 - light) / (1.0 - light) * 1.25, 0.0, 1.0));
}

float noise(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }

void main() {
  vec2 p = (gl_FragCoord.xy - 0.5 * size) / ringWidth;
  p -= tilt * height(length(p));
  float radius = length(p);
  float here = height(radius);
  float grain = noise(gl_FragCoord.xy);

  float x = radius - DRIFT * cycle;
  float ring = floor(x), f = x - ring, own = level(ring);

  // Follow the light back across the nearby ring edges. Each taller ring it enters casts
  // a shadow, deepest at the foot of the wall and fading towards its tip.
  float block = 0.0;
  float along = dot(p, LIGHT);
  for (int i = -3; i <= 4; i++) {
    float edge = radius - f + float(i);
    float root = along * along - radius * radius + edge * edge;
    if (edge <= 0.0 || root <= 0.0) continue;
    root = sqrt(root);
    float outward = -along + root, inward = -along - root;
    if (outward > 0.0) block = max(block, level(ring + float(i)) - here - outward * 0.95);
    if (inward > 0.0) block = max(block, level(ring + float(i) - 1.0) - here - inward * 0.95);
  }
  float dark = smoothstep(0.0, 0.62, block);

  // Bevelled edges catch the light on one side and turn away from it on the other.
  float slope = (height(radius + 0.02) - height(radius - 0.02)) / 0.04;
  vec3 normal = normalize(vec3(-slope * p / max(radius, 0.001), 1.6));
  float lit = dot(normal, normalize(vec3(LIGHT, 1.1)));
  float flatLit = 0.74;

  // Less sky light reaches the foot of a taller neighbour.
  float corner = max(level(ring + 1.0) - own, 0.0) * exp(-5.0 * (1.0 - f))
               + max(level(ring - 1.0) - own, 0.0) * exp(-5.0 * f);

  float low = 0.5 - 0.42 * here / max(wave, 0.2);
  float across = 0.5 - 0.5 * dot(p, LIGHT) * ringWidth / max(size.x, size.y);
  vec3 colour = mix(readable(surface), SILVER, clamp(0.12 + 0.55 * low * across + 0.9 * corner * shadow, 0.0, 0.85));
  colour = mix(colour, readable(shade), clamp((dark + max(flatLit - lit, 0.0) * 0.8) * shadow * 1.6, 0.0, 1.0));
  colour = min(colour + max(lit - flatLit, 0.0) * 0.35, 1.0);
  gl_FragColor = vec4(colour + (grain - 0.5) / 255.0, 1.0);
}`;

function createPainter() {
  const gl = canvas.getContext("webgl", { alpha: false, antialias: false, powerPreference: "low-power" });
  if (!gl) return null;
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);
  // One triangle that covers the whole screen.
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(gl.getAttribLocation(program, "corner"), 2, gl.FLOAT, false, 0, 0);

  const at = (name) => gl.getUniformLocation(program, name);
  const colour = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const { rings, travel, shadow, surface, shade } = backdrop.dataset;
  gl.uniform1f(at("wave"), Number(travel) / 50);
  gl.uniform1f(at("shadow"), Number(shadow) / 100);
  gl.uniform3fv(at("surface"), colour(surface));
  gl.uniform3fv(at("shade"), colour(shade));
  const places = { size: at("size"), tilt: at("tilt"), ringWidth: at("ringWidth"), cycle: at("cycle") };

  return (cycle, tilt) => {
    const { width, height } = canvas;
    gl.viewport(0, 0, width, height);
    gl.uniform2f(places.size, width, height);
    gl.uniform2f(places.tilt, tilt.x, tilt.y);
    // "rings" counts from corner to corner, so half of them fit between centre and corner.
    gl.uniform1f(places.ringWidth, Math.hypot(width, height) / Number(rings));
    gl.uniform1f(places.cycle, cycle);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
}

// Storage can be blocked. The background still works, it just forgets between pages.
const remember = (store, key, value) => {
  try {
    if (value === undefined) return window[store].getItem(key);
    window[store].setItem(key, value);
  } catch {
    // See above.
  }
  return null;
};

if (canvas) {
  const toggle = document.querySelector("[data-waves-toggle]");
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  const seconds = Number(backdrop.dataset.seconds);
  const tilt = { x: 0, y: 0 };
  const lean = { x: 0, y: 0 };

  let paint = createPainter();
  // Continue from where the previous page stopped, so moving between pages feels unbroken.
  let cycle = Number(remember("sessionStorage", "wave-position")) || 0.15;
  // Reduced motion starts paused. A visitor's own choice always wins.
  const saved = remember("localStorage", "hero-animation");
  let wanted = Boolean(toggle) && (saved ? saved === "play" : !calm.matches);
  let frame = 0;
  let last = 0;
  let quality = 1;
  let slowFrames = 0;

  const draw = () => paint?.(cycle, tilt);

  const resize = () => {
    const { clientWidth, clientHeight } = canvas;
    // Soft shapes do not need every pixel of a dense screen.
    const wish = Math.min(window.devicePixelRatio || 1, 1.5);
    const limit = Math.sqrt(1.6e6 / Math.max(clientWidth * clientHeight, 1));
    const scale = Math.min(wish, limit) * quality;
    canvas.width = Math.max(1, Math.round(clientWidth * scale));
    canvas.height = Math.max(1, Math.round(clientHeight * scale));
    draw();
  };

  const step = (now) => {
    frame = requestAnimationFrame(step);
    const passed = now - last;
    if (passed < 30) return; // About 30 pictures a second is smooth at this speed and saves battery.
    last = now;
    // A device that cannot keep up gets a softer picture rather than a jerky one.
    slowFrames = passed > 60 ? slowFrames + 1 : Math.max(0, slowFrames - 1);
    if (slowFrames > 12 && quality > 0.3) {
      quality *= 0.7;
      slowFrames = 0;
      resize();
    }
    cycle = (cycle + Math.min(passed, 100) / 1000 / seconds) % LOOP;
    tilt.x += (lean.x - tilt.x) * 0.06;
    tilt.y += (lean.y - tilt.y) * 0.06;
    draw();
  };

  const update = () => {
    const playing = wanted && Boolean(paint) && !document.hidden;
    cancelAnimationFrame(frame);
    if (playing) {
      last = performance.now();
      frame = requestAnimationFrame(step);
    }
    backdrop.classList.toggle("is-playing", playing);
    backdrop.classList.toggle("is-drawn", Boolean(paint));
    if (toggle) {
      toggle.hidden = !paint;
      toggle.querySelector("[data-when-playing]").hidden = !wanted;
      toggle.querySelector("[data-when-paused]").hidden = wanted;
    }
  };

  toggle?.addEventListener("click", () => {
    wanted = !wanted;
    remember("localStorage", "hero-animation", wanted ? "play" : "pause");
    update();
  });
  document.addEventListener("visibilitychange", update);
  window.addEventListener("pagehide", () => remember("sessionStorage", "wave-position", cycle.toFixed(4)));
  new ResizeObserver(resize).observe(canvas);

  // Phones may take the graphics memory back while the browser is in the background.
  canvas.addEventListener("webglcontextlost", (event) => {
    event.preventDefault();
    paint = null;
    update();
  });
  canvas.addEventListener("webglcontextrestored", () => {
    paint = createPainter();
    resize();
    update();
  });

  if (backdrop.dataset.followPointer === "true" && window.matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", (event) => {
      lean.x = (event.clientX / window.innerWidth - 0.5) * 0.22;
      lean.y = (0.5 - event.clientY / window.innerHeight) * 0.22;
    }, { passive: true });
    document.documentElement.addEventListener("pointerleave", () => {
      lean.x = 0;
      lean.y = 0;
    });
  }

  resize();
  update();
}
