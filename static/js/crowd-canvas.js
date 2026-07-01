(function () {
  'use strict';

  const canvas = document.getElementById('crowd-canvas');
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (prefersReducedMotion) return;

  const rows = 15;
  const cols = 7;

  const stage = { width: 0, height: 0 };
  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  const crowd = [];

  // ── UTILS ──────────────────────────────────────────
  const randomRange = (min, max) => min + Math.random() * (max - min);

  const randomIndex = (array) => (randomRange(0, array.length) | 0);

  const removeFromArray = (array, i) => array.splice(i, 1)[0];

  const removeItemFromArray = (array, item) =>
    removeFromArray(array, array.indexOf(item));

  const removeRandomFromArray = (array) =>
    removeFromArray(array, randomIndex(array));

  const getRandomFromArray = (array) => array[randomIndex(array)];

  // ── TWEEN FACTORIES ────────────────────────────────
  const resetPeep = (peep) => {
    const direction = Math.random() > 0.5 ? 1 : -1;
    // Offset peeps vertically to spread them out across the bottom of the hero section
    const offsetY = 100 - 250 * gsap.parseEase("power2.in")(Math.random());
    const startY = stage.height - peep.height + offsetY;
    let startX, endX;

    if (direction === 1) {
      startX = -peep.width;
      endX = stage.width;
      peep.scaleX = 1;
    } else {
      startX = stage.width + peep.width;
      endX = 0;
      peep.scaleX = -1;
    }

    peep.x = startX;
    peep.y = startY;
    peep.anchorY = startY;

    return { startX, startY, endX };
  };

  const normalWalk = (peep, props) => {
    const { startX, startY, endX } = props;
    const xDuration = 10;
    const yDuration = 0.25;

    const tl = gsap.timeline();
    tl.timeScale(randomRange(0.5, 1.5));
    tl.to(peep, { duration: xDuration, x: endX, ease: "none" }, 0);
    tl.to(
      peep,
      {
        duration: yDuration,
        repeat: xDuration / yDuration,
        yoyo: true,
        y: startY - 10,
      },
      0,
    );

    return tl;
  };

  const walks = [normalWalk];

  // ── FACTORY ────────────────────────────────────────
  const createPeep = (image, rect) => {
    const peep = {
      image,
      rect,
      width: rect[2],
      height: rect[3],
      x: 0,
      y: 0,
      anchorY: 0,
      scaleX: 1,
      walk: null,
      setRect(rect) {
        peep.rect = rect;
        peep.width = rect[2];
        peep.height = rect[3];
      },
      render(context) {
        context.save();
        context.translate(peep.x, peep.y);
        context.scale(peep.scaleX, 1);
        context.drawImage(
          peep.image,
          peep.rect[0],
          peep.rect[1],
          peep.rect[2],
          peep.rect[3],
          0,
          0,
          peep.width,
          peep.height,
        );
        context.restore();
      },
    };

    peep.setRect(rect);
    return peep;
  };

  // ── MAIN ───────────────────────────────────────────
  const img = document.createElement("img");
  const allPeeps = [];
  const availablePeeps = [];

  const createPeeps = () => {
    const { naturalWidth: width, naturalHeight: height } = img;
    const total = rows * cols;
    const rectWidth = width / rows;
    const rectHeight = height / cols;

    for (let i = 0; i < total; i++) {
      allPeeps.push(
        createPeep(img, [
          (i % rows) * rectWidth,
          ((i / rows) | 0) * rectHeight,
          rectWidth,
          rectHeight,
        ]),
      );
    }
  };

  const initCrowd = () => {
    while (availablePeeps.length) {
      const peep = addPeepToCrowd();
      peep.walk.progress(Math.random());
    }
  };

  const addPeepToCrowd = () => {
    const peep = removeRandomFromArray(availablePeeps);
    const walk = getRandomFromArray(walks)(
      peep,
      resetPeep(peep),
    ).eventCallback("onComplete", () => {
      removePeepFromCrowd(peep);
      addPeepToCrowd();
    });

    peep.walk = walk;
    crowd.push(peep);
    crowd.sort((a, b) => a.anchorY - b.anchorY);

    return peep;
  };

  const removePeepFromCrowd = (peep) => {
    removeItemFromArray(crowd, peep);
    availablePeeps.push(peep);
  };

  const render = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.save();
    ctx.scale(dpr, dpr);
    crowd.forEach((peep) => peep.render(ctx));
    ctx.restore();
  };

  const resize = () => {
    if (!canvas) return;
    if (allPeeps.length === 0) return;

    stage.width = canvas.clientWidth;
    stage.height = canvas.clientHeight;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = stage.width * dpr;
    canvas.height = stage.height * dpr;

    crowd.forEach((peep) => peep.walk?.kill());
    crowd.length = 0;
    availablePeeps.length = 0;
    availablePeeps.push(...allPeeps);

    initCrowd();
  };

  const init = () => {
    createPeeps();
    resize();
    gsap.ticker.add(render);
  };

  // ── IMAGE LOAD (with cancellation guard) ──────────
  let cancelled = false;

  img.onload = () => {
    if (cancelled) return;
    init();
  };
  img.onerror = () => {
    console.error("Failed to load sprite sheet:", img.src);
  };
  // Path matching your static folder organization in Flask
  img.src = "/static/images/businessman.png"; // Stays within the provided static assets

  const handleResize = () => resize();
  window.addEventListener("resize", handleResize);

  window.addEventListener('beforeunload', () => {
    cancelled = true;
    window.removeEventListener("resize", handleResize);
    gsap.ticker.remove(render);
    crowd.forEach((peep) => peep.walk?.kill());
  });
})();
