import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import {
  CausalGraphDAG,
  NeuromorphicInferResponse,
} from '../api/client';
import { NodeTooltipInfo, SceneMode, SWARM_AGENTS } from '../types/scene';
import {
  buildAgentConstruct,
  buildCausalNodeAssembly,
  buildSatelliteRelay,
  buildSynapseCoreAssembly,
  createAtmosphereMaterial,
  createTitaniumMaterial,
} from '../three/blenderObjects';

interface ThreeCanvasProps {
  mode: SceneMode;
  autoRotate: boolean;
  resetSignal: number;
  pulseSignal: number;
  lastSentiment?: string;
  causalData: CausalGraphDAG | null;
  geoData: Record<string, unknown> | null;
  snnData: NeuromorphicInferResponse | null;
  selectedNodeId: string | null;
  onHoverNode: (info: NodeTooltipInfo | null) => void;
  onSelectNode: (id: string | null) => void;
  onFpsUpdate?: (fps: number, frameMs: number) => void;
}

function createGlowTexture(innerColor: string, outerColor: string): THREE.CanvasTexture {
  const size = 128;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d')!;
  const grad = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grad.addColorStop(0, innerColor);
  grad.addColorStop(0.35, outerColor);
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return tex;
}

function latLonToVector3(lat: number, lon: number, radius: number): THREE.Vector3 {
  const phi = (90 - lat) * (Math.PI / 180);
  const theta = (lon + 180) * (Math.PI / 180);
  const x = -(radius * Math.sin(phi) * Math.cos(theta));
  const z = radius * Math.sin(phi) * Math.sin(theta);
  const y = radius * Math.cos(phi);
  return new THREE.Vector3(x, y, z);
}

