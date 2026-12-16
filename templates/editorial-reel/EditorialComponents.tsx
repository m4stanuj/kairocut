import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export const SAFE_ZONE_9X16 = {
  width: 1080,
  height: 1920,
  topMarginPx: 250,
  bottomMarginPx: 420,
} as const;

export const PaperCanvas: React.FC<{
  children: React.ReactNode;
  tint?: string;
}> = ({ children, tint = "#f2efe9" }) => (
  <div
    style={{
      width: "100%",
      height: "100%",
      backgroundColor: tint,
      backgroundImage:
        "radial-gradient(circle at 50% 45%, rgba(255,255,255,0.45) 0%, rgba(0,0,0,0.08) 100%)",
      position: "relative",
      overflow: "hidden",
      fontFamily: "Inter, system-ui, sans-serif",
      color: "#141414",
    }}
  >
    {children}
  </div>
);

export const KineticCounter: React.FC<{
  target: number;
  prefix?: string;
  suffix?: string;
  startFrame?: number;
  durationFrames?: number;
}> = ({ target, prefix = "$", suffix = "", startFrame = 0, durationFrames = 24 }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(
    frame - startFrame,
    [0, durationFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  const eased = 1 - Math.pow(1 - progress, 3);
  const current = Math.round(target * eased).toLocaleString("en-US");
  return (
    <span style={{ fontSize: 112, fontWeight: 900, letterSpacing: "-0.03em" }}>
      {prefix}
      {current}
      {suffix}
    </span>
  );
};

export const RedHighlightText: React.FC<{
  text: string;
  startFrame?: number;
  color?: string;
}> = ({ text, startFrame = 0, color = "#dc2626" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const widthPct = spring({ frame: frame - startFrame, fps, config: { damping: 18 } }) * 100;
  return (
    <span style={{ position: "relative", display: "inline-block", padding: "4px 16px" }}>
      <span
        style={{
          position: "absolute",
          inset: 0,
          width: `${Math.min(100, Math.max(0, widthPct))}%`,
          backgroundColor: color,
          zIndex: 0,
        }}
      />
      <span
        style={{
          position: "relative",
          zIndex: 1,
          color: "#ffffff",
          fontFamily: "Georgia, serif",
          fontStyle: "italic",
          fontWeight: 700,
        }}
      >
        {text}
      </span>
    </span>
  );
};

export const CurvedArrow: React.FC<{
  startFrame?: number;
  stroke?: string;
}> = ({ startFrame = 0, stroke = "#141414" }) => {
  const frame = useCurrentFrame();
  const dashOffset = interpolate(frame - startFrame, [0, 18], [220, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <svg width="200" height="90" viewBox="0 0 200 90" fill="none">
      <path
        d="M12 68 Q 95 8, 178 44"
        stroke={stroke}
        strokeWidth="5"
        strokeLinecap="round"
        strokeDasharray="220"
        strokeDashoffset={dashOffset}
      />
      <path
        d="M164 30 L182 45 L160 54"
        stroke={stroke}
        strokeWidth="5"
        strokeLinecap="round"
        strokeLinejoin="round"
        opacity={dashOffset < 25 ? 1 : 0}
      />
    </svg>
  );
};

export const WordPillCaption: React.FC<{
  text: string;
}> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      left: 64,
      right: 64,
      bottom: SAFE_ZONE_9X16.bottomMarginPx + 40,
      display: "flex",
      justifyContent: "center",
    }}
  >
    <span
      style={{
        backgroundColor: "rgba(15, 15, 18, 0.88)",
        color: "#ffffff",
        padding: "12px 26px",
        borderRadius: 12,
        fontSize: 44,
        fontWeight: 800,
        letterSpacing: "-0.01em",
        boxShadow: "0 8px 24px rgba(0,0,0,0.28)",
      }}
    >
      {text}
    </span>
  </div>
);
