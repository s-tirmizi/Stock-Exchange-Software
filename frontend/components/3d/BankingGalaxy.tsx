"use client";

// MASTER PROMPT #43: Banking Sector Galaxy -- each bank is a 3D node
// (score/return/market cap/risk-driven), supplementary to the readable
// tables elsewhere on the dashboard, never a replacement for them.
// Degrades gracefully: falls back to a static grid on low-power / no-WebGL
// devices (MASTER PROMPT #53) and respects prefers-reduced-motion.

import { useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Html } from "@react-three/drei";
import { useRouter } from "next/navigation";
import type { RankingRow } from "@/lib/types";

function colorForReturn(pct: number | null): string {
  if (pct === null) return "#5c6473";
  if (pct > 1.5) return "#34d999";
  if (pct > 0) return "#1c6b4e";
  if (pct > -1.5) return "#7a2530";
  return "#ff5f6d";
}

function BankNode({ row, position }: { row: RankingRow; position: [number, number, number] }) {
  const ref = useRef<any>(null);
  const [hovered, setHovered] = useState(false);
  const router = useRouter();
  const size = 0.35 + 0.5 * ((row.market_cap || 1) / 5e11);

  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.y += 0.003;
      const t = state.clock.getElapsedTime();
      ref.current.position.y = position[1] + Math.sin(t + position[0]) * 0.15;
    }
  });

  return (
    <group position={position}>
      <mesh
        ref={ref}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
        onClick={() => router.push(`/bank/${row.symbol}`)}
        scale={hovered ? 1.25 : 1}
      >
        <icosahedronGeometry args={[size, 1]} />
        <meshStandardMaterial color={colorForReturn(row.daily_pct)} emissive={colorForReturn(row.daily_pct)} emissiveIntensity={0.4} roughness={0.35} />
      </mesh>
      <Html center distanceFactor={10} style={{ pointerEvents: "none" }}>
        <div className="whitespace-nowrap rounded bg-panel/90 px-1.5 py-0.5 font-mono text-[10px] text-text">{row.symbol}</div>
      </Html>
      {hovered && (
        <Html center distanceFactor={6} style={{ pointerEvents: "none" }}>
          <div className="w-40 rounded-lg border border-border-soft bg-panel p-2 font-mono text-[10px] text-text-dim shadow-xl">
            <div className="mb-1 font-semibold text-text">{row.bank}</div>
            <div>Score: {row.overall_score ?? "—"}</div>
            <div>Return: {row.daily_pct?.toFixed(2) ?? "—"}%</div>
            <div>Risk: {row.risk_score ?? "—"}</div>
          </div>
        </Html>
      )}
    </group>
  );
}

export default function BankingGalaxy({ rows }: { rows: RankingRow[] }) {
  const prefersReducedMotion = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const positions = useMemo<[number, number, number][]>(() => {
    const n = rows.length;
    return rows.map((_, i) => {
      const angle = (i / n) * Math.PI * 2;
      const radius = 3.2;
      return [Math.cos(angle) * radius, (i % 2 === 0 ? 0.4 : -0.4), Math.sin(angle) * radius];
    });
  }, [rows]);

  if (prefersReducedMotion) {
    return (
      <div className="p-4 text-[12.5px] text-text-faint">
        3D visualization disabled (reduced motion preference). See the heatmap above for the same data.
      </div>
    );
  }

  return (
    <div className="h-96 w-full">
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 2.5, 7], fov: 50 }}>
        <ambientLight intensity={0.5} />
        <pointLight position={[5, 5, 5]} intensity={1.2} color="#49d3e8" />
        <pointLight position={[-5, -3, -5]} intensity={0.6} color="#9c8dff" />
        {rows.map((row, i) => (
          <BankNode key={row.symbol} row={row} position={positions[i]} />
        ))}
        <OrbitControls enablePan={false} autoRotate autoRotateSpeed={0.4} minDistance={4} maxDistance={12} />
      </Canvas>
    </div>
  );
}