export const ThreeCanvas: React.FC<ThreeCanvasProps> = ({
  mode,
  autoRotate,
  resetSignal,
  pulseSignal,
  lastSentiment,
  causalData,
  geoData,
  snnData,
  selectedNodeId,
  onHoverNode,
  onSelectNode,
  onFpsUpdate,
}) => {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const controlsRef = useRef<OrbitControls | null>(null);
  const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
  const burstRef = useRef<number>(0);
  const autoRotateRef = useRef<boolean>(autoRotate);
  autoRotateRef.current = autoRotate;

  useEffect(() => {
    if (pulseSignal > 0) {
      burstRef.current = 1.0;
    }
  }, [pulseSignal]);

  useEffect(() => {
    if (resetSignal > 0 && cameraRef.current && controlsRef.current) {
      cameraRef.current.position.set(0, 3.4, 11.5);
      controlsRef.current.target.set(0, 0, 0);
      controlsRef.current.update();
    }
  }, [resetSignal]);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const width = container.clientWidth;
    const height = container.clientHeight;

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x04060d, 0.028);

    const camera = new THREE.PerspectiveCamera(46, width / height, 0.1, 150);
    camera.position.set(0, 3.4, 11.5);
    cameraRef.current = camera;

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.1;
    container.appendChild(renderer.domElement);

    // Blender-Grade Studio PBR IBL Environment
    const pmremGenerator = new THREE.PMREMGenerator(renderer);
    const envTexture = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = envTexture;
    scene.environmentIntensity = 0.65;

    // Post-Processing Selective HDR Bloom Pipeline
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));
    const bloomPass = new UnrealBloomPass(
      new THREE.Vector2(width, height),
      0.52, // strength
      0.42, // radius
      0.72  // threshold
    );
    composer.addPass(bloomPass);
    composer.addPass(new OutputPass());

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.055;
    controls.minDistance = 5;
    controls.maxDistance = 24;
    controls.autoRotate = autoRotateRef.current;
    controls.autoRotateSpeed = 0.55;
    controlsRef.current = controls;

    // Studio Key / Rim Lighting
    const ambientLight = new THREE.AmbientLight(0x94a3b8, 0.55);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight(0xe0f2fe, 1.8);
    keyLight.position.set(8, 12, 8);
    scene.add(keyLight);

    const cyanLight = new THREE.PointLight(0x22d3ee, 3.0, 35);
    cyanLight.position.set(6, 7, 6);
    scene.add(cyanLight);

    const violetLight = new THREE.PointLight(0xa855f7, 2.6, 35);
    violetLight.position.set(-7, -4, -6);
    scene.add(violetLight);

    const glowTexCyan = createGlowTexture('rgba(34,211,238,0.9)', 'rgba(34,211,238,0.16)');

    // Ambient Neural Dust Field
    const starCount = 1600;
    const starGeo = new THREE.BufferGeometry();
    const starPositions = new Float32Array(starCount * 3);
    const starColors = new Float32Array(starCount * 3);
    const palette = [
      new THREE.Color('#22d3ee'),
      new THREE.Color('#818cf8'),
      new THREE.Color('#a855f7'),
      new THREE.Color('#e2e8f0'),
    ];
    for (let i = 0; i < starCount; i++) {
      const r = 13 + Math.random() * 34;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      starPositions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      starPositions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      starPositions[i * 3 + 2] = r * Math.cos(phi);
      const col = palette[i % palette.length];
      starColors[i * 3] = col.r;
      starColors[i * 3 + 1] = col.g;
      starColors[i * 3 + 2] = col.b;
    }
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
    starGeo.setAttribute('color', new THREE.BufferAttribute(starColors, 3));
    const starField = new THREE.Points(
      starGeo,
      new THREE.PointsMaterial({
        size: 0.11,
        vertexColors: true,
        transparent: true,
        opacity: 0.68,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    scene.add(starField);

    // Subtle Architectural Floor Grid
    const gridHelper = new THREE.GridHelper(32, 32, 0x1e293b, 0x0f172a);
    gridHelper.position.y = -4.2;
    (gridHelper.material as THREE.Material).transparent = true;
    (gridHelper.material as THREE.Material).opacity = 0.4;
    scene.add(gridHelper);

    const stageGroup = new THREE.Group();
    scene.add(stageGroup);

    const interactiveMeshes: THREE.Object3D[] = [];
    const animators: Array<(t: number, dt: number) => void> = [];

    // =========================================================================
    // SCENE 1: BLENDER-GRADE NEURAL SWARM CORE (v7.0)
    // =========================================================================
    if (mode === 'swarm') {
      const core = buildSynapseCoreAssembly();
      core.hitMesh.userData = {
        id: 'Synapse-Core',
        title: 'Synapse-Core Master Orchestrator',
        subtitle: 'Event-Driven State Graph • 6 Specialized Agents',
        metricLabel: 'Orchestrator',
        metricValue: 'v7.0 / v10.0',
        color: '#22d3ee',
      };
      stageGroup.add(core.root);
      interactiveMeshes.push(core.hitMesh);

      const coreSprite = new THREE.Sprite(
        new THREE.SpriteMaterial({
          map: glowTexCyan,
          transparent: true,
          opacity: 0.5,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
        })
      );
      coreSprite.scale.set(5.4, 5.4, 1);
      stageGroup.add(coreSprite);

      // Precision Gyro Rings
      const ringConfigs = [
        { r: 2.25, tiltX: 0.62, tiltZ: 0.2, color: 0x22d3ee, speed: 0.42 },
        { r: 2.68, tiltX: -0.72, tiltZ: 0.5, color: 0x818cf8, speed: -0.32 },
        { r: 4.6, tiltX: Math.PI / 2, tiltZ: 0, color: 0x334155, speed: 0.08 },
      ];
      const rings: Array<{ mesh: THREE.Mesh; speed: number }> = [];
      ringConfigs.forEach((rc) => {
        const rMesh = new THREE.Mesh(
          new THREE.TorusGeometry(rc.r, 0.016, 12, 120),
          new THREE.MeshBasicMaterial({
            color: rc.color,
            transparent: true,
            opacity: rc.r > 4 ? 0.35 : 0.65,
          })
        );
        rMesh.rotation.x = rc.tiltX;
        rMesh.rotation.z = rc.tiltZ;
        stageGroup.add(rMesh);
        rings.push({ mesh: rMesh, speed: rc.speed });
      });

      const agentNodes: Array<{
        root: THREE.Group;
        finGroup: THREE.Group;
        curve: THREE.QuadraticBezierCurve3;
        pulse: THREE.Mesh;
        offset: number;
        basePos: THREE.Vector3;
      }> = [];

      SWARM_AGENTS.forEach((agent, idx) => {
        const angle = (idx / SWARM_AGENTS.length) * Math.PI * 2;
        const radius = 4.6;
        const yOffset = Math.sin(idx * 1.4) * 1.15;
        const pos = new THREE.Vector3(Math.cos(angle) * radius, yOffset, Math.sin(angle) * radius);

        const isSelected = selectedNodeId === agent.id;
        const construct = buildAgentConstruct(agent.color, isSelected);
        construct.root.position.copy(pos);
        construct.hitMesh.userData = { ...agent };
        stageGroup.add(construct.root);
        interactiveMeshes.push(construct.hitMesh);

        // Curved Data Conduit
        const mid = pos.clone().multiplyScalar(0.5).add(new THREE.Vector3(0, 0.95, 0));
        const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 0, 0), mid, pos);
        const tube = new THREE.Mesh(
          new THREE.TubeGeometry(curve, 36, 0.018, 8, false),
          new THREE.MeshBasicMaterial({
            color: new THREE.Color(agent.color),
            transparent: true,
            opacity: 0.36,
          })
        );
        stageGroup.add(tube);

        const pulse = new THREE.Mesh(
          new THREE.SphereGeometry(0.085, 12, 12),
          new THREE.MeshBasicMaterial({ color: 0xffffff })
        );
        stageGroup.add(pulse);

        agentNodes.push({
          root: construct.root,
          finGroup: construct.finGroup,
          curve,
          pulse,
          offset: idx / SWARM_AGENTS.length,
          basePos: pos,
        });
      });

      animators.push((t, dt) => {
        const sentimentColor =
          lastSentiment === 'Negative'
            ? 0xfb7185
            : lastSentiment === 'Positive'
            ? 0x34d399
            : 0x22d3ee;
        core.plasmaMat.uniforms.uTime.value = t;
        core.plasmaMat.uniforms.uColor.value.lerp(new THREE.Color(sentimentColor), 0.05);

        core.statorUpper.rotation.y = t * 0.55;
        core.statorLower.rotation.y = -t * 0.55;
        core.outerCage.rotation.y = -t * 0.2;
        core.outerCage.rotation.z = t * 0.14;

        const burstScale = 1 + burstRef.current * 0.25;
        core.root.scale.setScalar(burstScale);
        coreSprite.scale.setScalar(5.4 * (1 + burstRef.current * 0.45));
        burstRef.current = Math.max(0, burstRef.current - dt * 1.4);

        rings.forEach((r) => {
          r.mesh.rotation.z += dt * r.speed;
        });

        agentNodes.forEach((an, i) => {
          an.root.position.y = an.basePos.y + Math.sin(t * 1.5 + i) * 0.18;
          an.finGroup.rotation.y = t * 1.1;

          const speed = 0.36 + burstRef.current * 1.15;
          const u = (t * speed + an.offset) % 1;
          an.curve.getPointAt(u, an.pulse.position);
          an.pulse.scale.setScalar(1 + burstRef.current * 1.25);
        });
      });
    }

    // =========================================================================
    // SCENE 2: PLANETARY INTELLIGENCE GLOBE (v6.0 / v10.0)
    // =========================================================================
    if (mode === 'globe') {
      const globeGroup = new THREE.Group();
      stageGroup.add(globeGroup);

      const radius = 3.1;
      const earthMesh = new THREE.Mesh(
        new THREE.SphereGeometry(radius, 64, 64),
        new THREE.MeshPhysicalMaterial({
          color: 0x061024,
          emissive: 0x081b38,
          emissiveIntensity: 0.55,
          roughness: 0.42,
          metalness: 0.45,
          clearcoat: 0.6,
        })
      );
      globeGroup.add(earthMesh);

      const wireMesh = new THREE.Mesh(
        new THREE.SphereGeometry(radius + 0.025, 32, 32),
        new THREE.MeshBasicMaterial({
          color: 0x22d3ee,
          wireframe: true,
          transparent: true,
          opacity: 0.14,
        })
      );
      globeGroup.add(wireMesh);

      // Custom GLSL Fresnel Atmosphere Shell
      const atmosMesh = new THREE.Mesh(
        new THREE.SphereGeometry(radius * 1.14, 48, 48),
        createAtmosphereMaterial('#22d3ee')
      );
      globeGroup.add(atmosMesh);

      // Orbital Tracks + Blender-Grade Satellites
      const orbit1Group = new THREE.Group();
      orbit1Group.rotation.x = 1.15;
      orbit1Group.rotation.y = 0.4;
      orbit1Group.add(
        new THREE.Mesh(
          new THREE.TorusGeometry(4.2, 0.014, 8, 120),
          new THREE.MeshBasicMaterial({ color: 0x818cf8, transparent: true, opacity: 0.42 })
        )
      );
      const sat1 = buildSatelliteRelay('#22d3ee');
      sat1.position.set(4.2, 0, 0);
      orbit1Group.add(sat1);
      globeGroup.add(orbit1Group);

      const orbit2Group = new THREE.Group();
      orbit2Group.rotation.x = -0.85;
      orbit2Group.rotation.y = -0.3;
      orbit2Group.add(
        new THREE.Mesh(
          new THREE.TorusGeometry(4.65, 0.012, 8, 120),
          new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.3 })
        )
      );
      const sat2 = buildSatelliteRelay('#a855f7');
      sat2.position.set(-4.65, 0, 0);
      orbit2Group.add(sat2);
      globeGroup.add(orbit2Group);

      const rawClusters = (geoData?.clusters as Array<Record<string, unknown>>) || [];
      const hubs =
        rawClusters.length > 0
          ? rawClusters.map((c, idx) => ({
              id: `geo_${idx}`,
              title: String(c.city || c.region || `Region ${idx + 1}`),
              subtitle: String(c.dominant_issue || 'Live Sentiment Telemetry'),
              lat: Number(c.lat ?? 37.77),
              lon: Number(c.lon ?? -122.41),
              score: Number(c.sentiment_score ?? -0.2),
              volume: Number(c.event_count ?? 140),
            }))
          : [
              { id: 'sf', title: 'San Francisco Hub', subtitle: 'SaaS & AI Early Adopters', lat: 37.77, lon: -122.41, score: 0.62, volume: 420 },
              { id: 'ny', title: 'New York Metro', subtitle: 'FinTech & Enterprise Billing', lat: 40.71, lon: -74.0, score: -0.38, volume: 510 },
              { id: 'ldn', title: 'London EMEA', subtitle: 'Logistics & Checkout SLA', lat: 51.5, lon: -0.12, score: -0.18, volume: 310 },
              { id: 'fra', title: 'Frankfurt EU', subtitle: 'GDPR & PQC Compliance', lat: 50.11, lon: 8.68, score: 0.74, volume: 240 },
              { id: 'sgp', title: 'Singapore APAC', subtitle: 'Port Congestion Sensitivity', lat: 1.35, lon: 103.81, score: -0.55, volume: 390 },
              { id: 'tyo', title: 'Tokyo Core', subtitle: 'Hardware & Spatial UX', lat: 35.67, lon: 139.65, score: 0.81, volume: 295 },
              { id: 'syd', title: 'Sydney South', subtitle: 'Retail Fulfillment', lat: -33.86, lon: 151.2, score: 0.44, volume: 185 },
              { id: 'gru', title: 'São Paulo LATAM', subtitle: 'Payment Gateway Latency', lat: -23.55, lon: -46.63, score: -0.29, volume: 260 },
            ];

      hubs.forEach((hub) => {
        const surfacePos = latLonToVector3(hub.lat, hub.lon, radius);
        const normal = surfacePos.clone().normalize();
        const colHex = hub.score >= 0.2 ? '#34d399' : hub.score <= -0.25 ? '#fb7185' : '#fbbf24';
        const col = new THREE.Color(colHex);
        const spikeHeight = 0.5 + Math.min(1.15, hub.volume / 500);

        const beacon = new THREE.Mesh(
          new THREE.CylinderGeometry(0.032, 0.07, spikeHeight, 12),
          new THREE.MeshStandardMaterial({
            color: col,
            emissive: col,
            emissiveIntensity: 1.15,
          })
        );
        beacon.position.copy(surfacePos).addScaledVector(normal, spikeHeight / 2);
        beacon.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), normal);
        beacon.userData = {
          id: hub.id,
          title: hub.title,
          subtitle: hub.subtitle,
          metricLabel: 'Sentiment',
          metricValue: `${hub.score >= 0 ? '+' : ''}${hub.score.toFixed(2)} (${hub.volume} evts)`,
          color: colHex,
        };
        globeGroup.add(beacon);
        interactiveMeshes.push(beacon);

        const tip = new THREE.Mesh(
          new THREE.SphereGeometry(0.085, 12, 12),
          new THREE.MeshBasicMaterial({ color: 0xffffff })
        );
        tip.position.copy(surfacePos).addScaledVector(normal, spikeHeight);
        globeGroup.add(tip);
      });

      animators.push((t, dt) => {
        globeGroup.rotation.y += dt * 0.14;
        orbit1Group.rotation.z = t * 0.35;
        orbit2Group.rotation.z = -t * 0.25;
      });
    }

    // =========================================================================
    // SCENE 3: CAUSAL 3D KNOWLEDGE GRAPH (v6.0 / v9.0)
    // =========================================================================
    if (mode === 'causal') {
      const nodes = causalData?.nodes?.length
        ? causalData.nodes
        : [
            { id: 'n1', label: 'Port Congestion', type: 'RootCause', impact_score: 0.92 },
            { id: 'n2', label: 'Carrier Delay >48h', type: 'Mechanism', impact_score: 0.84 },
            { id: 'n3', label: 'Damaged Packaging', type: 'Mechanism', impact_score: 0.68 },
            { id: 'n4', label: 'Support Queue Spike', type: 'Symptom', impact_score: 0.75 },
            { id: 'n5', label: 'Negative ABSA Surge', type: 'Signal', impact_score: 0.88 },
            { id: 'n6', label: 'Enterprise Churn Risk', type: 'Outcome', impact_score: 0.95 },
          ];
      const edges = causalData?.edges?.length
        ? causalData.edges
        : [
            { source: 'n1', target: 'n2', weight: 0.89, label: 'causes' },
            { source: 'n1', target: 'n3', weight: 0.54, label: 'contributes' },
            { source: 'n2', target: 'n4', weight: 0.81, label: 'triggers' },
            { source: 'n3', target: 'n5', weight: 0.76, label: 'drives' },
            { source: 'n4', target: 'n5', weight: 0.85, label: 'amplifies' },
            { source: 'n5', target: 'n6', weight: 0.93, label: 'predicts' },
          ];

      const posMap = new Map<string, THREE.Vector3>();
      const assemblies: Array<{ hitMesh: THREE.Mesh; bracketRing: THREE.Mesh }> = [];

      nodes.forEach((node, idx) => {
        const angle = (idx / nodes.length) * Math.PI * 2;
        const x = (idx - (nodes.length - 1) / 2) * 1.95;
        const y = Math.sin(angle * 1.5) * 1.65;
        const z = Math.cos(angle * 1.5) * 1.95;
        const pos = new THREE.Vector3(x, y, z);
        posMap.set(node.id, pos);

        const colHex =
          node.impact_score > 0.85
            ? '#fb7185'
            : node.impact_score > 0.7
            ? '#fbbf24'
            : '#22d3ee';

        const nodeAsm = buildCausalNodeAssembly(colHex, node.impact_score);
        nodeAsm.root.position.copy(pos);
        nodeAsm.hitMesh.userData = {
          id: node.id,
          title: node.label,
          subtitle: `Causal Layer: ${node.type}`,
          metricLabel: 'Causal Impact',
          metricValue: `${(node.impact_score * 100).toFixed(0)}%`,
          color: colHex,
        };
        stageGroup.add(nodeAsm.root);
        interactiveMeshes.push(nodeAsm.hitMesh);
        assemblies.push({ hitMesh: nodeAsm.hitMesh, bracketRing: nodeAsm.bracketRing });
      });

      const edgePackets: Array<{ curve: THREE.QuadraticBezierCurve3; mesh: THREE.Mesh; offset: number }> = [];
      edges.forEach((edge, idx) => {
        const src = posMap.get(edge.source);
        const dst = posMap.get(edge.target);
        if (!src || !dst) return;
        const mid = src.clone().add(dst).multiplyScalar(0.5).add(new THREE.Vector3(0, 0.75, 0));
        const curve = new THREE.QuadraticBezierCurve3(src, mid, dst);
        stageGroup.add(
          new THREE.Mesh(
            new THREE.TubeGeometry(curve, 24, 0.022, 8, false),
            new THREE.MeshBasicMaterial({ color: 0x818cf8, transparent: true, opacity: 0.45 })
          )
        );

        const pkt = new THREE.Mesh(
          new THREE.SphereGeometry(0.085, 10, 10),
          new THREE.MeshBasicMaterial({ color: 0x22d3ee })
        );
        stageGroup.add(pkt);
        edgePackets.push({ curve, mesh: pkt, offset: idx * 0.21 });
      });

      animators.push((t) => {
        assemblies.forEach((a, i) => {
          a.hitMesh.rotation.y = t * 0.5 + i;
          a.bracketRing.rotation.z = -t * 0.7 + i;
        });
        edgePackets.forEach((ep) => {
          const u = (t * 0.45 + ep.offset) % 1;
          ep.curve.getPointAt(u, ep.mesh.position);
        });
      });
    }

    // =========================================================================
    // SCENE 4: NEUROMORPHIC SNN LATTICE (v10.0)
    // =========================================================================
    if (mode === 'neuromorphic') {
      const neurons: THREE.Mesh[] = [];
      const cols = 4;
      const rows = 4;
      const layers = 3;
      const spacing = 1.65;
      const titanium = createTitaniumMaterial(0x1e293b);

      const snnColorHex =
        snnData?.sentiment_label === 'Negative'
          ? '#fb7185'
          : snnData?.sentiment_label === 'Positive'
          ? '#34d399'
          : '#a855f7';

      for (let z = 0; z < layers; z++) {
        for (let y = 0; y < rows; y++) {
          for (let x = 0; x < cols; x++) {
            const px = (x - (cols - 1) / 2) * spacing;
            const py = (y - (rows - 1) / 2) * spacing * 0.8;
            const pz = (z - (layers - 1) / 2) * spacing * 1.25;

            const nGroup = new THREE.Group();
            nGroup.position.set(px, py, pz);

            const soma = new THREE.Mesh(
              new THREE.IcosahedronGeometry(0.18, 1),
              new THREE.MeshPhysicalMaterial({
                color: 0x0f172a,
                emissive: new THREE.Color(snnColorHex),
                emissiveIntensity: 0.75,
                roughness: 0.2,
                metalness: 0.4,
                clearcoat: 0.9,
              })
            );
            soma.userData = {
              id: `snn_${x}_${y}_${z}`,
              title: `LIF Neuron [${x},${y},${z}]`,
              subtitle: `Leaky Integrate-and-Fire Layer ${z + 1}`,
              metricLabel: 'Firing Rate',
              metricValue: snnData ? `${snnData.firing_rate_hz.toFixed(1)} Hz` : '100.0 Hz',
              color: snnColorHex,
            };
            nGroup.add(soma);

            const collar = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.018, 8, 24), titanium);
            collar.rotation.x = Math.PI / 2;
            nGroup.add(collar);

            stageGroup.add(nGroup);
            interactiveMeshes.push(soma);
            neurons.push(soma);
          }
        }
      }

      const linePositions: number[] = [];
      for (let i = 0; i < neurons.length; i++) {
        for (let j = i + 1; j < neurons.length; j++) {
          const p1 = neurons[i].parent!.position;
          const p2 = neurons[j].parent!.position;
          if (p1.distanceTo(p2) < 2.2) {
            linePositions.push(p1.x, p1.y, p1.z, p2.x, p2.y, p2.z);
          }
        }
      }
      const lineGeo = new THREE.BufferGeometry();
      lineGeo.setAttribute('position', new THREE.Float32BufferAttribute(linePositions, 3));
      stageGroup.add(
        new THREE.LineSegments(
          lineGeo,
          new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.22 })
        )
      );

      const trajectory = snnData?.membrane_trajectory?.length
        ? snnData.membrane_trajectory
        : [-68, -62, -55, 30, -70, -64, -52, 30];

      animators.push((t) => {
        neurons.forEach((n, idx) => {
          const waveIdx = Math.floor((t * 8 + idx * 1.5) % trajectory.length);
          const mv = trajectory[waveIdx] ?? -65;
          const norm = Math.max(0, Math.min(1, (mv + 70) / 100));
          const mat = n.material as THREE.MeshPhysicalMaterial;
          mat.emissiveIntensity = 0.4 + norm * 1.65;
          n.parent!.scale.setScalar(0.88 + norm * 0.42);
        });
      });
    }

    // Raycasting
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2(-999, -999);

    const handlePointerMove = (e: PointerEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(interactiveMeshes, false);
      if (hits.length > 0) {
        const ud = hits[0].object.userData;
        renderer.domElement.style.cursor = 'pointer';
        onHoverNode({
          id: ud.id,
          title: ud.title,
          subtitle: ud.subtitle,
          metricLabel: ud.metricLabel,
          metricValue: ud.metricValue,
          color: ud.color || '#22d3ee',
          x: e.clientX,
          y: e.clientY,
        });
      } else {
        renderer.domElement.style.cursor = 'grab';
        onHoverNode(null);
      }
    };

    const handleClick = (e: MouseEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(interactiveMeshes, false);
      if (hits.length > 0) {
        onSelectNode(hits[0].object.userData.id);
      } else {
        onSelectNode(null);
      }
    };

    renderer.domElement.addEventListener('pointermove', handlePointerMove);
    renderer.domElement.addEventListener('click', handleClick);

    const handleResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
      composer.setSize(w, h);
    };
    window.addEventListener('resize', handleResize);

    // 60 FPS Render Loop + Telemetry
    let rafId = 0;
    const clock = new THREE.Clock();
    let frameCount = 0;
    let fpsAccum = 0;

    const animate = () => {
      rafId = requestAnimationFrame(animate);
      const dt = Math.min(clock.getDelta(), 0.05);
      const elapsed = clock.elapsedTime;

      frameCount++;
      fpsAccum += dt;
      if (fpsAccum >= 0.5 && onFpsUpdate) {
        const fps = Math.round(frameCount / fpsAccum);
        const frameMs = Number(((fpsAccum / frameCount) * 1000).toFixed(1));
        onFpsUpdate(fps, frameMs);
        frameCount = 0;
        fpsAccum = 0;
      }

      controls.autoRotate = autoRotateRef.current;
      controls.update();

      starField.rotation.y = elapsed * 0.015;
      animators.forEach((fn) => fn(elapsed, dt));

      composer.render();
    };
    animate();

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', handleResize);
      renderer.domElement.removeEventListener('pointermove', handlePointerMove);
      renderer.domElement.removeEventListener('click', handleClick);
      controls.dispose();
      composer.dispose();
      pmremGenerator.dispose();
      envTexture.dispose();
      renderer.dispose();
      if (container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
    };
  }, [mode, causalData, geoData, snnData, selectedNodeId, lastSentiment]);

  return <div ref={mountRef} className="canvas-layer" />;
};
