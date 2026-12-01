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
  const berlinParts = timestamp => Object.fromEntries(
    berlinDateTime.formatToParts(timestamp).map(({ type, value }) => [type, value]),
  );

  function webUrl(value) {
    if (!value) return '';
    try {
      const url = new URL(value, document.baseURI);
      return ['https:', 'http:'].includes(url.protocol) ? url.href : '';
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
      menu.textContent = open ? 'Schließen' : 'Menü';
      navigation.dataset.collapsed = String(!open);
      if (restoreFocus) menu.focus();
    }

    setOpen(false);
    menu.hidden = false;
    menu.addEventListener('click', () => setOpen(menu.getAttribute('aria-expanded') !== 'true'));
    navigation.addEventListener('click', event => {
      if (event.target.closest('a') && menu.getAttribute('aria-expanded') === 'true') {
        setOpen(false, true);
      }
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
      if (button) button.hidden = offset <= 480;
    }

    if (masthead && 'ResizeObserver' in window) {
      new ResizeObserver(() => {
        document.documentElement.style.setProperty('--masthead-height', `${masthead.offsetHeight}px`);
      }).observe(masthead);
    }
    button?.addEventListener('click', () => {
      masthead?.querySelector('.brand')?.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: reducedMotion.matches ? 'auto' : 'smooth' });
    });
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('pageshow', update);
    update();
  }

  function initFontToggle() {
    const toggle = document.getElementById('font-size-toggle');
    const storageKey = 'ekeschwege_font_large';
    let large = false;
    try {
      large = localStorage.getItem(storageKey) === 'true';
    } catch {
      // The control still works when storage is disabled.
    }

    function apply() {
      document.documentElement.classList.toggle('font-large', large);
      if (!toggle) return;
      toggle.setAttribute('aria-pressed', String(large));
      toggle.setAttribute('aria-label', large ? 'Normale Schriftgröße verwenden' : 'Schriftgröße vergrößern');
      toggle.textContent = large ? 'A' : 'A+';
    }

    apply();
    toggle?.addEventListener('click', () => {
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
    const data = document.getElementById('next-services-data');
    if (!card || !data) return;

    let services;
    try {
      const entries = JSON.parse(data.textContent);
      if (!Array.isArray(entries)) return;
      services = entries.filter(entry => entry && entry.title)
        .map(entry => ({ ...entry, start: Date.parse(entry.start_iso) }))
        .filter(entry => Number.isFinite(entry.start))
        .sort((a, b) => a.start - b.start);
    } catch {
      return;
    }
    if (!services.length) return;

    const date = card.querySelector('#next-service-date');
    const time = card.querySelector('#next-service-time');
    const title = card.querySelector('#next-service-title');
    const venue = card.querySelector('#next-service-venue');
    const link = card.querySelector('#next-service-link');
    const button = card.querySelector('#next-service-ics');
    const share = card.querySelector('.share-button');
    let directions;
    let current;
    let timer;

    function refresh() {
      window.clearTimeout(timer);
      const now = Date.now();
      const next = services.find(service => service.start > now);
      const service = next || services[services.length - 1];
      if (service !== current) {
        current = service;
        const dateLabel = service.date_label || new Intl.DateTimeFormat('de-DE', {
          dateStyle: 'long', timeZone: 'Europe/Berlin',
        }).format(service.start);
        const { hour, minute } = berlinParts(service.start);
        const timeLabel = service.time_label || `${hour}:${minute} Uhr`;
        if (date) {
          date.textContent = dateLabel;
          if (date.matches('time')) date.dateTime = service.start_iso;
        }
        if (time) {
          time.textContent = timeLabel;
          if (time.matches('time')) time.dateTime = service.start_iso;
        }
        if (title) title.textContent = service.title;
        if (venue) venue.textContent = service.venue;
        if (link) {
          const church = churches.includes(service.church_slug) ? `${service.church_slug}.html` : '';
          link.href = service.church_url || church || service.url;
          if (!service.church_url) link.textContent = church ? 'Kirche & Anfahrt' : 'Zum Gottesdienst';
          if (church && service.church_url === `${church}#kirchentermine`) {
            if (!directions) {
              directions = document.createElement('a');
              directions.className = 'text-link';
              directions.textContent = 'Anfahrt zur Kirche';
              link.after(directions);
            }
            directions.href = `${church}#visit-title`;
            directions.hidden = false;
          } else if (directions) {
            directions.hidden = true;
          }
        }
        if (button) {
          clearButtonFeedback(button);
          button.setAttribute('aria-label', `${service.title} in den Kalender übernehmen`);
          Object.assign(button.dataset, {
            icsTitle: service.title,
            icsStart: service.start_iso,
            icsEnd: service.end_iso || '',
            icsVenue: service.venue || '',
            icsUrl: service.url || '',
            icsDescription: service.excerpt || '',
          });
        }
        if (share) {
          clearButtonFeedback(share);
          if (share.hasAttribute('aria-label')) {
            share.setAttribute('aria-label', `${service.title} teilen`);
          }
          Object.assign(share.dataset, {
            shareTitle: service.title,
            shareText: [dateLabel, timeLabel, service.venue].filter(Boolean).join(' · '),
            shareUrl: service.url || service.church_url || '',
          });
        }
      }
      if (next && next !== services[services.length - 1]) {
        timer = window.setTimeout(refresh, Math.min(next.start - now, 2147483647));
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
    const categorySelect = filters.querySelector('#art');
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
    const categories = new Map([
      ...categoryChips.map(chip => chip.dataset.filterCategory),
      ...Array.from(categorySelect?.options || [], option => option.value),
    ].map(value => [slugify(value), value]));
    let category = '';
    let timeframe = 'alle';
    let extraVenue;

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
      const weekEnd = new Date(Date.parse(reference) + 7 * 86400000).toISOString().slice(0, 10);
      const place = slugify(venue?.value);
      const query = normalize(search?.value);
      const terms = query ? query.split(/\s+/) : [];
      const counts = new Map();
      let total = 0;
      let count = 0;
      for (const row of rows) {
        const matchesTime = timeframe === 'alle' || (row.date >= reference && (
          timeframe === 'woche' ? row.date < weekEnd : row.date.slice(0, 7) === reference.slice(0, 7)
        ));
        const matchesContext = matchesVenue(row, place) &&
          matchesTime && terms.every(term => row.search.includes(term));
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
      const params = new URLSearchParams(location.search);
      category = categories.get(slugify(params.get('art'))) || '';
      const time = params.get('zeit');
      timeframe = ['woche', 'monat'].includes(time) ? time : 'alle';
      if (categorySelect) categorySelect.value = category;
      setVenue(params.get('ort'));
      if (search) search.value = params.get('q') || '';
      updateResults();
    }

    function commitFilters() {
      updateResults();
      const url = new URL(location.href);
      for (const [key, value] of Object.entries({
        art: category, ort: venue?.value, zeit: timeframe === 'alle' ? '' : timeframe, q: search?.value.trim(),
      })) {
        if (value) url.searchParams.set(key, value);
        else url.searchParams.delete(key);
      }
      if (url.href !== location.href) history.replaceState(history.state, '', url);
    }

    function resetFilters() {
      category = '';
      timeframe = 'alle';
      setVenue('');
      if (categorySelect) categorySelect.value = '';
      if (search) search.value = '';
      commitFilters();
    }

    filters.addEventListener('click', event => {
      const chip = event.target.closest('[data-filter-category], [data-filter-time]');
      if (!chip) return;
      if ('filterCategory' in chip.dataset) category = chip.dataset.filterCategory;
      else timeframe = chip.dataset.filterTime;
      commitFilters();
    });
    filters.addEventListener('submit', event => event.preventDefault());
    categorySelect?.addEventListener('change', () => {
      category = categorySelect.value;
      commitFilters();
    });
    venue?.addEventListener('change', commitFilters);
    search?.addEventListener('input', commitFilters);
    filters.addEventListener('reset', event => {
      event.preventDefault();
      resetFilters();
    });
    document.addEventListener('click', event => {
      const reset = event.target.closest('#filter-reset, [data-reset-filters]');
      if (!reset) return;
      event.preventDefault();
      resetFilters();
      if (empty?.contains(reset) && empty.hidden) (categoryChips[0] || categorySelect || venue || search)?.focus();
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
    if (previous.state) button.classList.remove(previous.state);
    feedback.delete(button);
  }

  function showButtonFeedback(button, message, state) {
    clearButtonFeedback(button);
    const content = [...button.childNodes];
    const label = button.getAttribute('aria-label');
    button.textContent = message;
    if (label !== null) button.setAttribute('aria-label', message);
    if (state) button.classList.add(state);
    const timer = window.setTimeout(() => clearButtonFeedback(button), 2000);
    feedback.set(button, { content, label, state, timer });
  }

  async function copyText(value) {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(value);
        return true;
      }
    } catch {
      // The legacy fallback also works in contexts that restrict the Clipboard API.
    }

    const previousFocus = document.activeElement;
    const field = document.createElement('textarea');
    field.value = value;
    field.readOnly = true;
    Object.assign(field.style, { position: 'fixed', inset: '0 auto auto 0', width: '1px', height: '1px', opacity: '0' });
    document.body.append(field);
    try {
      field.focus({ preventScroll: true });
      field.select();
      field.setSelectionRange(0, field.value.length);
      return document.execCommand('copy');
    } catch {
      return false;
    } finally {
      field.remove();
      previousFocus?.focus({ preventScroll: true });
    }
  }

  function initShareButtons() {
    const pending = new WeakSet();
    document.addEventListener('click', async event => {
      const button = event.target.closest('.share-button');
      if (!button) return;
      event.preventDefault();
      if (pending.has(button)) return;

      const { shareTitle: title, shareText: text, shareUrl } = button.dataset;
      const url = webUrl(shareUrl);
      const shareData = { title, text, url: url || undefined };
      const fallback = url || [title, text].filter(Boolean).join('\n');
      if (!fallback) return;

      function report(message, state) {
        if (button.dataset.shareTitle === title && button.dataset.shareText === text &&
            button.dataset.shareUrl === shareUrl) {
          showButtonFeedback(button, message, state);
        }
      }

      pending.add(button);
      try {
        if (navigator.share) {
          try {
            await navigator.share(shareData);
            report('Geteilt ✓', 'is-saved');
            return;
          } catch (error) {
            if (error?.name === 'AbortError') return;
          }
        }
        if (await copyText(fallback)) report(url ? 'Link kopiert ✓' : 'Kopiert ✓', 'is-copied');
        else report('Kopieren fehlgeschlagen');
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
      else showButtonFeedback(button, 'Kopieren fehlgeschlagen');
    });
  }

  function initInteractiveMap() {
    const data = document.querySelector('.map-card #map-spots-data');
    const card = data?.closest('.map-card');
    const detail = card?.querySelector('#map-detail');
    if (!detail) return;

    let entries;
    try {
      entries = JSON.parse(data.textContent);
    } catch {
      return;
    }
    if (!Array.isArray(entries)) return;
    const spots = new Map(entries.filter(spot => spot?.id && spot.title).map(spot => [spot.id, spot]));
    const markers = [...card.querySelectorAll('[data-map-spot]')];
    let active;

    function select(id) {
      const spot = spots.get(id);
      if (!spot || id === active) return;
      active = id;
      for (const marker of markers) {
        const selected = marker.dataset.mapSpot === id;
        marker.classList.toggle('is-active', selected);
        marker.setAttribute('aria-pressed', String(selected));
      }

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
      for (const [href, label] of [
        [/^\+?\d+$/.test(phone) ? `tel:${phone}` : '', spot.phone || 'Anrufen'],
        [webUrl(spot.detail_url), spot.detail_label || 'Kirchenseite ansehen'],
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

    for (const marker of markers) {
      marker.addEventListener('click', () => select(marker.dataset.mapSpot));
      marker.addEventListener('keydown', event => {
        if (event.key !== 'Enter' && event.key !== ' ') return;
        event.preventDefault();
        select(marker.dataset.mapSpot);
      });
    }
    const initial = markers.find(marker => marker.dataset.mapSpot === 'marktkirche') || markers[0];
    if (initial) select(initial.dataset.mapSpot);
  }

  function downloadCalendarEvent(button) {
    const { icsTitle: title, icsStart, icsEnd, icsVenue: venue, icsUrl, icsDescription } = button.dataset;
    const start = Date.parse(icsStart);
    if (!title || !Number.isFinite(start)) return;
    const parsedEnd = Date.parse(icsEnd);
    const end = parsedEnd > start ? parsedEnd : start + 3600000;
    const stamp = new Date().toISOString().replace(/[-:]|\.\d{3}/g, '');
    const identifier = `${start}-${encodeURIComponent(`${title}|${venue || ''}`)}@ekeschwege.de`;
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
      `UID:${identifier}`,
      `DTSTAMP:${stamp}`,
      `DTSTART;TZID=Europe/Berlin:${calendarTimestamp(start)}`,
      `DTEND;TZID=Europe/Berlin:${calendarTimestamp(end)}`,
      `SUMMARY:${escapeCalendarText(title)}`,
      `LOCATION:${escapeCalendarText(venue)}`,
      `DESCRIPTION:${escapeCalendarText(icsDescription)}`,
    ];
    const url = webUrl(icsUrl);
    if (url) lines.push(`URL:${url}`);
    lines.push('END:VEVENT', 'END:VCALENDAR');

    const file = new Blob([`${lines.map(foldCalendarLine).join('\r\n')}\r\n`], {
      type: 'text/calendar;charset=utf-8',
    });
    const objectUrl = URL.createObjectURL(file);
    const link = document.createElement('a');
    link.href = objectUrl;
    link.download = `${slugify(title).slice(0, 100) || 'termin'}.ics`;
    link.hidden = true;
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 30000);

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
  for (const button of document.querySelectorAll('.ics-button, .share-button, .copy-button')) {
    button.setAttribute('aria-live', 'polite');
  }
  document.addEventListener('click', event => {
    const button = event.target.closest('.ics-button');
    if (!button) return;
    event.preventDefault();
    downloadCalendarEvent(button);
  });
})();
