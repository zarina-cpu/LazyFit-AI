"use client";

import { useEffect, useRef } from "react";

export default function SlowLoopVideo({ src, poster, label, className }) {
  const ref = useRef(null);

  useEffect(() => {
    const node = ref.current;
    if (!node) return;
    node.playbackRate = 0.8;
  }, [src]);

  return (
    <video
      ref={ref}
      className={className}
      src={src}
      poster={poster}
      autoPlay
      muted
      loop
      playsInline
      aria-label={label}
    />
  );
}
