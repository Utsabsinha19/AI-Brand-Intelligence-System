import * as THREE from 'three';

/**
 * Custom GLSL Procedural Plasma Core Shader (Real-Time 60 FPS)
 * Generates organic flowing energy filaments with Fresnel rim glow.
 */
export function createPlasmaCoreMaterial(baseColorHex: string): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uColor: { value: new THREE.Color(baseColorHex) },
      uAccent: { value: new THREE.Color('#a855f7') },
    },
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vPosition;
      varying vec3 vViewDir;
      uniform float uTime;

      void main() {
        vNormal = normalize(normalMatrix * normal);
        float disp = sin(position.x * 5.0 + uTime * 2.2) * cos(position.y * 5.0 - uTime * 1.8) * 0.045;
        vec3 displaced = position + normal * disp;
        vPosition = displaced;
        vec4 mvPos = modelViewMatrix * vec4(displaced, 1.0);
        vViewDir = normalize(-mvPos.xyz);
        gl_Position = projectionMatrix * mvPos;
      }
    `,
    fragmentShader: `
      varying vec3 vNormal;
      varying vec3 vPosition;
      varying vec3 vViewDir;
      uniform float uTime;
      uniform vec3 uColor;
      uniform vec3 uAccent;

      void main() {
        float fresnel = pow(1.0 - max(dot(vNormal, vViewDir), 0.0), 2.4);
        float wave1 = sin(vPosition.x * 6.5 + uTime * 2.5) * cos(vPosition.y * 6.5 - uTime * 2.0);
        float wave2 = sin(vPosition.z * 8.0 - uTime * 3.1);
        float pattern = smoothstep(-0.2, 0.8, (wave1 + wave2) * 0.5);

        vec3 coreCol = mix(uColor * 0.35, uAccent * 1.4, pattern);
        vec3 finalCol = coreCol + uColor * fresnel * 1.85;
        gl_FragColor = vec4(finalCol, 1.0);
      }
    `,
  });
}

/**
 * Custom GLSL Atmospheric Fresnel Rim Shader for the Planetary Globe
 */
export function createAtmosphereMaterial(colorHex = '#22d3ee'): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      uColor: { value: new THREE.Color(colorHex) },
    },
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vViewDir;
      void main() {
        vNormal = normalize(normalMatrix * normal);
        vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
        vViewDir = normalize(-mvPos.xyz);
        gl_Position = projectionMatrix * mvPos;
      }
    `,
    fragmentShader: `
      varying vec3 vNormal;
      varying vec3 vViewDir;
      uniform vec3 uColor;
      void main() {
        float rim = pow(0.72 - dot(vNormal, vViewDir), 3.2);
        gl_FragColor = vec4(uColor, clamp(rim * 0.95, 0.0, 0.85));
      }
    `,
    blending: THREE.AdditiveBlending,
    side: THREE.BackSide,
    transparent: true,
    depthWrite: false,
  });
}

/**
 * Machined Titanium PBR Material (Blender-style brushed metal with clearcoat)
 */
export function createTitaniumMaterial(tint = 0x1e293b): THREE.MeshPhysicalMaterial {
  return new THREE.MeshPhysicalMaterial({
    color: tint,
    metalness: 0.92,
    roughness: 0.24,
    clearcoat: 0.85,
    clearcoatRoughness: 0.15,
    reflectivity: 0.95,
  });
}

/**
 * Builds a precision LatheGeometry collar (machined chamfered ring)
 */
function createMachinedCollarGeometry(innerR: number, outerR: number, height: number): THREE.LatheGeometry {
  const halfH = height / 2;
  const bevel = Math.min(height * 0.22, (outerR - innerR) * 0.25);
  const pts = [
    new THREE.Vector2(innerR, -halfH),
    new THREE.Vector2(outerR - bevel, -halfH),
    new THREE.Vector2(outerR, -halfH + bevel),
    new THREE.Vector2(outerR, halfH - bevel),
    new THREE.Vector2(outerR - bevel, halfH),
    new THREE.Vector2(innerR, halfH),
    new THREE.Vector2(innerR, -halfH),
  ];
  return new THREE.LatheGeometry(pts, 48);
}

