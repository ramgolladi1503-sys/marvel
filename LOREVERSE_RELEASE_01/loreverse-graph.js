/**
 * Loreverse Canonical Graph Adapter & Decoupled Image Registry (ES Module)
 * Wraps LOREVERSE_RELEASE_01/story-atlas-data.json without creating a competing source of truth.
 * Visual assets are treated as optional, versioned attachments to stable canonical event IDs.
 */

export const ASSET_STATES = Object.freeze({
  PROVISIONAL_ANCHOR: 'PROVISIONAL_ANCHOR',
  STAGED_PILOT_AWAITING_APPROVAL: 'STAGED_PILOT_AWAITING_APPROVAL',
  NEUTRAL_SLATE_ONLY: 'NEUTRAL_SLATE_ONLY',
  HOLD_OR_BLOCKED: 'HOLD_OR_BLOCKED',
  MISSING_ART_PLACEHOLDER: 'MISSING_ART_PLACEHOLDER',
  UNRELEASED_PLACEHOLDER: 'UNRELEASED_PLACEHOLDER',
});

/**
 * Classifies an event's decoupled visual asset state and display eligibility.
 * Never marks staged, held, or neutral slate items as approved illustrations.
 * @param {object} event
 */
export function getAssetState(event) {
  const kind = event?.ik || ASSET_STATES.MISSING_ART_PLACEHOLDER;
  const hasImage = Boolean(event?.img);
  const isApprovedIllustration = false; // approval remains NONE across release 01
  const isDisplayEligible = hasImage && (
    kind === ASSET_STATES.PROVISIONAL_ANCHOR ||
    kind === ASSET_STATES.STAGED_PILOT_AWAITING_APPROVAL ||
    kind === ASSET_STATES.NEUTRAL_SLATE_ONLY
  );
  const labelMap = {
    PROVISIONAL_ANCHOR: 'Provisional Anchor',
    STAGED_PILOT_AWAITING_APPROVAL: 'Staged Pilot · Awaiting Approval',
    NEUTRAL_SLATE_ONLY: 'Neutral Text Slate (No Scene Art)',
    HOLD_OR_BLOCKED: 'Hold / Blocked',
    MISSING_ART_PLACEHOLDER: 'Missing Art Placeholder',
    UNRELEASED_PLACEHOLDER: 'Unreleased / Unverified',
  };
  return {
    kind,
    label: labelMap[kind] || kind,
    path: hasImage ? event.img : null,
    hasImage,
    isApprovedIllustration,
    isProvisionalVisual: kind === ASSET_STATES.PROVISIONAL_ANCHOR,
    isStagedPendingApproval: kind === ASSET_STATES.STAGED_PILOT_AWAITING_APPROVAL,
    isPlaceholderOrSlate: kind === ASSET_STATES.NEUTRAL_SLATE_ONLY || kind === ASSET_STATES.MISSING_ART_PLACEHOLDER || kind === ASSET_STATES.UNRELEASED_PLACEHOLDER,
    isBlockedOrHeld: kind === ASSET_STATES.HOLD_OR_BLOCKED,
    isDisplayEligible,
    rights: 'UNVERIFIED',
    approval: 'NONE',
    roles: (event?.ps || []).map(([role, status]) => ({role, status})),
  };
}

/**
 * Builds the validated canonical graph over raw story-atlas-data.json.
 * @param {object} rawAtlas
 */
