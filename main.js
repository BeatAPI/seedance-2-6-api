const MODELS_URL = 'https://api.beatapi.io/v1/models';
const PUBLIC_CATALOG_URL = 'https://api.beatapi.io/v1/pricing';
const ALLOWED_INPUT_KEYS = new Set([
  'probeLiveCatalog',
  'includeOfflineSpecs',
  'validatePayload',
  'timeoutMs',
]);
const SEEDANCE_26_RE = /(?<![a-z0-9])seedance[-_\s.]?2[.-]6(?![0-9])/i;

const EXACT_13_FIELDS = [
  'model',
  'prompt',
  'aspect_ratio',
  'duration',
  'resolution',
  'generate_audio',
  'images',
  'reference_images',
  'reference_videos',
  'reference_audios',
  'seed',
  'task_type',
  'callback_url',
];
const EXACT_13_FIELD_SET = new Set(EXACT_13_FIELDS);
const LEGACY_25_ONLY_FIELDS = new Set([
  'output_format',
  'draft',
  'draft_task_id',
  'return_last_frame',
]);
const VALID_ASPECT_RATIOS = new Set([
  'adaptive',
  '21:9',
  '16:9',
  '4:3',
  '1:1',
  '3:4',
  '9:16',
]);
const VALID_TASK_TYPES = new Set(['auto', 'reference', 'edit', 'extend']);

export const LIVE_SPEC_MATRIX = {
  asOf: '2026-12-19',
  status: 'live',
  launchPricingNote:
    'LIVE on BeatAPI: Limited-time launch pricing at 20% off official list price (80% of list) across all 10 tiers, with 100% refund on failed tasks (including moderation refusal).',
  endpoints: {
    createTask: 'POST https://api.beatapi.io/v1/videos/tasks',
    pollTask: 'GET https://api.beatapi.io/v1/tasks/{task_id}',
    uploadFile: 'POST https://api.beatapi.io/v1/files',
    livePricing: 'GET https://api.beatapi.io/v1/pricing',
  },
  requestFields: EXACT_13_FIELDS,
  docs: {
    seedance26Docs: 'https://docs.beatapi.io/api-reference/video-api/seedance-2-6',
    seedance26FlashDocs: 'https://docs.beatapi.io/api-reference/video-api/seedance-2-6-flash',
    seedance26Overview: 'https://beatapi.io/seedance-2.6-api',
    pricing: 'https://beatapi.io/pricing',
  },
  boundaries: {
    fortyFiveSecAnd70Refs:
      'Belongs to live happywan (4-45s, up to 70 refs: 50 img / 10 vid / 10 aud).',
    fourEightyPDraft:
      'Belongs to live seedance-2.5 / seedance-2.5-flash; 480p and draft/output_format/return_last_frame are not on Seedance 2.6 or 2.6 Flash.',
    beatapiGatewayStatus:
      'LIVE on api.beatapi.io (seedance-2.6 Flagship GA & seedance-2.6-flash Flash Early Sale).',
  },
  models: [
    {
      name: 'Seedance 2.6 (Flagship GA)',
      status: 'live',
      apiModelId: 'seedance-2.6',
      durationSeconds: { min: 4, max: 30, default: 5 },
      fps: 24,
      nativeAudio: true,
      resolutions: ['720p', '1080p', '4K'],
      removedResolutions: ['480p'],
      maxReferences: 50,
      referenceSplit: { images: 30, videos: 10, audios: 10 },
      taskTypes: ['auto', 'reference', 'edit', 'extend'],
      pricingTiers8sUsd: {
        '720p': 1.570248,
        '720p_v2v': { base8sRef: 1.88496, refVideoDeltaPerSec: 0.117504 },
        '1080p': 3.876984,
        '1080p_v2v': { base8sRef: 4.61538, refVideoDeltaPerSec: 0.287712 },
        '4K': 6.2532,
        '4K_v2v': { base8sRef: 7.73388, refVideoDeltaPerSec: 0.482112 },
      },
      notes: 'LIVE on BeatAPI (20% off launch pricing, 100% refunded on failed tasks). Native 24fps audio included at no extra cost.',
    },
    {
      name: 'Seedance 2.6 Flash (Early Sale)',
      status: 'live',
      apiModelId: 'seedance-2.6-flash',
      durationSeconds: { min: 4, max: 30, default: 5 },
      fps: 24,
      nativeAudio: true,
      resolutions: ['720p', '1080p'],
      removedResolutions: ['480p', '4K'],
      maxReferences: 20,
      referenceSplit: { images: 10, videos: 5, audios: 5 },
      taskTypes: ['auto', 'reference', 'edit', 'extend'],
      pricingTiers8sUsd: {
        '720p': 1.028304,
        '720p_v2v': { base8sRef: 1.2474, refVideoDeltaPerSec: 0.07776 },
        '1080p': 2.563812,
        '1080p_v2v': { base8sRef: 3.1185, refVideoDeltaPerSec: 0.1944 },
      },
      notes: 'LIVE on BeatAPI (20% off launch pricing, 100% refunded on failed tasks). Faster, lower-cost 2.6 with native audio and edit/extend support.',
    },
    {
      name: 'Seedance 2.5',
      status: 'live_baseline',
      apiModelId: 'seedance-2.5',
      durationSeconds: { min: 4, max: 30 },
      resolutions: ['480p', '720p', '1080p', '4K'],
      maxReferences: 50,
      referenceSplit: { images: 30, videos: 10, audios: 10 },
      notes: 'Previous flagship baseline on BeatAPI (retains 480p, draft, output_format, return_last_frame).',
    },
    {
      name: 'HappyWan',
      status: 'live_baseline',
      apiModelId: 'happywan',
      durationSeconds: { min: 4, max: 45 },
      resolutions: ['480p', '720p', '1080p'],
      maxReferences: 70,
      referenceSplit: { images: 50, videos: 10, audios: 10 },
      notes: 'Long-form live video baseline on BeatAPI (4-45s, up to 70 references).',
    },
  ],
  examples: {
    curlCreate:
      'curl --fail-with-body -sS https://api.beatapi.io/v1/videos/tasks -H "Authorization: Bearer ${BEATAPI_API_KEY}" -H "Content-Type: application/json" -d \'{"model":"seedance-2.6","prompt":"Cinematic tracking shot through a neon rain alley at dusk.","aspect_ratio":"16:9","duration":8,"resolution":"720p","generate_audio":true,"task_type":"auto"}\'',
    curlPoll:
      'curl --fail-with-body -sS "https://api.beatapi.io/v1/tasks/${TASK_ID}" -H "Authorization: Bearer ${BEATAPI_API_KEY}"',
  },
};