/**
 * Builds a beveled regular polygon ExtrudeGeometry (for Blender-style chassis/stators)
 */
function createBeveledHexGeometry(radius: number, depth: number, sides = 6): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  for (let i = 0; i < sides; i++) {
    const a = (i / sides) * Math.PI * 2;
    const x = Math.cos(a) * radius;
    const y = Math.sin(a) * radius;
    if (i === 0) shape.moveTo(x, y);
    else shape.lineTo(x, y);
  }
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: radius * 0.08,
    bevelThickness: depth * 0.22,
  });
  geo.center();
  return geo;
}

/**
 * Blender-Grade Multi-Part Synapse-Core Assembly
 */
export function buildSynapseCoreAssembly(): {
  root: THREE.Group;
  hitMesh: THREE.Mesh;
  plasmaMat: THREE.ShaderMaterial;
  statorUpper: THREE.Group;
  statorLower: THREE.Group;
  outerCage: THREE.Mesh;
} {
  const root = new THREE.Group();
  const titanium = createTitaniumMaterial(0x1e293b);
  const darkChrome = createTitaniumMaterial(0x0f172a);

  // 1. Inner GLSL Plasma Heart
  const plasmaMat = createPlasmaCoreMaterial('#22d3ee');
  const hitMesh = new THREE.Mesh(new THREE.SphereGeometry(0.95, 48, 48), plasmaMat);
  root.add(hitMesh);

  // 2. Machined Equatorial Lathe Collar
  const eqCollar = new THREE.Mesh(createMachinedCollarGeometry(1.12, 1.28, 0.22), titanium);
  root.add(eqCollar);

  // 3. Upper & Lower Beveled Hex Stator Rings with Radial Bolts
  const buildStator = (yOffset: number) => {
    const g = new THREE.Group();
    g.position.y = yOffset;
    const ring = new THREE.Mesh(createMachinedCollarGeometry(0.78, 0.94, 0.14), darkChrome);
    g.add(ring);

    const boltGeo = new THREE.CylinderGeometry(0.035, 0.035, 0.2, 8);
    const boltMat = new THREE.MeshStandardMaterial({
      color: 0x22d3ee,
      emissive: 0x22d3ee,
      emissiveIntensity: 1.1,
    });
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      const bolt = new THREE.Mesh(boltGeo, boltMat);
      bolt.position.set(Math.cos(a) * 0.86, 0, Math.sin(a) * 0.86);
      g.add(bolt);
    }
    return g;
  };

  const statorUpper = buildStator(0.95);
  const statorLower = buildStator(-0.95);
  root.add(statorUpper, statorLower);

  // 4. Outer Geodesic Wireframe Containment Cage
  const outerCage = new THREE.Mesh(
    new THREE.IcosahedronGeometry(1.52, 1),
    new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      wireframe: true,
      transparent: true,
      opacity: 0.26,
    })
  );
  root.add(outerCage);

  return { root, hitMesh, plasmaMat, statorUpper, statorLower, outerCage };
}

/**
 * Blender-Grade Multi-Part Agent Construct
 */
