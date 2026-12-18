/**
 * Zero-dependency strictly typed TypeScript client for LIVE Seedance 2.6 & Seedance 2.6 Flash via BeatAPI.
 * Works in Node.js 20+, Deno, Bun, Next.js Route Handlers, and Cloudflare Workers.
 */

export type Seedance26Model =
  | 'seedance-2.6'
  | 'seedance-2.6-flash'
  | 'seedance-2.5'
  | 'seedance-2.5-flash'
  | 'happywan';

export interface CreateSeedance26Request {
  model?: Seedance26Model | string;
  prompt: string;
  /** Seedance 2.6 supports 720p/1080p/4K; 2.6 Flash supports 720p/1080p; 480p is for 2.5/happywan baselines. */
  resolution?: '480p' | '720p' | '1080p' | '4K';
  /** Omit or pass "adaptive" when task_type is "edit" or "extend". */
  aspect_ratio?: 'adaptive' | '21:9' | '16:9' | '4:3' | '1:1' | '3:4' | '9:16';
  /** Integer 4-30 (omit when task_type is "edit"; 4-45 for happywan). */
  duration?: number;
  /** 1-2 public HTTPS URLs (first frame or first+last frames). Cannot combine with reference_* fields. */
  images?: string[];
  /** Up to 30 for seedance-2.6, 10 for seedance-2.6-flash. */
  reference_images?: string[];
  /** Up to 10 for seedance-2.6, 5 for seedance-2.6-flash. */
  reference_videos?: string[];
  /** Up to 10 for seedance-2.6, 5 for seedance-2.6-flash. */
  reference_audios?: string[];
  task_type?: 'auto' | 'reference' | 'edit' | 'extend';
  generate_audio?: boolean;
  seed?: number;
  callback_url?: string;
}

export interface BeatApiTask {
  id: string;
  status: 'queued' | 'running' | 'succeeded' | 'failed' | 'canceled';
  model?: string;
  poll_after_seconds?: number;
  output?: { url?: string; media?: Array<{ url?: string }> } | null;
  usage?: Record<string, unknown>;
  error?: { code?: string; message?: string } | null;
}

export class BeatApiError extends Error {
  constructor(message: string, public readonly status: number, public readonly code?: string) {
    super(message);
    this.name = 'BeatApiError';
  }
}

export class BeatApiSeedance26Client {
  private readonly apiKey: string;
  private readonly baseUrl: string;
  private readonly defaultModel: string;

  constructor(options: { apiKey?: string; baseUrl?: string; defaultModel?: string } = {}) {
    this.apiKey = (options.apiKey ?? process.env.BEATAPI_API_KEY ?? '').trim();
    this.baseUrl = (options.baseUrl ?? process.env.BEATAPI_BASE_URL ?? 'https://api.beatapi.io').replace(/\/+$/, '');
    this.defaultModel = (options.defaultModel ?? process.env.BEATAPI_MODEL ?? 'seedance-2.6').trim();
    if (!this.apiKey) {
      throw new BeatApiError('Set BEATAPI_API_KEY from https://beatapi.io/dashboard/apikeys', 401, 'missing_api_key');
    }
  }

  async createTask(req: CreateSeedance26Request, idempotencyKey = crypto.randomUUID()): Promise<BeatApiTask> {
    const res = await fetch(`${this.baseUrl}/v1/videos/tasks`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json',
        'Idempotency-Key': idempotencyKey,
      },
      body: JSON.stringify({ model: this.defaultModel, ...req }),
    });
    const body = (await res.json().catch(() => ({}))) as { data?: BeatApiTask; error?: { code?: string; message?: string } };
    if (!res.ok || !body.data) {
      throw new BeatApiError(body.error?.message ?? `BeatAPI HTTP ${res.status}`, res.status, body.error?.code);
    }
    return body.data;
  }

  async getTask(taskId: string): Promise<BeatApiTask> {
    const res = await fetch(`${this.baseUrl}/v1/tasks/${encodeURIComponent(taskId)}`, {
      headers: { Authorization: `Bearer ${this.apiKey}` },
    });
    const body = (await res.json().catch(() => ({}))) as { data?: BeatApiTask; error?: { code?: string; message?: string } };
    if (!res.ok || !body.data) {
      throw new BeatApiError(body.error?.message ?? `BeatAPI HTTP ${res.status}`, res.status, body.error?.code);
    }
    return body.data;
  }

  async waitForTask(taskId: string, timeoutMs = 600_000): Promise<BeatApiTask> {
    const deadline = Date.now() + timeoutMs;
    while (true) {
      const task = await this.getTask(taskId);
      if (task.status === 'succeeded' || task.status === 'failed' || task.status === 'canceled') {
        return task;
      }
      if (Date.now() >= deadline) {
        throw new BeatApiError(`Task ${taskId} timed out in state ${task.status}`, 408, 'poll_timeout');
      }
      await new Promise((r) => setTimeout(r, Math.max(4, Number(task.poll_after_seconds) || 6) * 1000));
    }
  }
}
