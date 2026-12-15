import { NextRequest, NextResponse } from "next/server";
import { getAdminDb } from "@/lib/firebase/server";

export const dynamic = "force-dynamic";

/**
 * Diagnostik push AZANUSA — hanya untuk pemilik aplikasi (CRON_SECRET).
 *
 * GET /api/notifications/status?secret=xxxx
 * atau header: Authorization: Bearer xxxx
 *
 * Menjawab: berapa perangkat terdaftar, berapa aktif, berapa yang dinonaktifkan
 * server karena token mati, dan ringkasan alasannya. Berguna memastikan
 * deadlock "push aktif di UI tapi tidak pernah menerima pengingat" sudah pulih.
 * Token tidak pernah dikembalikan (tidak disimpan/dicetak di jawaban ini).
 */
function unauthorized(message: string, status = 403) {
  return NextResponse.json({ ok: false, error: message }, { status });
}

export async function GET(req: NextRequest) {
  const secret = process.env.CRON_SECRET;
  if (!secret) {
    return unauthorized("CRON_SECRET belum dikonfigurasi di server", 503);
  }
  const provided =
    req.nextUrl.searchParams.get("secret") ??
    (req.headers.get("authorization") ?? "").replace(/^Bearer\s+/i, "");
  if (!provided || provided !== secret) {
    return unauthorized("Secret tidak valid");
  }

  const db = await getAdminDb();
  if (!db) return unauthorized("Firebase Admin belum dikonfigurasi", 503);

  const snap = await db.collection("users").limit(1000).get();
  let enabled = 0;
  let disabled = 0;
  let disabledNoReason = 0;
  let missingToken = 0;
  let missingLocation = 0;
  let withLastNotified = 0;
  const reasons = new Map<string, number>();

  for (const d of snap.docs) {
    const u = d.data() as {
      pushEnabled?: boolean;
      pushToken?: string;
      pushDisabledReason?: string;
      location?: { code?: string };
      lastNotified?: Record<string, unknown>;
    };
    if (u.pushEnabled === true) enabled++;
    else disabled++;
    if (u.pushEnabled !== true && !u.pushDisabledReason) disabledNoReason++;
    if (!u.pushToken) missingToken++;
    if (!u.location?.code) missingLocation++;
    if (u.lastNotified && Object.keys(u.lastNotified).length > 0) withLastNotified++;
    if (u.pushDisabledReason) {
      reasons.set(u.pushDisabledReason, (reasons.get(u.pushDisabledReason) ?? 0) + 1);
    }
  }

  return NextResponse.json({
    ok: true,
    at: new Date().toISOString(),
    total: snap.size,
    enabled,
    disabled,
    disabledNoReason,
    missingToken,
    missingLocation,
    withLastNotified,
    disableReasons: Object.fromEntries(reasons),
  });
}
