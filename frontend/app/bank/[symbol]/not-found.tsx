import Link from "next/link";

export default function NotFound() {
  return (
    <div className="flex h-[60vh] flex-col items-center justify-center gap-3 text-center">
      <h1 className="font-display text-2xl font-bold">Unknown Symbol</h1>
      <p className="max-w-md text-[13px] text-text-dim">
        This symbol is not part of the PSX Commercial Banks universe currently returned by the active data provider.
      </p>
      <Link href="/banks" className="rounded bg-cyan/15 px-4 py-2 text-[12.5px] font-medium text-cyan hover:bg-cyan/25">
        Back to Banks
      </Link>
    </div>
  );
}