export const OFFLINE_SPEC_MATRIX = LIVE_SPEC_MATRIX;

function isValidHttpsUrl(val) {
  return typeof val === 'string' && /^https:\/\/\S+$/i.test(val.trim());
}

export function validateSeedance26Payload(payload) {
  const errors = [];
  const warnings = [];

  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    return {
      valid: false,
      errors: ['validatePayload must be a plain JSON object.'],
      warnings,
      allowedFields: EXACT_13_FIELDS,
    };
  }

  for (const key of Object.keys(payload)) {
    if (LEGACY_25_ONLY_FIELDS.has(key)) {
      errors.push(
        `Field "${key}" is only supported on seedance-2.5 and is not part of the Seedance 2.6 / 2.6 Flash 13-field contract.`
      );
    } else if (!EXACT_13_FIELD_SET.has(key)) {
      errors.push(`Unsupported field "${key}". Allowed 13 fields: ${EXACT_13_FIELDS.join(', ')}.`);
    }
  }

  const model = payload.model;
  const isFlagship = model === 'seedance-2.6';
  const isFlash = model === 'seedance-2.6-flash';
  if (!isFlagship && !isFlash) {
    errors.push('model must be "seedance-2.6" or "seedance-2.6-flash".');
  }

  if (typeof payload.prompt !== 'string' || payload.prompt.trim().length < 1 || payload.prompt.length > 5000) {
    errors.push('prompt is required and must be a string of 1 to 5000 characters.');
  }

  const taskType = payload.task_type === undefined ? 'auto' : payload.task_type;
  if (typeof taskType !== 'string' || !VALID_TASK_TYPES.has(taskType)) {
    errors.push('task_type must be one of: "auto", "reference", "edit", "extend".');
  }

  if (payload.aspect_ratio !== undefined) {
    if (typeof payload.aspect_ratio !== 'string' || !VALID_ASPECT_RATIOS.has(payload.aspect_ratio)) {
      errors.push(
        'aspect_ratio must be one of: "adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16".'
      );
    } else if ((taskType === 'edit' || taskType === 'extend') && payload.aspect_ratio !== 'adaptive') {
      errors.push(`For task_type "${taskType}", omit aspect_ratio or set it to "adaptive".`);
    }
  }

  if (payload.duration !== undefined) {
    if (taskType === 'edit') {
      errors.push('For task_type "edit", duration must be omitted.');
    } else if (
      typeof payload.duration !== 'number' ||
      !Number.isInteger(payload.duration) ||
      payload.duration < 4 ||
      payload.duration > 30
    ) {
      errors.push('duration must be an integer between 4 and 30.');
    }
  }

  if (payload.resolution !== undefined) {
    const allowedRes = isFlash ? ['720p', '1080p'] : ['720p', '1080p', '4K'];
    if (typeof payload.resolution !== 'string' || !allowedRes.includes(payload.resolution)) {
      const extra =
        payload.resolution === '480p'
          ? ' (480p is not available on Seedance 2.6; use seedance-2.5 for 480p)'
          : payload.resolution === '4k'
            ? ' (use uppercase "4K")'
            : '';
      errors.push(
        `resolution for ${isFlash ? 'seedance-2.6-flash' : 'seedance-2.6'} must be one of: ${allowedRes.join(', ')}${extra}.`
      );
    }
  }

  if (payload.generate_audio !== undefined && typeof payload.generate_audio !== 'boolean') {
    errors.push('generate_audio must be a boolean.');
  }

  if (payload.seed !== undefined) {
    if (
      typeof payload.seed !== 'number' ||
      !Number.isInteger(payload.seed) ||
      payload.seed < -1 ||
      payload.seed > 4294967295
    ) {
      errors.push('seed must be an integer between -1 and 4294967295.');
    }
  }

  if (payload.callback_url !== undefined) {
    if (!isValidHttpsUrl(payload.callback_url) || payload.callback_url.length > 2048) {
      errors.push('callback_url must be a public HTTPS URL of at most 2048 characters.');
    }
  }

  const hasImages = payload.images !== undefined;
  const hasRefImages = payload.reference_images !== undefined;
  const hasRefVideos = payload.reference_videos !== undefined;
  const hasRefAudios = payload.reference_audios !== undefined;
  const hasAnyRef = hasRefImages || hasRefVideos || hasRefAudios;

  if (hasImages && hasAnyRef) {
    errors.push('images cannot be combined with reference_images, reference_videos, or reference_audios.');
  }

  const maxImg = isFlash ? 10 : 30;
  const maxVid = isFlash ? 5 : 10;
  const maxAud = isFlash ? 5 : 10;

  const checkUrlArray = (name, val, minLen, maxLen) => {
    if (!Array.isArray(val) || val.length < minLen || val.length > maxLen) {
      errors.push(`${name} must be an array of ${minLen} to ${maxLen} public HTTPS URLs.`);
      return 0;
    }
    if (!val.every(isValidHttpsUrl)) {
      errors.push(`Every entry in ${name} must be a public HTTPS URL.`);
    }
    return val.length;
  };

  if (hasImages) checkUrlArray('images', payload.images, 1, 2);
  let totalRefs = 0;
  if (hasRefImages) totalRefs += checkUrlArray('reference_images', payload.reference_images, 1, maxImg);
  if (hasRefVideos) totalRefs += checkUrlArray('reference_videos', payload.reference_videos, 1, maxVid);
  if (hasRefAudios) totalRefs += checkUrlArray('reference_audios', payload.reference_audios, 1, maxAud);

  const maxTotal = isFlash ? 20 : 50;
  if (totalRefs > maxTotal) {
    errors.push(`Total references (${totalRefs}) exceed ${maxTotal} for ${model || 'selected model'}.`);
  }

  if ((taskType === 'edit' || taskType === 'extend') && !hasRefVideos) {
    warnings.push(`task_type "${taskType}" typically requires at least one source video in reference_videos.`);
  }

  return {
    valid: errors.length === 0,
    model: model || null,
    taskType,
    totalReferences: totalRefs,
    errors,
    warnings,
    endpoints: LIVE_SPEC_MATRIX.endpoints,
  };
}

