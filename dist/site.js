(() => {
  'use strict';

  const berlinDateTime = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Europe/Berlin',
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
  });
  const feedback = new WeakMap();
  const churches = ['marktkirche', 'neustaedter-kirche', 'kreuzkirche', 'auferstehungskirche'];
  const normalize = value => String(value || '').normalize('NFC').toLocaleLowerCase('de-DE')
    .replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
  const slugify = value => normalize(value).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const eventUrl = id => id ? `termine.html#termin-${encodeURIComponent(id)}` : 'termine.html';
  const berlinParts = timestamp => Object.fromEntries(
    berlinDateTime.formatToParts(timestamp).map(({ type, value }) => [type, value]),
  );
  const liveStatus = document.getElementById('live-status');
  let announcementFrame;

  function announce(message) {
    if (!liveStatus) return;
    liveStatus.textContent = '';
    window.cancelAnimationFrame(announcementFrame);
    announcementFrame = window.requestAnimationFrame(() => { liveStatus.textContent = message; });
  }

  function readJson(id) {
    try {
      return JSON.parse(document.getElementById(id)?.textContent || 'null');
    } catch {
      return null;
    }
  }

  function webUrl(value, allowLocalFile = false) {
    if (!value) return '';
    try {
      const url = new URL(value, document.baseURI);
      return ['https:', 'http:'].includes(url.protocol) ||
        (allowLocalFile && location.protocol === 'file:' && url.protocol === 'file:') ? url.href : '';
    } catch {
      return '';
    }
  }

  function initNavigation() {
    const menu = document.getElementById('nav-toggle');
    const navigation = document.getElementById('site-nav');
    if (!menu || !navigation) return;
    const masthead = menu.closest('.masthead');

    function setOpen(open, restoreFocus = false) {
      menu.setAttribute('aria-expanded', String(open));
      menu.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
      navigation.dataset.collapsed = String(!open);
      if (restoreFocus) menu.focus();
    }

    setOpen(false);
    menu.addEventListener('click', () => setOpen(menu.getAttribute('aria-expanded') !== 'true'));
    navigation.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (!link || menu.getAttribute('aria-expanded') !== 'true') return;
      const samePageAnchor = link.hash && link.href.split('#')[0] === location.href.split('#')[0];
      setOpen(false, !samePageAnchor);
    });
    document.addEventListener('click', event => {
      if (masthead && !masthead.contains(event.target) && menu.getAttribute('aria-expanded') === 'true') {
        setOpen(false, navigation.contains(document.activeElement));
      }
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        setOpen(false, true);
      }
    });
    window.matchMedia('(min-width: 62em)').addEventListener('change', () => setOpen(false));
  }

  function initScrollUi() {
    const masthead = document.querySelector('.masthead');
    const button = document.getElementById('back-to-top');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

    function update() {
      const offset = window.scrollY;
      masthead?.classList.toggle('is-scrolled', offset > 12);
      button?.classList.toggle('is-visible', offset > 480);
    }

    if (masthead && 'ResizeObserver' in window) {
      new ResizeObserver(() => {
        document.documentElement.style.setProperty('--masthead-height', `${masthead.offsetHeight}px`);
      }).observe(masthead);
    }
    if (button) {
      button.addEventListener('click', () => {
        focusMain();
        window.scrollTo({ top: 0, behavior: reducedMotion.matches ? 'auto' : 'smooth' });
      });
    }
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('pageshow', update);
    update();
  }

  function focusMain() {
    const main = document.getElementById('inhalt');
    if (!main) return;
    if (!main.hasAttribute('tabindex')) main.tabIndex = -1;
    main.focus({ preventScroll: true });
  }

  function initFontToggle() {
    const toggle = document.getElementById('font-size-toggle');
    if (!toggle) return;
    const storageKey = 'ekeschwege_font_large';
    let large = document.documentElement.classList.contains('font-large');
    try {
      large = localStorage.getItem(storageKey) === 'true';
    } catch {
      // The control still works when storage is disabled.
    }

    function apply() {
      document.documentElement.classList.toggle('font-large', large);
      toggle.setAttribute('aria-pressed', String(large));
    }

    toggle.setAttribute('aria-label', 'A+ Größere Schrift');
    apply();
    toggle.addEventListener('click', () => {
      large = !large;
      apply();
      try {
        localStorage.setItem(storageKey, String(large));
      } catch {
        // Keep the change available for the current page.
      }
    });
  }

  function initSpotlight() {
    const card = document.getElementById('next-service');
    const entries = readJson('next-services-data');
    const week = [...document.querySelectorAll('.week .event[data-start]')]
      .map(row => ({ row, start: Date.parse(row.dataset.start) }));
    if ((!card || !Array.isArray(entries)) && !week.length) return;

    const services = (Array.isArray(entries) ? entries : []).filter(entry => entry?.title)
      .map(entry => ({ ...entry, start: Date.parse(entry.start_iso) }))
      .filter(entry => Number.isFinite(entry.start)).sort((a, b) => a.start - b.start);
    const date = card?.querySelector('#next-service-date');
    const time = card?.querySelector('#next-service-time');
    const title = card?.querySelector('#next-service-title');
    const venue = card?.querySelector('#next-service-venue');
    const meta = card?.querySelector('.next-service-meta');
    const link = card?.querySelector('#next-service-link');
    const button = card?.querySelector('#next-service-ics');
    const share = card?.querySelector('.share-button');
    const directions = card?.querySelector('#next-service-directions');
    const calendar = 'termine.html?art=Gottesdienst';
    let current;
    let timer;

    function render(service) {
      if (meta) meta.hidden = !service;
      for (const element of [date, time, venue, button, share]) {
        if (element) element.hidden = !service;
      }
      if (link) link.href = service?.church_url || calendar;
      if (title) title.textContent = service?.title || 'Aktuell ist kein weiterer Gottesdienst eingetragen.';
      if (directions) {
        const church = churches.includes(service?.church_slug) ? `${service.church_slug}.html` : '';
        const href = webUrl(service?.map_url, true) || (church ? `${church}#visit-title` : '');
        directions.hidden = !href;
        if (href) directions.href = href;
      }
      if (!service) return;

      const dateLabel = service.date_label || new Intl.DateTimeFormat('de-DE', {
        dateStyle: 'long', timeZone: 'Europe/Berlin',
      }).format(service.start);
      const { hour, minute } = berlinParts(service.start);
      const timeLabel = service.time_label || `${hour}:${minute} Uhr`;
      for (const [element, label] of [[date, dateLabel], [time, timeLabel]]) {
        if (!element) continue;
        if (element.textContent !== label) element.textContent = label;
        if (element.matches('time')) element.dateTime = service.start_iso;
      }
      if (venue) venue.textContent = service.venue || '';
      if (button) {
        clearButtonFeedback(button);
        button.setAttribute('aria-label', `In den Kalender: ${service.title}`);
        Object.assign(button.dataset, {
          icsId: service.id || '',
          icsTitle: service.title,
          icsStart: service.start_iso,
          icsEnd: service.end_iso || '',
          icsVenue: service.venue || '',
          icsUrl: service.source_url || service.url || '',
          icsDescription: service.excerpt || '',
        });
      }
      if (share) {
        clearButtonFeedback(share);
        share.setAttribute('aria-label', `Teilen: ${service.title}`);
        Object.assign(share.dataset, {
          shareTitle: service.title,
          shareText: [dateLabel, timeLabel, service.venue].filter(Boolean).join(' · '),
          shareUrl: service.share_url || eventUrl(service.id),
        });
      }
    }

    function refresh() {
      window.clearTimeout(timer);
      const now = Date.now();
      const next = services.find(service => service.start > now);
      if (Array.isArray(entries) && current !== (next || null)) {
        current = next || null;
        render(current);
      }

      const nextWeek = Math.min(...week.filter(item => item.start > now).map(item => item.start));
      for (const { row, start } of week) row.hidden = Number.isFinite(nextWeek) && start <= now;
      const nextUpdate = Math.min(next?.start ?? Infinity, nextWeek);
      if (Number.isFinite(nextUpdate)) {
        timer = window.setTimeout(refresh, Math.min(nextUpdate - now, 2147483647));
      }
    }

    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) refresh();
    });
    refresh();
  }

  function initCalendar() {
    const filters = document.getElementById('event-filters');
    const results = document.getElementById('event-results');
    if (!filters || !results) return;

    const categoryChips = [...filters.querySelectorAll('[data-filter-category]')];
    const timeChips = [...filters.querySelectorAll('[data-filter-time]')];
    const venue = filters.querySelector('#ort');
    const search = filters.querySelector('#suche');
    const status = document.getElementById('event-status');
    const empty = document.getElementById('event-empty');
    const monthGroups = [...results.querySelectorAll('.month-group')].map(element => ({
      element,
      events: [...element.querySelectorAll('.event')],
    }));
    const rows = [...results.querySelectorAll('.event')].map(element => ({
      element,
      category: element.dataset.category,
      date: element.dataset.date || element.querySelector('.date[datetime]')?.dateTime.slice(0, 10) || '',
      venue: slugify(element.dataset.venue),
      church: slugify(element.dataset.church),
      search: normalize(`${element.dataset.search || element.textContent} ${element.dataset.venue || ''}`),
    }));
    const earliest = rows.map(row => row.date)
      .filter(date => /^\d{4}-\d{2}-\d{2}$/.test(date) && Number.isFinite(Date.parse(date))).sort()[0];
    const categories = new Map(categoryChips.map(({ dataset }) => [
      slugify(dataset.filterCategory), dataset.filterCategory,
    ]));
    const timeframes = ['woche', 'wochenende', 'monat', 'weihnachten'];
    let category = '';
    let timeframe = 'alle';
    let extraVenue;
    let urlTimer;

    function matchesVenue(row, place) {
      return !place || row.venue === place || row.church === place ||
        (churches.includes(place) && `-${row.venue}-`.includes(`-${place}-`));
    }

    function setVenue(value) {
      if (!venue) return;
      extraVenue?.remove();
      extraVenue = undefined;
      const place = slugify(value);
      const option = [...venue.options].find(item => slugify(item.value) === place);
      if (!option && place && (churches.includes(place) || rows.some(row => matchesVenue(row, place)))) {
        extraVenue = new Option(value, value);
        venue.add(extraVenue);
      }
      venue.value = option?.value || extraVenue?.value || '';
    }

    function updateResults() {
      const { year, month, day } = berlinParts(Date.now());
      const today = `${year}-${month}-${day}`;
      const reference = earliest > today ? earliest : today;
      const stamp = Date.parse(reference);
      const dateOffset = days => new Date(stamp + days * 86400000).toISOString().slice(0, 10);
      const weekday = new Date(stamp).getUTCDay();
      const untilFriday = weekday > 0 && weekday < 5 ? 5 - weekday : 0;
      const weekendStart = dateOffset(untilFriday);
      const weekendEnd = dateOffset((7 - weekday) % 7);
      const weekEnd = dateOffset(7);
      const matchesTime = {
        alle: () => true,
        woche: date => date >= reference && date < weekEnd,
        wochenende: date => date >= weekendStart && date <= weekendEnd,
        monat: date => date.slice(0, 7) === reference.slice(0, 7),
        weihnachten: date => /-12-2[4-6]$/.test(date),
      }[timeframe];
      const place = slugify(venue?.value);
      const query = normalize(search?.value);
      const terms = query ? query.split(/\s+/) : [];
      const counts = new Map();
      let total = 0;
      let count = 0;
      for (const row of rows) {
        const matchesContext = matchesVenue(row, place) &&
          matchesTime(row.date) && terms.every(term => row.search.includes(term));
        if (matchesContext) {
          total++;
          counts.set(row.category, (counts.get(row.category) || 0) + 1);
        }
        const visible = matchesContext && (!category || row.category === category);
        row.element.hidden = !visible;
        if (visible) count++;
      }
      for (const { element, events } of monthGroups) {
        element.hidden = !events.some(event => !event.hidden);
      }
      if (status) {
        const message = count === 0 ? 'Keine Termine gefunden' :
          count === 1 ? '1 Termin gefunden' : `${count} Termine gefunden`;
        if (status.textContent !== message) status.textContent = message;
      }
      if (empty) empty.hidden = count !== 0;
      for (const chip of categoryChips) {
        const value = chip.dataset.filterCategory;
        chip.setAttribute('aria-pressed', String(value === category));
        const badge = chip.querySelector('.chip-count');
        if (badge) {
          const label = String(value ? counts.get(value) || 0 : total);
          if (badge.textContent !== label) badge.textContent = label;
        }
      }
      for (const chip of timeChips) {
        chip.setAttribute('aria-pressed', String(chip.dataset.filterTime === timeframe));
      }
    }

    function applyUrl() {
      window.clearTimeout(urlTimer);
      const params = new URLSearchParams(location.search);
      category = categories.get(slugify(params.get('art'))) || '';
      const time = params.get('zeit');
      timeframe = timeframes.includes(time) ? time : 'alle';
      setVenue(params.get('ort'));
      if (search) search.value = params.get('q') || '';
      updateResults();
    }

    function syncUrl() {
      try {
        const url = new URL(location.href);
        for (const [key, value] of Object.entries({
          art: category, ort: venue?.value, zeit: timeframe === 'alle' ? '' : timeframe, q: search?.value.trim(),
        })) {
          if (value) url.searchParams.set(key, value);
          else url.searchParams.delete(key);
        }
        if (url.href !== location.href) history.replaceState(history.state, '', url);
      } catch {
        // Filtering still works when local browsing blocks URL changes.
      }
    }

    function commitFilters() {
      window.clearTimeout(urlTimer);
      updateResults();
      syncUrl();
    }

    function resetFilters() {
      category = '';
      timeframe = 'alle';
      setVenue('');
      if (search) search.value = '';
      commitFilters();
    }

    filters.addEventListener('click', event => {
      const chip = event.target.closest('[data-filter-category], [data-filter-time]');
      if (!chip) return;
      if ('filterCategory' in chip.dataset) category = chip.dataset.filterCategory;
      else timeframe = timeframes.includes(chip.dataset.filterTime) ? chip.dataset.filterTime : 'alle';
      commitFilters();
    });
    filters.addEventListener('submit', event => event.preventDefault());
    venue?.addEventListener('change', commitFilters);
    search?.addEventListener('input', () => {
      updateResults();
      window.clearTimeout(urlTimer);
      urlTimer = window.setTimeout(syncUrl, 250);
    });
    filters.addEventListener('reset', event => {
      event.preventDefault();
      resetFilters();
    });
    document.addEventListener('click', event => {
      const reset = event.target.closest('#filter-reset, [data-reset-filters]');
      if (!reset) return;
      event.preventDefault();
      resetFilters();
      if (empty?.contains(reset) && empty.hidden) (categoryChips[0] || venue || search)?.focus();
    });
    window.addEventListener('popstate', applyUrl);
    filters.hidden = false;
    applyUrl();
  }

  function escapeCalendarText(value) {
    return String(value || '').replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, '')
      .replace(/\\/g, '\\\\').replace(/\r\n|\r|\n/g, '\\n').replace(/[;,]/g, '\\$&');
  }

  function foldCalendarLine(line) {
    const encoder = new TextEncoder();
    let folded = '';
    let bytes = 0;
    for (const character of line) {
      const size = encoder.encode(character).length;
      if (bytes + size > 75) {
        folded += '\r\n ';
        bytes = 1;
      }
      folded += character;
      bytes += size;
    }
    return folded;
  }

  function calendarTimestamp(timestamp) {
    const { year, month, day, hour, minute, second } = berlinParts(timestamp);
    return `${year}${month}${day}T${hour}${minute}${second}`;
  }

  function clearButtonFeedback(button) {
    const previous = feedback.get(button);
    if (!previous) return;
    window.clearTimeout(previous.timer);
    button.replaceChildren(...previous.content);
    if (previous.label === null) button.removeAttribute('aria-label');
    else button.setAttribute('aria-label', previous.label);
    button.classList.remove(previous.state);
    feedback.delete(button);
  }

  function showButtonFeedback(button, message, state) {
    clearButtonFeedback(button);
    const content = [...button.childNodes];
    const label = button.getAttribute('aria-label');
    if (label === null) button.setAttribute('aria-label', button.textContent.trim());

    const original = document.createElement('span');
    original.className = 'button-feedback-original';
    original.append(...content);
    const confirmation = document.createElement('span');
    confirmation.className = 'button-feedback';
    confirmation.setAttribute('aria-hidden', 'true');
    confirmation.textContent = state === 'is-error' ? 'Fehler' : message;
    button.replaceChildren(original, confirmation);
    button.classList.add(state);
    const timer = window.setTimeout(() => clearButtonFeedback(button), 2000);
    feedback.set(button, { content, label, state, timer });
    announce(message);
  }

  async function copyText(value) {
    try {
      if (window.isSecureContext && navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(value);
        return true;
      }
    } catch {
      // The legacy fallback also works in contexts that restrict the Clipboard API.
    }

    const previousFocus = document.activeElement;
    const selection = window.getSelection();
    const previousRanges = Array.from({ length: selection?.rangeCount || 0 }, (_, index) => selection.getRangeAt(index));
    const field = document.createElement('textarea');
    field.value = value;
    field.contentEditable = 'true';
    field.readOnly = false;
    field.tabIndex = -1;
    field.inputMode = 'none';
    Object.assign(field.style, {
      position: 'fixed', top: '0', left: '0', width: '1px', height: '1px', fontSize: '16px', opacity: '0',
    });
    const container = document.querySelector('#detail-modal[open]') || document.body;
    container.append(field);
    try {
      field.focus({ preventScroll: true });
      if (selection) {
        const range = document.createRange();
        range.selectNodeContents(field);
        selection.removeAllRanges();
        selection.addRange(range);
      }
      field.select();
      field.setSelectionRange(0, value.length);
      return document.execCommand('copy');
    } catch {
      return false;
    } finally {
      field.remove();
      previousFocus?.focus({ preventScroll: true });
      if (selection && previousRanges.length) {
        selection.removeAllRanges();
        for (const range of previousRanges) selection.addRange(range);
      }
    }
  }

  function initShareButtons() {
    const pending = new WeakSet();
    document.addEventListener('click', async event => {
      const button = event.target.closest('.share-button');
      if (!button) return;
      event.preventDefault();
      if (pending.has(button)) return;

      const { shareTitle: title, shareText: text, shareUrl: rawUrl } = button.dataset;
      let url;
      try {
        const target = new URL(rawUrl || 'termine.html', location.href);
        const calendar = new URL('termine.html', location.href);
        const local = target.protocol === calendar.protocol &&
          target.origin === calendar.origin && target.pathname === calendar.pathname;
        url = local ? target.href : calendar.href;
      } catch {
        showButtonFeedback(button, 'Teilen fehlgeschlagen', 'is-error');
        return;
      }
      const shareData = { title, text, url };
      const fallback = [[title, text].filter(Boolean).join(' – '), url].filter(Boolean).join('\n');

      function report(message, state) {
        if (button.dataset.shareTitle === title && button.dataset.shareText === text &&
            button.dataset.shareUrl === rawUrl) {
          showButtonFeedback(button, message, state);
        }
      }

      pending.add(button);
      try {
        try {
          if (navigator.share && (!navigator.canShare || navigator.canShare(shareData))) {
            await navigator.share(shareData);
            report('Geteilt ✓', 'is-shared');
            return;
          }
        } catch (error) {
          if (error?.name === 'AbortError') return;
        }
        if (await copyText(fallback)) report('Kopiert ✓', 'is-copied');
        else report('Kopieren fehlgeschlagen', 'is-error');
      } finally {
        pending.delete(button);
      }
    });
  }

  function initCopyButtons() {
    document.addEventListener('click', async event => {
      const button = event.target.closest('.copy-button');
      if (!button) return;
      event.preventDefault();
      const value = button.dataset.copyText;
      if (!value) return;
      if (await copyText(value)) showButtonFeedback(button, 'Kopiert ✓', 'is-copied');
      else showButtonFeedback(button, 'Kopieren fehlgeschlagen', 'is-error');
    });
  }

  function initInteractiveMap() {
    const data = document.querySelector('.map-card #map-spots-data');
    const card = data?.closest('.map-card');
    const detail = card?.querySelector('#map-detail');
    if (!detail) return;

    const entries = readJson('map-spots-data');
    if (!Array.isArray(entries)) return;
    const spots = new Map(entries.filter(spot => spot?.id && spot.title).map(spot => [spot.id, spot]));
    const controls = [...card.querySelectorAll('[data-map-spot], [data-map-select]')];
    const controlId = control => control.dataset.mapSpot || control.dataset.mapSelect;
    let active;

    function select(id, render = true) {
      const spot = spots.get(id);
      if (!spot || id === active) return;
      active = id;
      for (const control of controls) {
        const selected = controlId(control) === id;
        control.classList.toggle('is-active', selected);
        control.setAttribute('aria-pressed', String(selected));
      }
      if (!render) return;

      const content = document.createDocumentFragment();
      for (const [tag, value] of [
        ['h3', spot.title],
        ['p', spot.subtitle],
        ['address', spot.address],
        ['p', spot.hours_or_note],
      ]) {
        if (!value) continue;
        const element = document.createElement(tag);
        element.textContent = value;
        content.append(element);
      }
      const actions = document.createElement('div');
      actions.className = 'map-detail-actions';
      const phone = String(spot.phone_href || '').replace(/[ ().-]/g, '');
      let detailUrl = '';
      try {
        if (spot.detail_url) {
          const target = new URL(spot.detail_url, location.href);
          if (!['javascript:', 'data:'].includes(target.protocol)) detailUrl = target.href;
        }
      } catch {
        // A malformed detail URL can be omitted from the selection.
      }
      for (const [href, label] of [
        [/^\+?\d+$/.test(phone) ? `tel:${phone}` : '', spot.phone || 'Anrufen'],
        [detailUrl, spot.detail_label || 'Kirchenseite ansehen'],
        [webUrl(spot.map_url), 'Auf OpenStreetMap öffnen'],
      ]) {
        if (!href) continue;
        const link = document.createElement('a');
        link.className = 'text-link';
        link.href = href;
        link.textContent = label;
        actions.append(link);
      }
      if (actions.childElementCount) content.append(actions);
      detail.replaceChildren(content);
    }

    for (const control of controls) {
      control.addEventListener('click', () => select(controlId(control)));
      if (!control.matches('[data-map-spot]')) continue; // Pills are native buttons.
      control.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        select(controlId(control));
      });
    }
    const initial = controls.find(control => control.getAttribute('aria-pressed') === 'true') ||
      controls.find(control => controlId(control) === 'marktkirche') || controls[0];
    if (initial) select(controlId(initial), !detail.textContent.trim());
  }

  function initDetailModal() {
    const dialog = document.getElementById('detail-modal');
    if (typeof dialog?.showModal !== 'function') return;

    const events = readJson('events-detail-data');
    const posts = readJson('posts-detail-data');
    const [eyebrow, title, meta, body, actions] = ['eyebrow', 'title', 'meta', 'body', 'actions']
      .map(part => document.getElementById(`detail-modal-${part}`));
    if (!eyebrow || !title || !meta || !body || !actions) return;

    const statusParent = liveStatus?.parentNode;
    const statusNext = liveStatus?.nextSibling;
    let returnFocus;
    let openedHash;

    function addLink(value, label, className = 'text-link', allowLocalFile = false) {
      const href = webUrl(value, allowLocalFile);
      if (!href) return;
      const link = document.createElement('a');
      link.href = href;
      link.textContent = label;
      link.className = className;
      actions.append(link);
    }

    function addButton(className, label, fields) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = className;
      button.textContent = label;
      Object.assign(button.dataset, fields);
      actions.append(button);
    }

    function open(data, isEvent, trigger, hash) {
      if (!data?.title) return false;
      returnFocus = trigger;
      openedHash = hash;

      eyebrow.textContent = data.category || (isEvent ? 'Termin' : 'Aktuelles');
      title.textContent = data.title;
      let time = data.time_label;
      if (isEvent && /^\d{1,2}:\d{2} Uhr$/.test(time) && /^\d{1,2}:\d{2}$/.test(data.end_time)) {
        time = `${time.slice(0, -4)}–${data.end_time} Uhr`;
      }
      const details = [data.date_label, isEvent && time, isEvent && data.venue].filter(Boolean).join(' · ');
      meta.textContent = details;
      meta.hidden = !details;

      const description = isEvent ? data.description : data.body;
      const paragraphs = Array.isArray(description) ? description : String(description || '').split(/\r?\n/);
      body.replaceChildren();
      for (const paragraph of paragraphs) {
        if (typeof paragraph !== 'string' || !paragraph.trim()) continue;
        const element = document.createElement('p');
        element.textContent = paragraph.trim();
        body.append(element);
      }

      actions.replaceChildren();
      if (isEvent) {
        addLink(data.church_url, 'Kirche entdecken', 'text-link', true);
        addLink(data.map_url, 'Anfahrt auf OpenStreetMap');
        if (data.start_iso) {
          addButton('ics-button', 'In den Kalender', {
            icsId: data.id || '',
            icsTitle: data.title,
            icsStart: data.start_iso,
            icsEnd: data.end_iso || '',
            icsVenue: data.venue || '',
            icsUrl: data.source_url || '',
            icsDescription: paragraphs.join('\n\n'),
          });
        }
        addButton('share-button', 'Teilen', {
          shareTitle: data.title, shareText: details, shareUrl: data.share_url || eventUrl(data.id),
        });
      }
      addLink(data.source_url, 'Original auf ekeschwege.de', 'detail-modal-source');

      if (liveStatus) dialog.append(liveStatus);
      if (!dialog.open) dialog.showModal();
      dialog.scrollTop = 0;
      dialog.querySelector('[data-close-modal]')?.focus({ preventScroll: true });
      return true;
    }

    function openFromHash() {
      if (location.pathname.split('/').pop() !== 'termine.html') return;
      const hash = location.hash;
      if (hash.startsWith('#termin-')) {
        let id;
        try {
          id = decodeURIComponent(hash.slice('#termin-'.length));
        } catch {
          return;
        }
        const trigger = document.querySelector(`[data-open-event="${CSS.escape(id)}"]`);
        if (open(events?.[id], true, trigger, hash)) return;
      }
      if (openedHash && dialog.open) dialog.close();
    }

    dialog.addEventListener('click', event => {
      if (event.target === dialog || event.target.closest('[data-close-modal]')) dialog.close();
    });
    dialog.addEventListener('close', () => {
      if (dialog.open) return;
      if (statusParent) statusParent.insertBefore(liveStatus, statusNext);
      if (openedHash && location.hash === openedHash) {
        try {
          const url = new URL(location.href);
          url.hash = '';
          history.replaceState(history.state, '', url);
        } catch {
          // Closing the dialog still works when local browsing blocks URL changes.
        }
      }
      openedHash = undefined;
      if (returnFocus?.isConnected && returnFocus.getClientRects().length) {
        returnFocus.focus({ preventScroll: true });
      } else {
        focusMain();
      }
    });
    document.addEventListener('click', event => {
      const trigger = event.target.closest('[data-open-event], [data-open-post]');
      if (!trigger) return;
      const { openEvent, openPost } = trigger.dataset;
      if (open(openEvent ? events?.[openEvent] : posts?.[openPost], Boolean(openEvent), trigger)) {
        event.preventDefault();
      }
    });
    window.addEventListener('hashchange', openFromHash);
    openFromHash();
  }

  function initDistrictFinder() {
    const finder = document.querySelector('.district-finder');
    const cards = [...document.querySelectorAll('#pfarraemter .pastor-card[data-district]')];
    if (!finder || !cards.length) return;
    const buttons = [...finder.querySelectorAll('[data-district-filter]')];

    finder.addEventListener('click', event => {
      const button = event.target.closest('[data-district-filter]');
      if (!button) return;
      const district = slugify(button.dataset.districtFilter);
      const matches = cards.filter(card => slugify(card.dataset.district) === district);
      for (const chip of buttons) chip.setAttribute('aria-pressed', String(chip === button));
      for (const card of cards) {
        const highlighted = matches.includes(card);
        card.classList.toggle('is-highlighted', highlighted);
        card.hidden = matches.length > 0 && !highlighted;
      }
      const count = matches.length;
      const name = button.textContent.trim();
      announce(count === 0 ? 'Alle Pfarrämter werden angezeigt.' :
        count === 1 ? `Ein Pfarramt für ${name} wird angezeigt.` : `${count} Pfarrämter für ${name} werden angezeigt.`);
    });
  }

  function downloadCalendarEvent(button) {
    const {
      icsTitle: title, icsStart, icsEnd, icsVenue: venue, icsId, icsSlug, icsUrl, icsDescription,
    } = button.dataset;
    const start = Date.parse(icsStart);
    if (!title || !Number.isFinite(start)) throw new Error('Ungültiger Kalendertermin');
    const parsedEnd = Date.parse(icsEnd);
    const end = parsedEnd > start ? parsedEnd : start + 3600000;
    const stamp = new Date().toISOString().replace(/[-:]|\.\d{3}/g, '');
    const trigger = button.closest('.event, .christmas-item')?.querySelector('[data-open-event]');
    const id = slugify(icsId || trigger?.dataset.openEvent || icsSlug);
    const slug = [start, slugify(title).slice(0, 25), slugify(venue).slice(0, 12)].filter(Boolean).join('-');
    const url = webUrl(icsUrl, true);
    const lines = [
      'BEGIN:VCALENDAR',
      'VERSION:2.0',
      'PRODID:-//Ev. Kirchengemeinde Eschwege//Website//DE',
      'BEGIN:VTIMEZONE',
      'TZID:Europe/Berlin',
      'BEGIN:DAYLIGHT',
      'DTSTART:19960331T020000',
      'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU',
      'TZOFFSETFROM:+0100',
      'TZOFFSETTO:+0200',
      'TZNAME:CEST',
      'END:DAYLIGHT',
      'BEGIN:STANDARD',
      'DTSTART:19961027T030000',
      'RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU',
      'TZOFFSETFROM:+0200',
      'TZOFFSETTO:+0100',
      'TZNAME:CET',
      'END:STANDARD',
      'END:VTIMEZONE',
      'BEGIN:VEVENT',
      `UID:${id || slug}@ekeschwege.de`,
      `DTSTAMP:${stamp}`,
      `DTSTART;TZID=Europe/Berlin:${calendarTimestamp(start)}`,
      `DTEND;TZID=Europe/Berlin:${calendarTimestamp(end)}`,
      `SUMMARY:${escapeCalendarText(title)}`,
      `LOCATION:${escapeCalendarText(venue)}`,
      `DESCRIPTION:${escapeCalendarText(icsDescription?.trim() || url)}`,
    ];
    if (url) lines.push(`URL:${url}`);
    lines.push('END:VEVENT', 'END:VCALENDAR');

    const file = new Blob([`${lines.map(foldCalendarLine).join('\r\n')}\r\n`], {
      type: 'text/calendar;charset=utf-8',
    });
    const link = document.createElement('a');
    const objectUrl = URL.createObjectURL(file);
    link.href = objectUrl;
    link.download = `${slugify(title).slice(0, 100) || 'termin'}.ics`;
    link.tabIndex = -1;
    link.setAttribute('aria-hidden', 'true');
    Object.assign(link.style, { position: 'fixed', opacity: '0', pointerEvents: 'none' });
    const container = button.closest('dialog[open]') || document.body;
    try {
      container.append(link);
      link.click();
    } finally {
      window.setTimeout(() => {
        link.remove();
        URL.revokeObjectURL(objectUrl);
      }, 1500);
    }

    showButtonFeedback(button, 'Gespeichert ✓', 'is-saved');
  }

  initFontToggle();
  initNavigation();
  initScrollUi();
  initSpotlight();
  initCalendar();
  initShareButtons();
  initCopyButtons();
  initInteractiveMap();
  initDistrictFinder();
  initDetailModal();
  document.addEventListener('click', event => {
    if (event.target.closest('[data-print-page]')) window.print();
    const button = event.target.closest('.ics-button');
    if (!button) return;
    event.preventDefault();
    try {
      downloadCalendarEvent(button);
    } catch {
      showButtonFeedback(button, 'Kalenderdatei konnte nicht gespeichert werden.', 'is-error');
    }
  });
})();
