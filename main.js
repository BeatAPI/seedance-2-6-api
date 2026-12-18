const MODELS_URL = 'https://api.beatapi.io/v1/models';
const PUBLIC_CATALOG_URL = 'https://api.beatapi.io/v1/pricing';
const ALLOWED_INPUT_KEYS = new Set(['probeLiveCatalog', 'includeOfflineSpecs', 'timeoutMs']);
const SEEDANCE_26_RE = /(?<![a-z0-9])seedance[-_\s.]?2[.-]6(?![0-9])/i;

export const OFFLINE_SPEC_MATRIX = {
  asOf: '2026-12-18',
  updateNote:
    'Update (Dec 18, 2026): Specs updated from early industry rumors (45s / 70 refs / 480p) to official BytePlus ModelArk documentation.',
  source: 'BytePlus ModelArk official documentation',
  docs: {
    seedance26Overview: 'https://beatapi.io/seedance-2.6-api',
    apiDocs: 'https://docs.beatapi.io',
  },
  boundaries: {
    fortyFiveSecAnd70Refs: 'Belongs to live HappyWan (4-45s, up to 70 refs); Kling 4.5 Preview also supports 4-45s.',
    fourEightyPDraft: 'Belongs to live Seedance 2.5 / 2.5 Flash; 480p is removed on Seedance 2.6 and 2.6 Flash.',
    beatapiGatewayStatus: 'Coming soon (BeatAPI retail pricing and gateway routing pending).',
  },
  models: [
    {
      name: 'Seedance 2.6 (Flagship)',
      status: 'coming_soon_on_beatapi',
      byteplusModelId: 'dreamina-seedance-2-6-261215',
      apiModelId: null,
      durationSeconds: { min: 4, max: 30 },
      maxDurationSeconds: 30,
      fps: 24,
      nativeAudio: true,
      resolutions: ['720p', '1080p', '4k'],
      removedResolutions: ['480p'],
      maxReferences: 50,
      referenceSplit: { images: 30, videos: 10, audios: 10 },
      features: ['Video Edit', 'Video Extend'],
      byteplusRefUsdPerSecNoVideoInput: { '720p': '~$0.244/s', '1080p': '~$0.603/s', '4k': '~$0.972/s' },
      notes: 'Official BytePlus ModelArk specs verified. BeatAPI gateway access and retail pricing remain Coming soon.',
    },
    {
      name: 'Seedance 2.6 Flash (Early Sale)',
      status: 'coming_soon_on_beatapi',
      byteplusModelId: 'dreamina-seedance-2-6-flash-261215',
      apiModelId: null,
      durationSeconds: { min: 4, max: 30 },
      maxDurationSeconds: 30,
      fps: 24,
      nativeAudio: true,
      resolutions: ['720p', '1080p'],
      removedResolutions: ['480p'],
      maxReferences: 20,
      referenceSplit: { images: 10, videos: 5, audios: 5 },
      features: ['1080p added', '480p removed'],
      byteplusRefUsdPerSecNoVideoInput: { '720p': '~$0.160/s', '1080p': '~$0.399/s' },
      notes: 'Official BytePlus ModelArk specs verified. BeatAPI gateway access and retail pricing remain Coming soon.',
    },
    {
      name: 'Seedance 2.5',
      status: 'live_baseline',
      apiModelId: 'seedance-2.5',
      durationSeconds: { min: 4, max: 30 },
      maxDurationSeconds: 30,
      resolutions: ['480p', '720p', '1080p', '4k'],
      maxReferences: 50,
      referenceSplit: { images: 30, videos: 10, audios: 10 },
      notes: 'Live video baseline on BeatAPI (includes 480p draft tier).',
    },
    {
      name: 'Seedance 2.5 Flash',
      status: 'live_baseline',
      apiModelId: 'seedance-2.5-flash',
      durationSeconds: { min: 4, max: 30 },
      maxDurationSeconds: 30,
      resolutions: ['480p', '720p'],
      maxReferences: 20,
      referenceSplit: { images: 10, videos: 5, audios: 5 },
      notes: 'Live fast video baseline on BeatAPI (includes 480p draft tier).',
    },
    {
      name: 'HappyWan',
      status: 'live_baseline',
      apiModelId: 'happywan',
      durationSeconds: { min: 4, max: 45 },
      maxDurationSeconds: 45,
      resolutions: ['480p', '720p', '1080p'],
      maxReferences: 70,
      referenceSplit: { images: 50, videos: 10, audios: 10 },
      notes: 'Live 4-45s / 70-reference video baseline on BeatAPI (Kling 4.5 Preview also supports 4-45s).',
    },
  ],
};