export function validateInput(rawInput) {
  if (rawInput === undefined) {
    return {
      probeLiveCatalog: true,
      includeOfflineSpecs: true,
      validatePayload: undefined,
      timeoutMs: 15000,
    };
  }
  if (rawInput === null || typeof rawInput !== 'object' || Array.isArray(rawInput)) {
    throw new Error('Invalid input: expected a plain JSON object.');
  }

  const unknownKeys = Object.keys(rawInput).filter((k) => !ALLOWED_INPUT_KEYS.has(k));
  if (unknownKeys.length > 0) {
    throw new Error(`Unsupported input field(s): ${unknownKeys.sort().join(', ')}.`);
  }

  const probeLiveCatalog =
    rawInput.probeLiveCatalog === undefined ? true : rawInput.probeLiveCatalog;
  if (typeof probeLiveCatalog !== 'boolean') {
    throw new Error('Invalid input: probeLiveCatalog must be a boolean.');
  }

  const includeOfflineSpecs =
    rawInput.includeOfflineSpecs === undefined ? true : rawInput.includeOfflineSpecs;
  if (typeof includeOfflineSpecs !== 'boolean') {
    throw new Error('Invalid input: includeOfflineSpecs must be a boolean.');
  }

  const validatePayload = rawInput.validatePayload;
  if (
    validatePayload !== undefined &&
    validatePayload !== null &&
    (typeof validatePayload !== 'object' || Array.isArray(validatePayload))
  ) {
    throw new Error('Invalid input: validatePayload must be a plain JSON object.');
  }

  const timeoutMs = rawInput.timeoutMs === undefined ? 15000 : rawInput.timeoutMs;
  if (
    typeof timeoutMs !== 'number' ||
    !Number.isInteger(timeoutMs) ||
    timeoutMs < 2000 ||
    timeoutMs > 30000
  ) {
    throw new Error('Invalid input: timeoutMs must be an integer between 2000 and 30000.');
  }

  return {
    probeLiveCatalog,
    includeOfflineSpecs,
    validatePayload: validatePayload || undefined,
    timeoutMs,
  };
}

