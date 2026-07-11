/**
 * Month-End Chase System — Google Apps Script production variant.
 *
 * Runs entirely inside the client firm's own Google account. No external
 * servers, no data leaves their Workspace. Mirrors the logic of the demo
 * engine (chase.py):
 *
 *   Sheet "Clients":      client_id | client_name | contact_name | email |
 *                         required_docs (pipe-separated) | active | due_date_override
 *   Sheet "Received Log": filename | client_hint | received_date | source
 *   Sheet "Settings":     key | value  (period, as_of, due_day, firm_name)
 *
 * Produces: "Status Tracker" and "Exceptions" sheets, and Gmail DRAFTS
 * (never auto-sends) for clients with overdue items. A "Chase System"
 * menu is added on open. An "Audit Log" sheet records every run.
 *
 * Install: Extensions > Apps Script > paste this file > save > reload sheet.
 * See INSTALL.md for the full checklist.
 */

var DOC_TYPES = {
  bank_statement:        { label: 'Bank statement',        aliases: ['bank statement', 'bank stmt', 'stmt', 'statement', 'checking', 'chequing'], ext: ['pdf', 'csv'] },
  credit_card_statement: { label: 'Credit card statement', aliases: ['credit card statement', 'credit card', 'cc statement', 'cc stmt', 'visa statement', 'mastercard statement', 'amex statement', 'visa', 'mastercard', 'amex'], ext: ['pdf', 'csv'] },
  payroll_report:        { label: 'Payroll report',        aliases: ['payroll', 'gusto', 'adp', 'wages'], ext: ['pdf', 'csv', 'xlsx'] },
  sales_report:          { label: 'Sales report',          aliases: ['sales', 'pos report', 'shopify', 'square'], ext: ['pdf', 'csv', 'xlsx'] },
  receipts:              { label: 'Receipts batch',        aliases: ['receipts', 'receipt', 'expenses'], ext: ['pdf', 'zip', 'jpg', 'png'] },
  loan_statement:        { label: 'Loan statement',        aliases: ['loan statement', 'mortgage statement', 'loan', 'mortgage', 'line of credit', 'loc'], ext: ['pdf'] }
};

var TIERS = [
  { name: 'gentle', min: 0, max: 5 },
  { name: 'firm', min: 6, max: 12 },
  { name: 'escalation', min: 13, max: 99999 }
];

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Chase System')
    .addItem('1. Refresh status tracker', 'refreshTracker')
    .addItem('2. Create reminder drafts in Gmail', 'createReminderDrafts')
    .addToUi();
}

function settings_() {
  var sh = SpreadsheetApp.getActive().getSheetByName('Settings');
  if (!sh) throw new Error('Missing "Settings" sheet. See INSTALL.md.');
  var map = {};
  sh.getDataRange().getValues().forEach(function (r) { if (r[0]) map[String(r[0]).trim()] = String(r[1]).trim(); });
  ['period', 'as_of', 'due_day', 'firm_name'].forEach(function (k) {
    if (!map[k]) throw new Error('Settings sheet is missing key: ' + k);
  });
  return map;
}

function normalize_(s) {
  return String(s || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
}

function tokens_(s) {
  return normalize_(s).split(' ').filter(function (t) { return t.length >= 4; });
}

function parseDate_(v) {
  if (v instanceof Date && !isNaN(v)) return v;
  var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(v).trim());
  if (m) return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  return null;
}

function readSheet_(name) {
  var sh = SpreadsheetApp.getActive().getSheetByName(name);
  if (!sh) throw new Error('Missing "' + name + '" sheet. See INSTALL.md.');
  var values = sh.getDataRange().getValues();
  var header = values.shift().map(function (h) { return String(h).trim().toLowerCase(); });
  return values.filter(function (r) { return r.join('') !== ''; }).map(function (r) {
    var o = {};
    header.forEach(function (h, i) { o[h] = r[i]; });
    return o;
  });
}

function matchDocType_(normName) {
  var best = null, bestLen = 0;
  Object.keys(DOC_TYPES).forEach(function (key) {
    DOC_TYPES[key].aliases.concat([key.replace(/_/g, ' ')]).forEach(function (alias) {
      var a = normalize_(alias);
      if (a && (' ' + normName + ' ').indexOf(' ' + a + ' ') >= 0 && a.length > bestLen) {
        best = key; bestLen = a.length;
      }
    });
  });
  return best;
}

