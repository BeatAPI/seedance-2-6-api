import crypto from 'node:crypto';

const BASE_URL = (process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/+$/, '');
const MODEL = process.env.BEATAPI_MODEL || 'seedance-2.6';
const API_KEY = process.env.BEATAPI_API_KEY;

if (!API_KEY) {
  console.error('Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys');
  process.exit(1);
}

const payload = {
  model: MODEL,
  prompt: 'Tracking shot of a peregrine falcon gliding over sunlit terracotta rooftops at golden hour, realistic wind foley.',
  duration: 5,
  resolution: '720p',
  aspect_ratio: '16:9',
  generate_audio: true,
  task_type: 'auto',
};

const createRes = await fetch(`${BASE_URL}/v1/videos/tasks`, {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${API_KEY}`,
    'Content-Type': 'application/json',
    'Idempotency-Key': crypto.randomUUID(),
  },
  body: JSON.stringify(payload),
});
const created = await createRes.json();
if (!createRes.ok) throw new Error(JSON.stringify(created));

const taskId = created.data.id;
console.log('Created task:', taskId);

const deadline = Date.now() + 600_000;
while (true) {
  if (Date.now() > deadline) throw new Error('Polling timed out: ' + taskId);
  const pollRes = await fetch(`${BASE_URL}/v1/tasks/${taskId}`, {
    headers: { Authorization: `Bearer ${API_KEY}` },
  });
  const polled = await pollRes.json();
  if (!pollRes.ok || !polled.data) throw new Error('Poll failed: HTTP ' + pollRes.status);
  const task = polled.data;
  console.log('Status:', task.status);
  if (['succeeded', 'failed', 'canceled'].includes(task.status)) {
    console.log(JSON.stringify(task, null, 2));
    break;
  }
  await new Promise((r) => setTimeout(r, (task.poll_after_seconds || 6) * 1000));
}