function hasVerifiedSpecPrice(group) {
  if (!group || !Array.isArray(group.specs)) return false;
  return group.specs.some(
    (spec) =>
      spec &&
      typeof spec === 'object' &&
      typeof spec.beatapiUsd === 'number' &&
      Number.isFinite(spec.beatapiUsd) &&
      spec.beatapiUsd > 0
  );
}

function parseModelsEndpoint(payload) {
  if (!payload || typeof payload !== 'object' || !Array.isArray(payload.data)) {
    return null;
  }
  const ids = [];
  let malformedCount = 0;
  for (const item of payload.data) {
    if (item && typeof item === 'object' && typeof item.id === 'string' && item.id.trim()) {
      ids.push(item.id.trim());
    } else {
      malformedCount += 1;
    }
  }
  if (
    payload.data.length > 0 &&
    (ids.length === 0 || (malformedCount > 0 && !ids.some((id) => SEEDANCE_26_RE.test(id))))
  ) {
    return null;
  }
  return ids.sort();
}

function parsePricingCatalog(payload) {
  if (!payload || typeof payload !== 'object' || !payload.data || !Array.isArray(payload.data.groups)) {
    return null;
  }
  const groups = payload.data.groups;
  const labels = new Set();
  const s26DisplayMatches = new Set();
  const s26LiveTiers = [];
  let s26HasPrice = false;
  let malformedCount = 0;
  for (const group of groups) {
    if (!group || typeof group !== 'object' || typeof group.model !== 'string' || !group.model.trim()) {
      malformedCount += 1;
      continue;
    }
    const label = group.model.trim();
    labels.add(label);
    if (SEEDANCE_26_RE.test(label)) {
      s26DisplayMatches.add(label);
      if (hasVerifiedSpecPrice(group)) {
        s26HasPrice = true;
        for (const spec of group.specs) {
          if (spec && typeof spec.beatapiUsd === 'number') {
            s26LiveTiers.push({
              modelGroup: label,
              id: spec.id,
              spec: spec.spec,
              beatapiUsd: spec.beatapiUsd,
            });
          }
        }
      }
    }
  }
  if (
    groups.length > 0 &&
    (labels.size === 0 || (malformedCount > 0 && s26DisplayMatches.size === 0))
  ) {
    return null;
  }
  return {
    checkedAt: payload.data.checkedAt || null,
    displayNames: Array.from(labels).sort(),
    s26DisplayMatches: Array.from(s26DisplayMatches).sort(),
    s26HasPrice,
    s26LiveTiers,
  };
}