export function buildAgentConstruct(colorHex: string, isSelected: boolean): {
  root: THREE.Group;
  hitMesh: THREE.Mesh;
  finGroup: THREE.Group;
} {
  const root = new THREE.Group();
  const col = new THREE.Color(colorHex);
  const titanium = createTitaniumMaterial(0x162033);

  // 1. Beveled Hexagonal Armored Chassis
  const chassis = new THREE.Mesh(
    createBeveledHexGeometry(isSelected ? 0.44 : 0.36, 0.22, 6),
    titanium
  );
  chassis.rotation.x = Math.PI / 2;
  root.add(chassis);

  // 2. Glowing Inner Energy Crystal (Raycast Target)
  const hitMesh = new THREE.Mesh(
    new THREE.OctahedronGeometry(isSelected ? 0.34 : 0.28, 1),
    new THREE.MeshPhysicalMaterial({
      color: col,
      emissive: col,
      emissiveIntensity: isSelected ? 1.55 : 0.95,
      roughness: 0.12,
      metalness: 0.2,
      clearcoat: 1.0,
    })
  );
  root.add(hitMesh);

  // 3. Upper & Lower Machined Sensor Collars
  const collarGeo = createMachinedCollarGeometry(0.24, 0.32, 0.08);
  const topCollar = new THREE.Mesh(collarGeo, titanium);
  topCollar.position.y = 0.26;
  const botCollar = new THREE.Mesh(collarGeo, titanium);
  botCollar.position.y = -0.26;
  root.add(topCollar, botCollar);

  // 4. Rotating Sensor Fins
  const finGroup = new THREE.Group();
  const finGeo = new THREE.BoxGeometry(0.05, 0.34, 0.14);
  const finMat = new THREE.MeshStandardMaterial({
    color: col,
    emissive: col,
    emissiveIntensity: 0.7,
    metalness: 0.8,
    roughness: 0.2,
  });
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2;
    const fin = new THREE.Mesh(finGeo, finMat);
    fin.position.set(Math.cos(a) * 0.48, 0, Math.sin(a) * 0.48);
    fin.rotation.y = -a;
    finGroup.add(fin);
  }
  root.add(finGroup);

  return { root, hitMesh, finGroup };
}

/**
 * Blender-Grade Orbital Satellite Relay (for Planetary Globe Mode)
 */
export function buildSatelliteRelay(accentHex = '#22d3ee'): THREE.Group {
  const sat = new THREE.Group();
  const titanium = createTitaniumMaterial(0x334155);
  const panelMat = new THREE.MeshPhysicalMaterial({
    color: 0x0ea5e9,
    emissive: 0x0369a1,
    emissiveIntensity: 0.45,
    metalness: 0.85,
    roughness: 0.18,
    clearcoat: 0.9,
  });

  const bus = new THREE.Mesh(createBeveledHexGeometry(0.11, 0.16, 6), titanium);
  sat.add(bus);

  const wingGeo = new THREE.BoxGeometry(0.42, 0.012, 0.12);
  const leftWing = new THREE.Mesh(wingGeo, panelMat);
  leftWing.position.x = -0.32;
  const rightWing = new THREE.Mesh(wingGeo, panelMat);
  rightWing.position.x = 0.32;
  sat.add(leftWing, rightWing);

  const dish = new THREE.Mesh(
    new THREE.ConeGeometry(0.06, 0.06, 16, 1, true),
    new THREE.MeshStandardMaterial({
      color: new THREE.Color(accentHex),
      emissive: new THREE.Color(accentHex),
      emissiveIntensity: 0.9,
      side: THREE.DoubleSide,
    })
  );
  dish.position.y = -0.11;
  sat.add(dish);

  return sat;
}

/**
 * Blender-Grade Causal Prism Node (for Causal 3D DAG Mode)
 */
export function buildCausalNodeAssembly(colorHex: string, impactScore: number): {
  root: THREE.Group;
  hitMesh: THREE.Mesh;
  bracketRing: THREE.Mesh;
} {
  const root = new THREE.Group();
  const col = new THREE.Color(colorHex);
  const scale = 0.78 + impactScore * 0.45;
  root.scale.setScalar(scale);

  const hitMesh = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.42, 0),
    new THREE.MeshPhysicalMaterial({
      color: 0x0f172a,
      emissive: col,
      emissiveIntensity: 1.05,
      metalness: 0.35,
      roughness: 0.15,
      clearcoat: 1.0,
    })
  );
  root.add(hitMesh);

  const bracketRing = new THREE.Mesh(
    createMachinedCollarGeometry(0.48, 0.56, 0.08),
    createTitaniumMaterial(0x1e293b)
  );
  bracketRing.rotation.x = 0.4;
  root.add(bracketRing);

  return { root, hitMesh, bracketRing };
}