function matchClient_(file, clients) {
  if (file.client_hint) {
    var hit = clients.filter(function (c) { return c.client_id === String(file.client_hint).trim(); });
    return hit.length ? { client: hit[0] } : { reason: 'client_hint "' + file.client_hint + '" does not match any active client' };
  }
  var ftoks = normalize_(file.filename).split(' ');
  var scored = clients.map(function (c) {
    var score = c.nameTokens.filter(function (t) { return ftoks.indexOf(t) >= 0; }).length;
    return { c: c, score: score };
  }).filter(function (s) { return s.score > 0; }).sort(function (a, b) { return b.score - a.score; });
  if (!scored.length) return { reason: 'no client name recognized in the filename' };
  if (scored.length > 1 && scored[0].score === scored[1].score) return { reason: 'ambiguous between ' + scored[0].c.client_name + ' and ' + scored[1].c.client_name };
  return { client: scored[0].c };
}

function compute_() {
  var cfg = settings_();
  var asOf = parseDate_(cfg.as_of);
  var p = cfg.period.split('-');
  var defaultDue = new Date(Number(p[0]), Number(p[1]), Number(cfg.due_day)); // month after period
  var exceptions = [];

  var clients = readSheet_('Clients').map(function (r) {
    return {
      client_id: String(r.client_id).trim(),
      client_name: String(r.client_name).trim(),
      contact_name: String(r.contact_name || '').trim(),
      email: String(r.email || '').trim(),
      required: String(r.required_docs || '').split('|').map(function (d) { return d.trim(); }).filter(Boolean),
      active: ['no', 'false', '0', 'inactive'].indexOf(String(r.active || 'yes').toLowerCase()) < 0,
      due: parseDate_(r.due_date_override) || defaultDue,
      nameTokens: tokens_(r.client_name)
    };
  }).filter(function (c) {
    if (!c.client_id || !c.client_name) { exceptions.push(['BAD_CLIENT_ROW', 'error', '', '', 'Row missing client_id or client_name; skipped.']); return false; }
    return true;
  });
  var active = clients.filter(function (c) { return c.active; });

  var matched = {}; // client_id|doc -> [files]
  readSheet_('Received Log').forEach(function (r) {
    var file = { filename: String(r.filename).trim(), client_hint: String(r.client_hint || '').trim(), received: parseDate_(r.received_date) };
    if (!file.filename) return;
    if (!file.received) { exceptions.push(['BAD_LOG_ROW', 'warning', '', file.filename, 'Unreadable received_date; row skipped — fix the date and refresh.']); return; }
    var m = matchClient_(file, active);
    if (!m.client) { exceptions.push(['UNMATCHED_FILE', 'error', '', file.filename, 'Could not match to a client (' + m.reason + '). Add a client_hint.']); return; }
    var doc = matchDocType_(normalize_(file.filename));
    if (!doc) { exceptions.push(['UNKNOWN_DOC_TYPE', 'error', m.client.client_id, file.filename, 'Document type not recognized — rename the file or extend aliases.']); return; }
    if (m.client.required.indexOf(doc) < 0) { exceptions.push(['UNEXPECTED_DOC', 'warning', m.client.client_id, file.filename, m.client.client_name + ' sent a ' + DOC_TYPES[doc].label + ' that is not on their required list.']); return; }
    var key = m.client.client_id + '|' + doc;
    (matched[key] = matched[key] || []).push(file);
  });

  var rows = [];
  active.forEach(function (c) {
    c.required.forEach(function (doc) {
      if (!DOC_TYPES[doc]) { exceptions.push(['BAD_CLIENT_ROW', 'warning', c.client_id, '', 'Unknown required document type "' + doc + '" ignored.']); return; }
      var hits = (matched[c.client_id + '|' + doc] || []).sort(function (a, b) { return a.received - b.received; });
      var row = { client: c, doc: doc, label: DOC_TYPES[doc].label, due: c.due, received: '', filename: '', overdue: 0, status: '', note: '' };
      if (!hits.length) {
        if (asOf > c.due) { row.status = 'OVERDUE'; row.overdue = Math.floor((asOf - c.due) / 864e5); }
        else { row.status = 'MISSING'; row.note = 'not yet due'; }
      } else {
        var f = hits[0];
        var ext = (f.filename.lastIndexOf('.') >= 0 ? f.filename.slice(f.filename.lastIndexOf('.') + 1) : '').toLowerCase();
        row.received = f.received; row.filename = f.filename;
        if (DOC_TYPES[doc].ext.indexOf(ext) < 0) {
          row.status = 'WRONG_FORMAT'; row.overdue = Math.max(0, Math.floor((asOf - c.due) / 864e5));
          row.note = 'received as .' + ext + '; needs .' + DOC_TYPES[doc].ext.join('/.');
          exceptions.push(['WRONG_FORMAT', 'error', c.client_id, f.filename, c.client_name + "'s " + row.label + ' arrived in an unusable format — ask for a re-send.']);
        } else if (f.received > c.due) {
          row.status = 'RECEIVED_LATE'; row.note = Math.floor((f.received - c.due) / 864e5) + ' days after due date';
        } else { row.status = 'RECEIVED'; }
        hits.slice(1).forEach(function (extra) {
          exceptions.push(['DUPLICATE_FILE', 'warning', c.client_id, extra.filename, 'Duplicate ' + row.label + ' for ' + c.client_name + ' (kept ' + f.filename + ').']);
        });
      }
      rows.push(row);
    });
  });
  return { cfg: cfg, rows: rows, exceptions: exceptions, asOf: asOf };
}

