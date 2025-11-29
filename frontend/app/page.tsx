import Link from "next/link";

export default function HomePage() {
  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-8 px-4 py-10 md:flex-row md:items-stretch">
      <section className="np-panel flex-1 p-8 md:p-10">
        <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-white/5 px-3 py-1 text-xs uppercase tracking-[0.25em] text-np-red">
          <span className="h-1.5 w-1.5 rounded-full bg-np-red" />
          <span>Nash Paints AI Assistant</span>
        </div>
        <h1 className="mb-4 text-3xl font-black tracking-tight text-white md:text-4xl">
          Choose the{" "}
          <span className="text-np-red">perfect paint</span>{" "}
          for every surface.
        </h1>
        <p className="mb-8 max-w-xl text-sm text-neutral-200 md:text-base">
          Chat with a Nash Paints consultant, explore our Decorative, Industrial,
          Automotive, Woodline and Accessories ranges, and instantly preview
          colour concepts on your own photos.
        </p>
        <div className="flex flex-col gap-4 md:flex-row">
          <Link href="/chat" className="np-button-primary text-center">
            Ask The Paint Assistant
          </Link>
          <Link
            href="/repaint"
            className="rounded-full border border-white/20 px-6 py-3 text-center text-sm font-semibold text-white hover:bg-white/5"
          >
            Try Virtual Paint Preview
          </Link>
        </div>
        <div className="mt-8 grid grid-cols-2 gap-4 text-xs text-neutral-300 md:grid-cols-3">
          <div>
            <p className="font-semibold text-white">Coverage guidance</p>
            <p>Estimate litres from 10–12 m²/L coverage.</p>
          </div>
          <div>
            <p className="font-semibold text-white">Finish expertise</p>
            <p>Matt, silk, gloss and specialist coatings.</p>
          </div>
          <div>
            <p className="font-semibold text-white">Primer matching</p>
            <p>Systems for plaster, metal, wood & more.</p>
          </div>
        </div>
      </section>
      <section className="flex-1 space-y-4">
        <div className="np-panel h-full p-6">
          <h2 className="mb-4 text-sm font-semibold uppercase tracking-[0.22em] text-np-red">
            Quick actions
          </h2>
          <div className="grid gap-4 text-sm">
            <Link href="/products" className="rounded-lg bg-white/5 p-4 hover:bg-white/10">
              <p className="font-semibold text-white">Browse Nash Paints catalogue</p>
              <p className="text-xs text-neutral-300">
                Search by surface, finish, colour or application area.
              </p>
            </Link>
            <Link href="/chat" className="rounded-lg bg-white/5 p-4 hover:bg-white/10">
              <p className="font-semibold text-white">Ask for a full paint system</p>
              <p className="text-xs text-neutral-300">
                Get primer, undercoat and topcoat recommendations in one go.
              </p>
            </Link>
            <Link href="/repaint" className="rounded-lg bg-white/5 p-4 hover:bg-white/10">
              <p className="font-semibold text-white">Upload a house or car photo</p>
              <p className="text-xs text-neutral-300">
                See AI-powered virtual repaints with Nash Paints colours.
              </p>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}


