import { parseWeek, readWeek } from '../../../../lib/week-data.mjs';

export const dynamic = 'force-dynamic';

const headers = { 'Cache-Control': 'no-store' };

function errorResponse(error, status) {
  return Response.json({ error }, { status, headers });
}

export async function GET(_request, { params }) {
  const week = parseWeek((await params).week);
  if (week === null) return errorResponse('invalid_week', 400);

  const result = await readWeek(week);
  switch (result.status) {
    case 'ready':
      return Response.json(result.outcome, { headers });
    case 'unpublished':
      return errorResponse('unpublished_week', 404);
    case 'invalid-artifact':
      return errorResponse('invalid_artifact', 500);
    default:
      return errorResponse('data_unavailable', 500);
  }
}