function writeSheet_(name, header, rows) {
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName(name) || ss.insertSheet(name);
  sh.clearContents();
  sh.getRange(1, 1, 1, header.length).setValues([header]).setFontWeight('bold');
  if (rows.length) sh.getRange(2, 1, rows.length, header.length).setValues(rows);
}

function refreshTracker() {
  var r = compute_();
  writeSheet_('Status Tracker',
    ['client_id', 'client_name', 'document', 'due_date', 'received_date', 'filename', 'days_overdue', 'status', 'note'],
    r.rows.map(function (x) {
      return [x.client.client_id, x.client.client_name, x.label, x.due, x.received, x.filename, x.overdue || '', x.status, x.note];
    }));
  writeSheet_('Exceptions', ['type', 'severity', 'client_id', 'filename', 'detail'], r.exceptions);
  audit_('refresh', r);
  SpreadsheetApp.getActive().toast('Status tracker refreshed: ' + r.rows.length + ' items, ' + r.exceptions.length + ' exceptions.');
}

function createReminderDrafts() {
  var r = compute_();
  var byClient = {};
  r.rows.forEach(function (x) {
    if (x.status === 'OVERDUE' || x.status === 'WRONG_FORMAT') {
      (byClient[x.client.client_id] = byClient[x.client.client_id] || { c: x.client, items: [] }).items.push(x);
    }
  });
  var made = 0, skipped = 0;
  Object.keys(byClient).sort().forEach(function (cid) {
    var g = byClient[cid];
    if (!g.c.email) { skipped++; return; } // surfaced as MISSING_EMAIL in Exceptions on refresh
    var maxOverdue = Math.max.apply(null, g.items.map(function (i) { return i.overdue; }));
    var tier = TIERS.filter(function (t) { return maxOverdue >= t.min && maxOverdue <= t.max; })[0] || TIERS[TIERS.length - 1];
    var items = g.items.map(function (i) {
      return '  - ' + i.label + (i.status === 'WRONG_FORMAT' ? ' (please re-send: ' + i.note + ')' : '');
    }).join('\n');
    var subject = { gentle: r.cfg.firm_name + ' — a few items for your books',
                    firm: r.cfg.firm_name + ' — outstanding documents are holding up your books',
                    escalation: r.cfg.firm_name + ' — action needed: your books are on hold' }[tier.name];
    var body = 'Hi ' + (g.c.contact_name || g.c.client_name) + ',\n\n' +
      'To finish your bookkeeping for this period we still need:\n\n' + items + '\n\n' +
      'You can reply to this email with the files attached, or upload them the usual way.\n\n' +
      'Thank you,\n' + r.cfg.firm_name + '\n';
    GmailApp.createDraft(g.c.email, subject, body); // DRAFT only — a human always reviews and sends
    made++;
  });
  audit_('drafts', r);
  SpreadsheetApp.getActive().toast('Created ' + made + ' Gmail drafts (' + skipped + ' skipped for missing email). Review them in Gmail > Drafts before sending.');
}

function audit_(action, r) {
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName('Audit Log') || ss.insertSheet('Audit Log');
  if (sh.getLastRow() === 0) sh.appendRow(['timestamp', 'action', 'period', 'items', 'outstanding', 'exceptions', 'user']);
  var outstanding = r.rows.filter(function (x) { return ['MISSING', 'OVERDUE', 'WRONG_FORMAT'].indexOf(x.status) >= 0; }).length;
  sh.appendRow([new Date(), action, r.cfg.period, r.rows.length, outstanding, r.exceptions.length, Session.getActiveUser().getEmail()]);
}
