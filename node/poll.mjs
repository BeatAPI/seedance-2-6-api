/**
 * Poll any existing BeatAPI task ID until succeeded / failed / canceled.
 * Usage: BEATAPI_API_KEY=sk-... node node/poll.mjs <task_id>
 */
const BASE_URL = (process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/+$/, '');
const API_KEY = process.env.BEATAPI_API_KEY;
const taskId = process.argv[2];

if (!API_KEY || !taskId) {
  console.error('Usage: BEATAPI_API_KEY=sk-... node node/poll.mjs <task_id>');
  process.exit(1);
}

while (true) {
  const res = await fetch(`${BASE_URL}/v1/tasks/${encodeURIComponent(taskId)}`, {
    headers: { Authorization: `Bearer ${API_KEY}` },
  });
  const body = await res.json();
  if (!res.ok) throw new Error(JSON.stringify(body));
  const task = body.data;
  console.log(`[${new Date().toISOString()}] status=${task.status}`);
  if (['succeeded', 'failed', 'canceled'].includes(task.status)) {
    console.log(JSON.stringify(task, null, 2));
    break;
  }
  await new Promise((r) => setTimeout(r, Math.max(4, Number(task.poll_after_seconds) || 6) * 1000));
}
