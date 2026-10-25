/** R68E consent flight deck: synthetic coverage adjudicator, not an OAuth API client. */
export function evaluate(s) {
  const names = ['classwork', 'stream', 'attachments', 'submissionStatus'];
  const rows = names.map(name => ({ name, state: s.channels?.[name] ?? 'unknown' }));
  const unread = rows.filter(row => row.state !== 'checked').map(row => row.name);
  let decision = 'REVIEW_GAPS';
  let next = 'Inspect or import only the unread source types, where allowed.';
  if (s.policy === 'admin_blocked') {
    decision = 'ADMIN_BLOCKED';
    next = 'Request admin review of exact client and narrowly scoped read access, or use manual no-login capture.';
  } else if (s.policy === 'scope_denied') {
    decision = 'SCOPE_DENIED';
    next = 'Request only the missing read scope; retain the other checked-source records.';
  } else if (s.policy === 'api_disabled') {
    decision = 'API_DISABLED';
    next = 'Ask school whether Classroom API is enabled; do not work around account policy.';
  } else if (s.policy === 'expired') {
    decision = 'REAUTH_REQUIRED';
    next = 'Pause background sync until school-permitted reauthorization.';
  } else if (s.conflict) {
    decision = 'CONFLICT';
    next = 'Inspect original assignment/submission view before claiming completion.';
  } else if ((s.oldHours ?? 0) > 24) {
    decision = 'STALE';
    next = 'Rescan permitted sources; previous results are stale.';
  } else if (unread.length === 0) {
    decision = 'CHECKED_SELECTED';
    next = 'Selected channels checked; does not certify outside tools or offline work.';
  }
  return { decision, next, unread, rows, checked: rows.length - unread.length, complete: decision === 'CHECKED_SELECTED' };
}
export const scenarios = [
  { id: 'admin-block', policy: 'admin_blocked', channels: {}, expected: 'ADMIN_BLOCKED' },
  { id: 'partial-scopes', policy: 'scope_denied', channels: { classwork: 'checked' }, expected: 'SCOPE_DENIED' },
  { id: 'classroom-disabled', policy: 'api_disabled', channels: {}, expected: 'API_DISABLED' },
  { id: 'revoked-refresh', policy: 'expired', channels: { classwork: 'checked' }, expected: 'REAUTH_REQUIRED' },
  { id: 'eight-course', policy: 'ok', conflict: true, channels: { classwork: 'checked', stream: 'checked', attachments: 'unreadable', submissionStatus: 'conflicting' }, expected: 'CONFLICT' },
  { id: 'stream-unread', policy: 'ok', channels: { classwork: 'checked', attachments: 'checked', submissionStatus: 'checked' }, expected: 'REVIEW_GAPS' },
  { id: 'drive-denied', policy: 'ok', channels: { classwork: 'checked', stream: 'checked', attachments: 'denied', submissionStatus: 'checked' }, expected: 'REVIEW_GAPS' },
  { id: 'contradictory-status', policy: 'ok', conflict: true, channels: { classwork: 'checked', stream: 'checked', attachments: 'checked', submissionStatus: 'checked' }, expected: 'CONFLICT' },
  { id: 'stale', policy: 'ok', oldHours: 25, channels: { classwork: 'checked', stream: 'checked', attachments: 'checked', submissionStatus: 'checked' }, expected: 'STALE' },
  { id: 'fresh-selected-only', policy: 'ok', oldHours: 1, channels: { classwork: 'checked', stream: 'checked', attachments: 'checked', submissionStatus: 'checked' }, expected: 'CHECKED_SELECTED' },
  { id: 'classwork-only', policy: 'ok', channels: { classwork: 'checked' }, expected: 'REVIEW_GAPS' },
  { id: 'extension-not-installed', policy: 'ok', channels: { classwork: 'checked', submissionStatus: 'checked' }, expected: 'REVIEW_GAPS' }
];
