// This optional camera consumes the driving exercise's state. It has no simulation clock.
import * as THREE from "three";

function createCockpit(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "low-power" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(57, 1, .06, 240);
  scene.add(camera);
  scene.fog = new THREE.FogExp2(0xd9dac3, .008);
  const shapes = {
    box: new THREE.BoxGeometry(), pine: new THREE.ConeGeometry(1, 1, 8),
    cylinder: new THREE.CylinderGeometry(1, 1, 1, 12), rock: new THREE.IcosahedronGeometry(1, 0),
    round: new THREE.IcosahedronGeometry(1, 1), disc: new THREE.CircleGeometry(1, 48),
  };
  const materials = new Map();
  const textures = [];
  const geometries = new Set(Object.values(shapes));
  function material(color, unlit = false) {
    const key = color + (unlit ? "-flat" : "-lit");
    if (!materials.has(key)) {
      materials.set(key, unlit ? new THREE.MeshBasicMaterial({ color }) : new THREE.MeshLambertMaterial({ color, flatShading: true }));
    }
    return materials.get(key);
  }
  function mesh(parent, geometry, surface, x, y, z, width = 1, height = 1, depth = 1) {
    const model = new THREE.Mesh(geometry, surface);
    model.position.set(x, y, z);
    model.scale.set(width, height, depth);
    parent.add(model);
    return model;
  }
  function box(parent, color, x, y, z, w, h, d) {
    return mesh(parent, shapes.box, material(color), x, y, z, w, h, d);
  }
  function texture(width, height, draw) {
    const image = document.createElement("canvas");
    image.width = width;
    image.height = height;
    draw(image.getContext("2d"), width, height);
    const map = new THREE.CanvasTexture(image);
    map.colorSpace = THREE.SRGBColorSpace;
    textures.push(map);
    return map;
  }
  scene.background = texture(4, 256, (ctx, w, h) => {
    const sky = ctx.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, "#87c6d6"); sky.addColorStop(.55, "#e8e4c9"); sky.addColorStop(1, "#f2caa8");
    ctx.fillStyle = sky; ctx.fillRect(0, 0, w, h);
  });
  scene.add(new THREE.HemisphereLight(0xfff4dd, 0xb6c0a0, 2));
  const sun = new THREE.DirectionalLight(0xffe4b4, 2.1);
  sun.position.set(-28, 42, 18);
  scene.add(sun);
  const sundisc = mesh(scene, shapes.disc, material(0xffdfa1, true), -44, 28, -140, 11, 11, 1);
  sundisc.material.fog = false;

  const hills = [
    [-110, 22, -119, 66, 37], [-67, 11, -132, 69, 27], [-28, 16, -125, 50, 34],
    [23, 13, -128, 58, 28], [57, 20, -133, 56, 43], [104, 15, -125, 70, 34],
    [-58, 4, -91, 46, 18], [46, 5, -96, 40, 17], [82, 8, -95, 50, 22],
  ];
  hills.forEach(([x, y, z, w, h], i) => {
    const hill = mesh(scene, shapes.rock, material(i < 6 ? 0x789d99 : 0x809a77), x, y - 10, z, w, h * .65, 18);
    hill.rotation.y = i * .9;
  });
  box(scene, 0x9db67c, 0, -.36, -70, 310, .5, 320);
  box(scene, 0xc2ad82, 0, -.085, -65, 10.2, .13, 200);
  box(scene, 0x485354, 0, -.025, -65, 8.2, .08, 200);
  [-3.92, 3.92].forEach(x => box(scene, 0xf0eada, x, .024, -65, .11, .018, 200));

  // Only this short, repeating stretch moves. Trees and markings share draw calls.
  const roadside = new THREE.Group();
  scene.add(roadside);
  const batches = new Map();
  function instance(shape, color, x, y, z, w, h, d, turn = 0) {
    const key = shape + "-" + color;
    if (!batches.has(key)) batches.set(key, { shape, color, transforms: [] });
    batches.get(key).transforms.push([x, y, z, w, h, d, turn]);
  }
  for (let tile = -1; tile <= 3; tile++) {
    const origin = -tile * 64;
    for (let j = 0; j < 8; j++) {
      instance("box", 0xf2e3ad, 0, .03, origin - j * 8, .14, .025, 3.8);
    }
    for (const side of [-1, 1]) {
      for (let j = 0; j < 5; j++) {
        const z = origin - j * 12.8 - (side === 1 ? 6 : 0);
        instance("box", 0xf4edd5, side * 5.05, .47, z, .15, .94, .18);
        instance("box", 0xb85034, side * 5.05, .74, z + .095, .13, .13, .02);
        const x = side * (8 + (j * 7 + side + 2) % 6);
        const height = 3.5 + (j * 3 + side + 2) % 4;
        instance("round", 0x839866, x + .7, -.1, z - 2.8, 2.1, .06, 1.35, -.35);
        instance("cylinder", 0x775d42, x, .72, z - 2, .22, 1.5, .22);
        if ((j + side) % 3 === 0) {
          instance("round", 0x779966, x, height * .52, z - 2, 1.55, height * .35, 1.35, j);
          instance("rock", 0x9db66d, x + .6, height * .6, z - 1.9, 1.1, height * .28, 1.2, j);
        } else {
          instance("pine", 0x437764, x, height * .44, z - 2, 1.45, height * .64, 1.45, j);
          instance("pine", 0x668d70, x, height * .69, z - 2, 1.06, height * .56, 1.06, j);
        }
        instance("rock", 0x809467, side * (15 + j % 3), .25, z + 3, 1.5, .55, 1.1, j);
      }
    }
  }
  const transform = new THREE.Object3D();
  for (const { shape, color, transforms } of batches.values()) {
    const group = new THREE.InstancedMesh(shapes[shape], material(color), transforms.length);
    transforms.forEach(([x, y, z, w, h, d, turn], i) => {
      transform.position.set(x, y, z); transform.scale.set(w, h, d); transform.rotation.y = turn;
      transform.updateMatrix(); group.setMatrixAt(i, transform.matrix);
    });
    group.computeBoundingSphere();
    roadside.add(group);
  }

  // The ice-cream stop comes into reach near the end of the errand.
  const shop = new THREE.Group();
  shop.position.x = 7.9;
  shop.rotation.y = -.28;
  scene.add(shop);
  box(shop, 0xd99e80, 0, .14, 0, 6.5, .28, 5.2);
  box(shop, 0xffe7c0, 0, 1.6, 0, 4.2, 2.9, 3.1);
  box(shop, 0x307b78, 0, 1.65, 1.59, 3.4, 1.1, .12);
  box(shop, 0xf7c2a2, 0, .97, 1.78, 3.75, .16, .5);
  box(shop, 0xe88b73, 0, 3.15, 0, 4.6, .26, 3.4);
  for (let i = 0; i < 9; i++) {
    const awning = box(shop, i % 2 ? 0xffefcd : 0xd75b49, (i - 4) * .49, 2.58, 1.94, .5, .18, 1.04);
    awning.rotation.x = .16;
  }
  function cone(parent, x, y, z, scale) {
    const cornet = mesh(parent, shapes.pine, material(0xc68b50), x, y, z, .42 * scale, 1.03 * scale, .42 * scale);
    cornet.rotation.z = Math.PI;
    mesh(parent, shapes.round, material(0xf4a999), x, y + .6 * scale, z, .5 * scale, .48 * scale, .5 * scale);
    mesh(parent, shapes.round, material(0xffe7bd), x + .03 * scale, y + 1.02 * scale, z, .36 * scale, .39 * scale, .36 * scale);
  }
  cone(shop, 0, 4.05, 0, 1.55);
  const signMap = texture(256, 64, () => {});
  const signMaterial = new THREE.MeshBasicMaterial({ map: signMap });
  materials.set("shop-sign", signMaterial);
  const signGeom = new THREE.PlaneGeometry(3.55, .86);
  geometries.add(signGeom);
  mesh(shop, signGeom, signMaterial, 0, 3.27, 1.73);
  let lastShop;
  function sign(name) {
    const label = name || "Scoops";
    if (lastShop === label) return;
    lastShop = label;
    const ctx = signMap.image.getContext("2d");
    ctx.fillStyle = "#274c49"; ctx.fillRect(0, 0, 256, 64);
    ctx.fillStyle = "#fff0ce"; ctx.font = "bold 36px system-ui"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(label.toUpperCase(), 128, 33); signMap.needsUpdate = true;
  }

  function buildObstacle(symbol) {
    const object = new THREE.Group();
    if (symbol === "🦌") {
      const fur = material(0xa76e44);
      mesh(object, shapes.round, fur, 0, .91, 0, .81, .34, .32);
      const neck = mesh(object, shapes.round, fur, .57, 1.27, 0, .22, .45, .2);
      neck.rotation.z = -.4;
      mesh(object, shapes.round, fur, .79, 1.6, .01, .32, .17, .17);
      for (const x of [-.48, .4]) for (const z of [-.16, .16]) box(object, 0x664731, x, .39, z, .12, .8, .12);
      for (const z of [-.12, .12]) {
        const antler = box(object, 0x5f4735, .72, 1.88, z, .06, .52, .06);
        antler.rotation.z = -.38;
        box(object, 0x5f4735, .66, 1.94, z, .19, .055, .055);
      }
      object.rotation.y = -.22;
    } else if (symbol === "🛻") {
      box(object, 0x386d70, 0, .73, 0, 1.7, .61, 3.15);
      box(object, 0x679ca4, 0, 1.27, -.42, 1.52, .56, 1.35);
      box(object, 0xb7d9d6, 0, 1.37, .27, 1.26, .31, .025);
      box(object, 0x2f4d4b, 0, 1.04, .87, 1.31, .09, 1.06);
      [-.64, .64].forEach(x => box(object, 0xec765d, x, .78, 1.59, .3, .17, .05));
      for (const x of [-.8, .8]) for (const z of [-.94, .94]) {
        const wheel = mesh(object, shapes.cylinder, material(0x253334), x, .34, z, .35, .19, .35);
        wheel.rotation.z = Math.PI / 2;
      }
    } else if (symbol === "🍦") {
      cone(object, 0, 1.03, 0, 1.5);
    } else {
      for (const x of [-.65, .65]) {
        box(object, 0x3d4642, x, .06, 0, .65, .12, .65);
        mesh(object, shapes.pine, material(0xe6773b), x, .48, 0, .31, .86, .31);
        mesh(object, shapes.cylinder, material(0xffe7bc), x, .49, 0, .17, .15, .17);
      }
      box(object, 0xffdcaa, 0, .69, .12, 1.76, .27, .16);
      for (const x of [-.62, -.17, .28, .72]) {
        const stripe = box(object, 0xcb5433, x, .69, .21, .16, .28, .017);
        stripe.rotation.z = -.29;
      }
    }
    scene.add(object);
    return object;
  }
  const pools = new Map();

  // Camera-local dashboard and wheel stay in frame at phone and desktop aspect ratios.
  const trim = new THREE.Group();
  camera.add(trim);
  const hoodShape = new THREE.BufferGeometry();
  hoodShape.setAttribute("position", new THREE.Float32BufferAttribute([
    -1.5,-.75,-.92, 1.5,-.75,-.92, 1.1,-.57,-2.25,
    -1.5,-.75,-.92, 1.1,-.57,-2.25, -1.1,-.57,-2.25,
  ], 3));
  geometries.add(hoodShape);
  const hoodMat = material(0xcb5036, true);
  hoodMat.side = THREE.DoubleSide;
  mesh(trim, hoodShape, hoodMat, 0, 0, 0);
  for (const side of [-1, 1]) {
    const fender = new THREE.BufferGeometry();
    fender.setAttribute("position", new THREE.Float32BufferAttribute([
      side * 1.5, -.745, -.92, side * 1.09, -.568, -2.25, side * .91, -.56, -2.19,
      side * 1.5, -.745, -.92, side * .91, -.56, -2.19, side * 1.2, -.727, -.92,
    ], 3));
    geometries.add(fender);
    const surface = material(side < 0 ? 0xe0734f : 0xab4131, true);
    surface.side = THREE.DoubleSide;
    mesh(trim, fender, surface, 0, 0, 0);
  }
  const paint = material(0xffe7b7, true);
  paint.side = THREE.DoubleSide;
  mesh(trim, hoodShape, paint, 0, .004, 0, .075, 1, 1);
  const dashMat = material(0x203231, true);
  mesh(trim, shapes.box, dashMat, 0, -.61, -.91, 3.2, .35, .34);
  mesh(trim, shapes.box, material(0x58716a, true), 0, -.433, -.98, 3.15, .018, .13);
  for (const side of [-1, 1]) {
    for (let i = 0; i < 5; i++) {
      mesh(trim, shapes.box, dashMat, side * (.36 + i * .035), -.422, -.995, .022, .006, .057);
    }
  }
  const wheelPivot = new THREE.Group();
  wheelPivot.scale.setScalar(.84);
  camera.add(wheelPivot);
  const rubber = material(0x192826, true);
  const rim = new THREE.TorusGeometry(.16, .018, 8, 40);
  geometries.add(rim);
  mesh(wheelPivot, rim, rubber, 0, 0, 0);
  const wheelMetal = material(0x8d9c8d, true);
  for (const angle of [Math.PI / 2, -Math.PI / 2, Math.PI]) {
    const spoke = mesh(wheelPivot, shapes.box, wheelMetal, -Math.sin(angle) * .068, Math.cos(angle) * .068, 0, .015, .14, .014);
    spoke.rotation.z = angle;
  }
  mesh(wheelPivot, shapes.round, dashMat, 0, 0, .014, .061, .05, .02);
  const dial = new THREE.Group();
  camera.add(dial);
  const dialTexture = texture(128,128,(ctx,w,h) => {
    ctx.translate(w/2,h/2); ctx.fillStyle="#eee8d3"; ctx.beginPath(); ctx.arc(0,0,62,0,Math.PI*2); ctx.fill();
    ctx.strokeStyle="#405451"; ctx.lineWidth=5;
    for(let i=0;i<=10;i++){const a=(.73+i*.154)*Math.PI;ctx.beginPath();ctx.moveTo(Math.cos(a)*45,Math.sin(a)*45);ctx.lineTo(Math.cos(a)*54,Math.sin(a)*54);ctx.stroke();}
  });
  const dialMat = new THREE.MeshBasicMaterial({ map: dialTexture, transparent: true });
  materials.set("dial",dialMat);
  mesh(dial, shapes.disc, dialMat, 0, 0, 0, .069, .069, .069);
  const needlePivot = new THREE.Group(); dial.add(needlePivot);
  mesh(needlePivot, shapes.box, material(0xc64e37,true), 0, .021, .002, .006, .045, .003);

  let lastWidth = 0, lastHeight = 0, eyeX;
  const laneCenter = lane => lane === 0 ? -1.94 : 1.94;
  function draw(state, dt = 0) {
    const width = canvas.clientWidth, height = canvas.clientHeight;
    if (!width || !height) return;
    if (width !== lastWidth || height !== lastHeight) {
      lastWidth = width; lastHeight = height;
      renderer.setSize(width, height, false);
      camera.aspect = width / height; camera.updateProjectionMatrix();
      trim.scale.x = camera.aspect / 1.85;
      wheelPivot.position.set(-.12 * camera.aspect, -.31, -.72);
      dial.position.set(.012 * camera.aspect, -.297, -.745);
    }
    const target = laneCenter(state.lane);
    eyeX = eyeX === undefined || !dt || state.reducedMotion ? target : THREE.MathUtils.lerp(eyeX, target, 1 - Math.exp(-dt * 12));
    camera.position.set(eyeX, 1.54, 0);
    camera.rotation.x = -.035;
    wheelPivot.rotation.z = THREE.MathUtils.clamp((eyeX - target) * .17, -.38, .38);
    needlePivot.rotation.z = THREE.MathUtils.lerp(2.35, -2.35, state.speed);
    // Automatic delivery takes a short trip to the nearby stand. The other
    // levels cover the full course at the same speed as the oncoming hazards.
    const tripLength = state.level === 5 ? 18 : 250;
    roadside.position.z = state.reducedMotion ? 0 : (state.distance / 100 * tripLength) % 64;
    const journey = state.level === 5 && state.reducedMotion && state.distance < 100 ? 0 : state.distance;
    shop.position.z = -10 - (1 - journey / 100) * tripLength;
    sign(state.destination);
    const used = new Map();
    for (const hazard of state.obstacles) {
      const symbol = hazard.symbol;
      if (!pools.has(symbol)) pools.set(symbol, []);
      const pool = pools.get(symbol), index = used.get(symbol) || 0;
      if (index === pool.length) pool.push(buildObstacle(symbol));
      const object = pool[index];
      object.position.set(laneCenter(hazard.lane), 0, -(hazard.x - state.carX) * .61 - 1.1);
      object.visible = true;
      used.set(symbol, index + 1);
    }
    for (const [symbol, pool] of pools) {
      for (let i = used.get(symbol) || 0; i < pool.length; i++) pool[i].visible = false;
    }
    renderer.render(scene, camera);
  }
  function dispose() {
    roadside.traverse(object => { if (object.isInstancedMesh) object.dispose(); });
    for (const geometry of geometries) geometry.dispose();
    for (const surface of materials.values()) surface.dispose();
    for (const map of textures) map.dispose();
    renderer.dispose();
  }
  return { draw, dispose };
}

// A classic-script event works in the Writing Room's isolated preview frame, too.
document.currentScript.dispatchEvent(new CustomEvent("driving-view-ready", { detail: createCockpit }));