export function validateInput(rawInput) {
  if (rawInput === undefined) {
    return {
      probeLiveCatalog: true,
      includeOfflineSpecs: true,
      timeoutMs: 15000,
    };
  }
  if (rawInput === null || typeof rawInput !== 'object' || Array.isArray(rawInput)) {
    throw new Error('Invalid input: expected a plain JSON object.');
  }

  const unknownKeys = Object.keys(rawInput).filter((k) => !ALLOWED_INPUT_KEYS.has(k));
  if (unknownKeys.length > 0) {
    // Reject extra fields without echoing values (prevents accidental secret echo).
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

  const timeoutMs = rawInput.timeoutMs === undefined ? 15000 : rawInput.timeoutMs;
  if (typeof timeoutMs !== 'number' || !Number.isInteger(timeoutMs) || timeoutMs < 2000 || timeoutMs > 30000) {
    throw new Error('Invalid input: timeoutMs must be an integer between 2000 and 30000.');
  }

  return { probeLiveCatalog, includeOfflineSpecs, timeoutMs };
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
    displayNames: Array.from(labels).sort(),
    s26DisplayMatches: Array.from(s26DisplayMatches).sort(),
    s26HasPrice,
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
        'User-Agent': 'seedance-2-6-launch-probe/0.1.0',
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
  const { probeLiveCatalog, includeOfflineSpecs, timeoutMs } = validateInput(rawInput);

  let liveProbe = {
    checked: false,
    endpoint: MODELS_URL,
    probeSource: 'skipped',
    httpStatus: null,
    seedance26Status: 'skipped',
    seedance26Detected: null,
    seedance26Models: [],
    seedance26FlashModels: [],
    catalogDisplayMatches: [],
    liveSeedanceModels: [],
    liveHappyWanModels: [],
    pricingStatus: 'pending_official_api_release',
    probeError: null,
    statusNote: 'Live catalog probe skipped by input configuration.',
  };

  if (probeLiveCatalog) {
    let endpoint = MODELS_URL;
    let probeSource = 'v1/models';
    let modelsEndpointRequiresAuth = false;
    let response = await fetchJson(MODELS_URL, timeoutMs);

    if (!response.ok && (response.status === 401 || response.status === 403)) {
      modelsEndpointRequiresAuth = true;
      endpoint = PUBLIC_CATALOG_URL;
      probeSource = 'public_catalog_fallback';
      response = await fetchJson(PUBLIC_CATALOG_URL, timeoutMs);
    }

    if (!response.ok || !response.json || typeof response.json !== 'object' || Array.isArray(response.json)) {
      liveProbe = {
        checked: true,
        endpoint,
        probeSource,
        modelsEndpointRequiresAuth,
        httpStatus: response.status,
        seedance26Status: 'unknown',
        seedance26Detected: null,
        seedance26Models: [],
        seedance26FlashModels: [],
        catalogDisplayMatches: [],
        liveSeedanceModels: [],
        liveHappyWanModels: [],
        pricingStatus: 'unknown',
        probeError: response.error || `Unexpected HTTP ${response.status} or non-JSON catalog response.`,
        statusNote: 'Live availability could not be verified due to an upstream error or invalid JSON payload.',
      };
    } else if (probeSource === 'v1/models') {
      const ids = parseModelsEndpoint(response.json);
      if (!ids) {
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          modelsEndpointRequiresAuth,
          httpStatus: response.status,
          seedance26Status: 'unknown',
          seedance26Detected: null,
          seedance26Models: [],
          seedance26FlashModels: [],
          catalogDisplayMatches: [],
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
          modelsEndpointRequiresAuth,
          httpStatus: response.status,
          seedance26Status: detected ? 'live' : 'pending',
          seedance26Detected: detected,
          seedance26Models,
          seedance26FlashModels,
          catalogDisplayMatches: [],
          liveSeedanceModels,
          liveHappyWanModels,
          pricingStatus: 'pending_official_api_release',
          probeError: null,
          statusNote: detected
            ? 'Seedance 2.6 machine model IDs detected in GET /v1/models.'
            : 'Seedance 2.6 Flagship and Seedance 2.6 Flash API model IDs are not live yet. Current live baselines: seedance-2.5, seedance-2.5-flash, and happywan.',
        };
      }
    } else {
      const parsed = parsePricingCatalog(response.json);
      if (!parsed) {
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          modelsEndpointRequiresAuth,
          httpStatus: response.status,
          seedance26Status: 'unknown',
          seedance26Detected: null,
          seedance26Models: [],
          seedance26FlashModels: [],
          catalogDisplayMatches: [],
          liveSeedanceModels: [],
          liveHappyWanModels: [],
          pricingStatus: 'unknown',
          probeError: 'Unexpected /v1/pricing response shape.',
          statusNote: 'Live availability could not be verified because /v1/pricing returned an unexpected schema.',
        };
      } else {
        const liveSeedanceModels = parsed.displayNames.filter((n) => n.toLowerCase().includes('seedance'));
        const liveHappyWanModels = parsed.displayNames.filter((n) => n.toLowerCase().includes('happywan'));
        const detected = parsed.s26DisplayMatches.length > 0;
        liveProbe = {
          checked: true,
          endpoint,
          probeSource,
          modelsEndpointRequiresAuth,
          httpStatus: response.status,
          seedance26Status: detected ? 'catalog_listed' : 'pending',
          seedance26Detected: detected,
          seedance26Models: [],
          seedance26FlashModels: [],
          catalogDisplayMatches: parsed.s26DisplayMatches,
          liveSeedanceModels,
          liveHappyWanModels,
          pricingStatus: detected && parsed.s26HasPrice ? 'live' : 'pending_official_api_release',
          probeError: null,
          statusNote: detected
            ? 'Public catalog lists a Seedance 2.6 display entry; confirm exact machine model IDs on /v1/models.'
            : 'Seedance 2.6 Flagship and Seedance 2.6 Flash API model IDs are not live yet. Current live baselines: seedance-2.5, seedance-2.5-flash, and happywan.',
        };
      }
    }
  }

  return {
    checkedAtUtc: new Date().toISOString(),
    provider: 'BeatAPI',
    documentation: {
      seedance26: 'https://beatapi.io/seedance-2.6-api',
      docs: 'https://docs.beatapi.io',
    },
    liveProbe,
    ...(includeOfflineSpecs ? { offlineSpecs: OFFLINE_SPEC_MATRIX } : {}),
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
