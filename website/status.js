// CAMO network status: reads the Seal Watch feed of each seed node (public JSON, one repository per seed:
// camo-coin/camo-status-seed1 and camo-status-seed2, so one seed's key can never write the other's feed) and
// shows one overall status. HOLD if any seed says HOLD, else CAUTION if any says CAUTION, else OK if a seed reported
// recently. Text only (textContent), nothing from the feed is ever run or inserted as HTML.
(function () {
  'use strict';
  function feedUrl(name) {
    return 'https://raw.githubusercontent.com/camo-coin/camo-status-' + name + '/main/' + name + '.json';
  }
  var SEEDS = ['seed1', 'seed2'];
  var STALE = 45 * 60;            // a seed publishes at least every 30 minutes
  var SKEW = 5 * 60;              // a report dated further ahead than this is never trusted (clock error or tampering)
  var MAX_HOLD = 12 * 3600;       // a HOLD/CAUTION keeps counting until its `until`, but never longer than this
  var NETWORK = 'mainnet';
  var RANK = { OK: 0, CAUTION: 1, HOLD: 2 };
  var TEXT = {
    OK: ['ALL CLEAR', 'Nothing unusual on the network. Services can credit CAMO deposits normally.'],
    CAUTION: ['CAUTION', 'The Seals saw something unusual (a reorganization, a burst of blocks, a hashrate swing, or a ' +
      'seed that cannot see the chain right now). ' +
      'Services should wait for extra confirmations (30 or more) before crediting deposits.'],
    HOLD: ['HOLD DEPOSITS', 'The Seals saw a possible attack (a double-spend attempt or a deep chain reorganization). ' +
      'Services should not credit CAMO deposits until this clears. Coins already in your wallet are not affected.'],
    DRILL: ['HOLD · DRILL', 'This is a scheduled test of the Seals\' HOLD flag, not a real problem. Services that ' +
      'follow the flag pause deposits for the drill, exactly as they would for a real alarm.'],
    UNKNOWN: ['NOT REPORTING', 'No seed has reported in the last 45 minutes. The status feed starts with mainnet on ' +
      'December 14, 2026; after that, this means the watch itself needs attention.']
  };

  function el(id) { return document.getElementById(id); }
  function ago(sec) {
    if (sec < 90) return Math.round(sec) + ' s ago';
    if (sec < 5400) return Math.round(sec / 60) + ' min ago';
    return Math.round(sec / 3600) + ' h ago';
  }
  function fetchSeed(name) {
    return fetch(feedUrl(name), { cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { return valid(d) ? d : null; })
      .catch(function () { return null; });
  }
  // A malformed report counts as no report: it must never stop the page from showing the other seed.
  function valid(d) {
    return !!d && typeof d === 'object' && typeof d.status === 'string' && RANK.hasOwnProperty(d.status) &&
      typeof d.updated === 'number' && isFinite(d.updated) && typeof d.network === 'string' &&
      typeof d.seed === 'string' && (d.height === undefined || d.height === null || typeof d.height === 'number') &&
      (d.until === undefined || d.until === null || (typeof d.until === 'number' && isFinite(d.until))) &&
      Array.isArray(d.reasons) && d.reasons.length <= 50 &&
      d.reasons.every(function (r) { return typeof r === 'string'; });
  }
  // A report counts only if it is recent, not dated in the future, for mainnet and from the seed whose file it is in.
  function isFresh(d, i, now) {
    return valid(d) && d.updated <= now + SKEW && now - d.updated < STALE && d.network === NETWORK &&
      d.seed === SEEDS[i];
  }
  // A HOLD or CAUTION lasts until its `until` time (at least 2 hours for a HOLD), even if that seed then stops
  // reporting: a silent seed must not let the other seed's fresh OK clear an alarm early (fail closed).
  function stillActive(d, i, now) {
    return valid(d) && (d.status === 'HOLD' || d.status === 'CAUTION') && typeof d.until === 'number' &&
      d.updated <= now + SKEW && d.network === NETWORK && d.seed === SEEDS[i] &&
      now < Math.min(d.until, d.updated + MAX_HOLD);
  }
  function counts(d, i, now) { return isFresh(d, i, now) || stillActive(d, i, now); }
  function render(results) {
    var now = Date.now() / 1000, overall = null, list = el('seeds');
    list.textContent = '';
    results.forEach(function (d, i) {
      if (!valid(d)) d = null;
      var li = document.createElement('li');
      var fresh = isFresh(d, i, now), held = !fresh && stillActive(d, i, now);
      var st = fresh || held ? d.status : 'UNKNOWN';
      if ((fresh || held) && (overall === null || RANK[st] > RANK[overall])) overall = st;
      var name = document.createElement('strong');
      name.textContent = SEEDS[i] + ': ' + st;
      li.appendChild(name);
      var info = [];
      if (d && d.network) info.push(String(d.network));
      if (d && typeof d.height === 'number') info.push('height ' + d.height);
      if (d && typeof d.updated === 'number') {
        info.push(d.updated > now + SKEW ? 'report dated in the future, ignored' : 'reported ' + ago(Math.max(0, now - d.updated)));
      }
      if (held) info.push('seed silent, its ' + d.status + ' still runs to ' + new Date(Math.min(d.until, d.updated + MAX_HOLD) * 1000).toUTCString().slice(17, 22) + ' UTC');
      if (d && d.network !== NETWORK) info.push('wrong network, ignored');
      if (d && d.seed !== SEEDS[i]) info.push('report from another seed, ignored');
      if (!d) info.push('no report yet');
      li.appendChild(document.createTextNode(' · ' + info.join(' · ')));
      if ((fresh || held) && d.reasons.length) {
        var ul = document.createElement('ul');
        d.reasons.slice(0, 5).forEach(function (r) {
          var x = document.createElement('li');
          x.textContent = String(r);
          ul.appendChild(x);
        });
        li.appendChild(ul);
      }
      list.appendChild(li);
    });
    var key = overall || 'UNKNOWN';
    if (key === 'HOLD') {
      var holdReasons = [];
      results.forEach(function (d, i) {
        if (d && d.status === 'HOLD' && counts(d, i, now)) holdReasons = holdReasons.concat(d.reasons || []);
      });
      if (holdReasons.length && holdReasons.every(function (r) { return String(r).indexOf('DRILL') === 0; })) key = 'DRILL';
    }
    var box = el('status');
    box.className = 'status-box st-' + (key === 'DRILL' ? 'hold' : key.toLowerCase());
    el('status-word').textContent = TEXT[key][0];
    el('status-text').textContent = TEXT[key][1];
    el('checked').textContent = 'Checked ' + new Date().toUTCString().replace('GMT', 'UTC') + '. Refreshes every minute.';
  }
  function run() { Promise.all(SEEDS.map(fetchSeed)).then(render); }
  run();
  setInterval(run, 60000);
})();