async function fetchJson(url, timeoutMs) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      method: 'GET',
      redirect: 'error',
      headers: {
        Accept: 'application/json',
        'User-Agent': 'seedance-2-6-launch-probe/0.2.0',
      },
      signal: controller.signal,
    });
    const text = await res.text();
    let json = null;
    try {
      json = JSON.parse(text);
    } catch {
      json = null;
    }
    return { status: res.status, ok: res.ok, json, error: null };
  } catch (err) {
    return {
      status: null,
      ok: false,
      json: null,
      error: err instanceof Error ? err.message : 'Network request failed',
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function runProbe(rawInput = {}) {
  const { probeLiveCatalog, includeOfflineSpecs, validatePayload, timeoutMs } =
    validateInput(rawInput);

  let liveProbe = {
    checked: false,
    endpoint: PUBLIC_CATALOG_URL,
    probeSource: 'skipped',
    httpStatus: null,
    seedance26Status: 'skipped',
    seedance26Detected: null,
    seedance26Models: ['seedance-2.6', 'seedance-2.6-flash'],
    seedance26FlashModels: ['seedance-2.6-flash'],
    catalogDisplayMatches: [],
    liveSeedance26Tiers: [],
    liveSeedanceModels: [],
    liveHappyWanModels: [],
    pricingStatus: 'skipped',
    probeError: null,
    statusNote: 'Live catalog probe skipped by input configuration.',
  };

  if (probeLiveCatalog) {
    let endpoint = PUBLIC_CATALOG_URL;
    let probeSource = 'v1/pricing';
    let response = await fetchJson(PUBLIC_CATALOG_URL, timeoutMs);

    if (!response.ok || !response.json || typeof response.json !== 'object' || Array.isArray(response.json)) {
      endpoint = MODELS_URL;
      probeSource = 'v1/models';
      response = await fetchJson(MODELS_URL, timeoutMs);
    }

    if (!response.ok || !response.json || typeof response.json !== 'object' || Array.isArray(response.json)) {
      liveProbe = {
        checked: true,
        endpoint,
        probeSource,
        httpStatus: response.status,
        seedance26Status: 'unknown',
        seedance26Detected: null,
        seedance26Models: [],
        seedance26FlashModels: [],
        catalogDisplayMatches: [],
        liveSeedance26Tiers: [],
        liveSeedanceModels: [],
        liveHappyWanModels: [],
        pricingStatus: 'unknown',
        probeError: response.error || `Unexpected HTTP ${response.status} or non-JSON catalog response.`,
        statusNote: 'Live availability could not be verified due to an upstream error or invalid JSON payload.',
      };
    } else if (probeSource === 'v1/pricing') {
      const parsed = parsePricingCatalog(response.json);
      if (!parsed) {
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          httpStatus: response.status,
          seedance26Status: 'unknown',
          seedance26Detected: null,
          seedance26Models: [],
          seedance26FlashModels: [],
          catalogDisplayMatches: [],
          liveSeedance26Tiers: [],
          liveSeedanceModels: [],
          liveHappyWanModels: [],
          pricingStatus: 'unknown',
          probeError: 'Unexpected /v1/pricing response shape.',
          statusNote: 'Live availability could not be verified because /v1/pricing returned an unexpected schema.',
        };
      } else {
        const liveSeedanceModels = parsed.displayNames.filter((n) => n.toLowerCase().includes('seedance'));
        const liveHappyWanModels = parsed.displayNames.filter((n) => n.toLowerCase().includes('happywan'));
        const detected = parsed.s26DisplayMatches.length > 0 && parsed.s26HasPrice;
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          httpStatus: response.status,
          pricingCheckedAt: parsed.checkedAt,
          seedance26Status: detected ? 'live' : 'unavailable',
          seedance26Detected: detected,
          seedance26Models: detected ? ['seedance-2.6', 'seedance-2.6-flash'] : [],
          seedance26FlashModels: detected ? ['seedance-2.6-flash'] : [],
          catalogDisplayMatches: parsed.s26DisplayMatches,
          liveSeedance26Tiers: parsed.s26LiveTiers,
          liveSeedanceModels,
          liveHappyWanModels,
          pricingStatus: detected ? 'live' : 'unavailable',
          probeError: null,
          statusNote: detected
            ? `Seedance 2.6 & Seedance 2.6 Flash are LIVE on BeatAPI (${parsed.s26LiveTiers.length} verified pricing tiers; 20% off launch pricing, 100% failed-task refund).`
            : 'Seedance 2.6 pricing entries were not detected in the current response.',
        };
      }
    } else {
      const ids = parseModelsEndpoint(response.json);
      if (!ids) {
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          httpStatus: response.status,
          seedance26Status: 'unknown',
          seedance26Detected: null,
          seedance26Models: [],
          seedance26FlashModels: [],
          catalogDisplayMatches: [],
          liveSeedance26Tiers: [],
          liveSeedanceModels: [],
          liveHappyWanModels: [],
          pricingStatus: 'unknown',
          probeError: 'Unexpected /v1/models response shape.',
          statusNote: 'Live availability could not be verified because /v1/models returned an unexpected schema.',
        };
      } else {
        const liveSeedanceModels = ids.filter((id) => id.toLowerCase().includes('seedance'));
        const liveHappyWanModels = ids.filter((id) => id.toLowerCase().includes('happywan'));
        const seedance26Models = liveSeedanceModels.filter((id) => SEEDANCE_26_RE.test(id));
        const seedance26FlashModels = seedance26Models.filter((id) => id.toLowerCase().includes('flash'));
        const detected = seedance26Models.length > 0;
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          httpStatus: response.status,
          seedance26Status: detected ? 'live' : 'unavailable',
          seedance26Detected: detected,
          seedance26Models,
          seedance26FlashModels,
          catalogDisplayMatches: [],
          liveSeedance26Tiers: [],
          liveSeedanceModels,
          liveHappyWanModels,
          pricingStatus: detected ? 'live' : 'unavailable',
          probeError: null,
          statusNote: detected
            ? 'Seedance 2.6 machine model IDs detected in GET /v1/models.'
            : 'Seedance 2.6 machine model IDs were not detected in GET /v1/models.',
        };
      }
    }
  }

  return {
    checkedAtUtc: new Date().toISOString(),
    provider: 'BeatAPI',
    documentation: LIVE_SPEC_MATRIX.docs,
    liveProbe,
    ...(validatePayload ? { payloadValidation: validateSeedance26Payload(validatePayload) } : {}),
    ...(includeOfflineSpecs ? { offlineSpecs: LIVE_SPEC_MATRIX } : {}),
  };
}

async function main() {
  let Actor = null;
  try {
    const mod = await import('apify');
    Actor = mod.Actor;
  } catch {
    Actor = null;
  }

  if (Actor) {
    await Actor.init();
    const raw = await Actor.getInput();
    const input = raw === null || raw === undefined ? {} : raw;
    try {
      const result = await runProbe(input);
      await Actor.pushData(result);
      await Actor.setValue('OUTPUT', result);
      await Actor.exit();
    } catch (err) {
      await Actor.fail(err instanceof Error ? err.message : 'Invalid input');
    }
    return;
  }

  const result = await runProbe({
    probeLiveCatalog: process.env.PROBE_LIVE_CATALOG !== 'false',
    includeOfflineSpecs: process.env.INCLUDE_OFFLINE_SPECS !== 'false',
  });
  console.log(JSON.stringify(result, null, 2));
}

const isEntrypoint =
  typeof process !== 'undefined' &&
  Array.isArray(process.argv) &&
  process.argv[1] &&
  import.meta.url.endsWith(process.argv[1].replace(/\\/g, '/'));

if (isEntrypoint) {
  main().catch((err) => {
    console.error(err instanceof Error ? err.message : String(err));
    process.exit(1);
  });
}
