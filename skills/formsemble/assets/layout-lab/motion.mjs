// Optional enhancement for a mounted lab. The host supplies its own GSAP.
export function enhancePrint(root, gsap, ScrollTrigger) {
  gsap.registerPlugin(ScrollTrigger);
  const media = gsap.matchMedia();
  const sheet = root.querySelector("canvas");
  const mount = root.querySelector(".mount");
  const toggle = root.querySelector(".frame");
  const layout = root.querySelector(".switch");

  media.add("(prefers-reduced-motion: no-preference)", () => {
    const frame = gsap.timeline({ paused: true });
    frame.fromTo(sheet, { "--size": 1, "--frame": "0px" }, {
      "--size": 0.92, "--frame": "10px", ease: "power2.out", duration: 0.32,
    });
    const isFramed = () => toggle.getAttribute("aria-pressed") === "true";
    frame.progress(isFramed() ? 1 : 0);
    function syncFrame() {
      // Toggle the existing timeline at its current playhead, even mid-flight.
      if (isFramed()) frame.play();
      else frame.reverse();
    }
    toggle.addEventListener("click", syncFrame);

    // Entrance follows the sheet as it enters the viewport. Native scrolling,
    // the controls and the file export have no dependency on scroll progress.
    const entrance = gsap.fromTo(mount, { y: 16 }, {
      y: 0,
      ease: "none",
      scrollTrigger: { trigger: mount, start: "top bottom", end: "top 35%", scrub: true },
    });
    const refresh = () => entrance.scrollTrigger.refresh();
    layout.addEventListener("change", refresh);
    return () => {
      toggle.removeEventListener("click", syncFrame);
      layout.removeEventListener("change", refresh);
    };
  });
  return () => media.revert();
}