export function createLoreverseGraph(rawAtlas) {
  if (!rawAtlas || !Array.isArray(rawAtlas.units)) {
    throw new Error('Invalid story-atlas-data.json payload');
  }

  const unitsById = new Map();
  const eventsById = new Map();
  const unitOfEvent = new Map();
  const charactersIndex = new Map(); // name -> Set<unitId>
  const locationsIndex = new Map();  // locationLabel -> Set<eventId>
  const causalOut = new Map();       // eventId -> Array<{rel, to}>
  const causalIn = new Map();        // eventId -> Array<{rel, from}>
  const sourcedUnits = [];
  const unreleasedUnits = [];
  const duplicateIds = [];

  for (const u of rawAtlas.units) {
    if (unitsById.has(u.id)) duplicateIds.push(u.id);
    unitsById.set(u.id, u);
    const isUnreleased = u.id === 'future-doomsday' || u.st === 'UNRELEASED_UNVERIFIED';
    if (isUnreleased) unreleasedUnits.push(u);
    else sourcedUnits.push(u);

    for (const ch of (u.ch || [])) {
      if (!charactersIndex.has(ch)) charactersIndex.set(ch, new Set());
      charactersIndex.get(ch).add(u.id);
    }

    for (const n of (u.n || [])) {
      if (eventsById.has(n.id)) duplicateIds.push(n.id);
      eventsById.set(n.id, n);
      unitOfEvent.set(n.id, u);
      causalOut.set(n.id, n.out || []);
      causalIn.set(n.id, n.in || []);

      const loc = (n.loc || '').trim();
      if (loc && !loc.toLowerCase().includes('not supplied') && loc.toLowerCase() !== 'unreleased') {
        if (!locationsIndex.has(loc)) locationsIndex.set(loc, new Set());
        locationsIndex.get(loc).add(n.id);
      }
    }
  }

  // Deterministic editorial release ordering (explicitly NOT invented in-universe timestamps)
  const releaseOrder = [...sourcedUnits].sort((a, b) => {
    const da = a.date && a.date !== 'TBD' ? a.date : '9999-99-99';
    const db = b.date && b.date !== 'TBD' ? b.date : '9999-99-99';
    return da.localeCompare(db) || a.id.localeCompare(b.id);
  });

  // Assign editorial era buckets for Universe Atlas layout (explicitly labeled non-geographic)
  const eraForUnit = (u) => {
    if (u.id === 'future-doomsday') return {id: 'unreleased', label: 'Unreleased Target', order: 99};
    const yr = parseInt((u.date || '').slice(0, 4), 10);
    if (!Number.isFinite(yr)) return {id: 'undated', label: 'Undated / Series', order: 5};
    if (yr <= 2012) return {id: 'phase1', label: 'Origins (2008–2012)', order: 1};
    if (yr <= 2015) return {id: 'phase2', label: 'Expansion (2013–2015)', order: 2};
    if (yr <= 2019) return {id: 'phase3', label: 'Infinity Culmination (2016–2019)', order: 3};
    if (yr <= 2022) return {id: 'phase4', label: 'Multiverse Opening (2021–2022)', order: 4};
    return {id: 'phase5', label: 'Recent Canon (2023+)', order: 5};
  };

  /**
   * Cycle-safe BFS causal neighborhood around an event.
   * @param {string} rootId
   * @param {number} maxDepth
   */
  function getCausalNeighborhood(rootId, maxDepth = 2) {
    if (!eventsById.has(rootId)) return {nodes: [], edges: [], hasCycle: false};
    const visited = new Map([[rootId, 0]]); // eventId -> depth (negative upstream, positive downstream)
    const edges = [];
    const seenEdges = new Set();
    let hasCycle = false;

    const expand = (dir) => {
      const queue = [{id: rootId, depth: 0}];
      const seenDir = new Set([rootId]);
      while (queue.length) {
        const {id, depth} = queue.shift();
        if (Math.abs(depth) >= maxDepth) continue;
        const list = dir > 0 ? (causalOut.get(id) || []) : (causalIn.get(id) || []);
        for (const e of list) {
          const nextId = dir > 0 ? e.to : e.from;
          if (!eventsById.has(nextId)) continue;
          const from = dir > 0 ? id : nextId;
          const to = dir > 0 ? nextId : id;
          const eKey = `${from}|${e.rel}|${to}`;
          if (!seenEdges.has(eKey)) {
            seenEdges.add(eKey);
            edges.push({from, to, rel: e.rel});
          }
          if (seenDir.has(nextId)) {
            hasCycle = true;
            continue;
          }
          seenDir.add(nextId);
          if (!visited.has(nextId)) visited.set(nextId, depth + dir);
          queue.push({id: nextId, depth: depth + dir});
        }
      }
    };
    expand(-1);
    expand(1);

    const nodes = [...visited.entries()].map(([id, depth]) => ({
      id,
      depth,
      event: eventsById.get(id),
      unit: unitOfEvent.get(id),
      asset: getAssetState(eventsById.get(id)),
    }));
    return {nodes, edges, hasCycle};
  }

  /**
   * Finds units/events matching a free-text query across unit ID, title, event title, character, or location.
   */
  function search({query = '', tier = 'ALL', imageKind = 'ALL', character = '', location = ''} = {}) {
    const q = query.trim().toLowerCase();
    const ch = character.trim().toLowerCase();
    const loc = location.trim().toLowerCase();
    return rawAtlas.units.filter(u => {
      const rem = u.tot - u.anc;
      if (tier === 'COMPLETE' && (u.id === 'future-doomsday' || rem !== 0)) return false;
      if (tier === 'ONE_AWAY' && (u.id === 'future-doomsday' || rem !== 1)) return false;
      if (tier === 'STAGED' && !u.stg) return false;
      if (tier === 'SOURCED' && u.id === 'future-doomsday') return false;
      if (ch && !(u.ch || []).some(c => c.toLowerCase().includes(ch))) return false;
      if (loc && !(u.n || []).some(n => (n.loc || '').toLowerCase().includes(loc))) return false;
      if (imageKind !== 'ALL' && !(u.n || []).some(n => n.ik === imageKind)) return false;
      if (q) {
        const hay = `${u.id} ${u.title} ${u.date} ${(u.ch || []).join(' ')} ${(u.n || []).map(n => `${n.id} ${n.t} ${n.loc || ''}`).join(' ')}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function runIntegrityChecks() {
    let danglingEdges = 0;
    let totalPanelSlots = 0;
    for (const [eid, list] of causalOut.entries()) {
      for (const e of list) {
        if (!eventsById.has(e.to)) danglingEdges++;
      }
    }
    for (const [eid, list] of causalIn.entries()) {
      for (const e of list) {
        if (!eventsById.has(e.from)) danglingEdges++;
      }
    }
    for (const u of sourcedUnits) {
      for (const n of u.n) totalPanelSlots += (n.ps || []).length;
    }
    const doomsday = unitsById.get('future-doomsday');
    return {
      sourcedUnits: sourcedUnits.length,
      unreleasedUnits: unreleasedUnits.length,
      canonicalEvents: eventsById.size - (doomsday ? doomsday.n.length : 0),
      totalPanelSlots,
      duplicateIds: duplicateIds.length,
      danglingEdges,
      doomsdayIsolated: Boolean(doomsday && doomsday.st === 'UNRELEASED_UNVERIFIED'),
      charactersTracked: charactersIndex.size,
      namedLocationsTracked: locationsIndex.size,
      ok: duplicateIds.length === 0 && danglingEdges === 0 && sourcedUnits.length === 205 && totalPanelSlots === 6417,
    };
  }

  return {
    raw: rawAtlas,
    summary: rawAtlas.summary,
    unitsById,
    eventsById,
    unitOfEvent,
    sourcedUnits,
    unreleasedUnits,
    releaseOrder,
    charactersIndex,
    locationsIndex,
    eraForUnit,
    getAssetState,
    getCausalNeighborhood,
    search,
    runIntegrityChecks,
  };
}

/**
 * URL Hash deep-link codec for shareable navigation and browser Back/Forward state.
 */
export function parseHash(hashStr = (typeof location !== 'undefined' ? location.hash : '')) {
  const clean = (hashStr || '').replace(/^#/, '');
  const params = new URLSearchParams(clean);
  return {
    mode: params.get('mode') || 'atlas',
    unit: params.get('unit') || '',
    event: params.get('event') || '',
    q: params.get('q') || '',
    order: params.get('order') || 'release',
  };
}

export function buildHash({mode = 'atlas', unit = '', event = '', q = '', order = 'release'} = {}) {
  const params = new URLSearchParams();
  if (mode) params.set('mode', mode);
  if (unit) params.set('unit', unit);
  if (event) params.set('event', event);
  if (q) params.set('q', q);
  if (order && order !== 'release') params.set('order', order);
  return '#' + params.toString();
}
