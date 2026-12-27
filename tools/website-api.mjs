// Called by release.sh on a machine with an authenticated GitHub CLI and read-only Git transport.
// Publish the very same, single-parent website commit as a normal push. Stop if either branch moved.
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
const [parent, id, revision] = process.argv.slice(2);
const run = (cmd, args, input) => execFileSync(cmd, args, { input, maxBuffer: 96e6 });
const git = (...args) => run('git', args).toString().trimEnd();
const site = 'gh-pages', game = 'bp/confident-ride-y6ram9';
const origin = git('remote', 'get-url', 'origin');
assert.match(origin, /^https:\/\/github\.com\/[a-zA-Z0-9-]+\/mythos(?:\.git)?$/);
const repo = new URL(origin).pathname.slice(1).replace(/\.git$/, '');
const send = (method, endpoint, data) => JSON.parse(run('gh',
  ['api', '--hostname', 'github.com', '-X', method, 'repos/' + repo + '/git/' + endpoint, ...(data ? ['--input', '-'] : [])],
  data ? JSON.stringify(data) : undefined));
const remote = branch => send('GET', 'ref/heads/' + branch).object.sha;
for (const key of [parent, id, revision]) assert.match(key, /^[a-f0-9]{40}$/);
const checked = () => {
  assert.equal(git('rev-parse', 'HEAD'), revision);
  assert.equal(git('show', '-s', '--format=%P', id), parent);
  assert.equal(git('show', '-s', '--format=%s', id), 'Website ' + revision);
  assert.equal(remote(site), parent);
  assert.equal(remote(game), revision);
};
checked();
const elements = [];
for (const name of git('diff', '--no-renames', '--name-only', parent, id).split('\n')) {
  assert.match(name, /^(?:\.nojekyll|index\.html|(?:assets|game|viewer)\/[A-Za-z0-9_./-]+)$/);
  const row = git('ls-tree', id, '--', name);
  if (!row) {
    elements.push({ path: name, mode: '100644', type: 'blob', sha: null });
    continue;
  }
  const [mode, type, sha] = row.split('\t')[0].split(' ');
  assert.equal(mode, '100644');
  assert.equal(type, 'blob');
  const raw = run('git', ['cat-file', 'blob', sha]), text = raw.toString();
  const item = { path: name, mode, type };
  if (Buffer.from(text).equals(raw) && !text.includes('\0')) item.content = text;
  else {
    // Binary components have already arrived with the tested game branch.
    assert.equal(git('rev-parse', revision + ':' + name), sha);
    item.sha = sha;
  }
  elements.push(item);
}
const tree = send('POST', 'trees', { base_tree: git('rev-parse', parent + '^{tree}'), tree: elements }).sha;
assert.equal(tree, git('rev-parse', id + '^{tree}'));
const [name, email, date] = git('show', '-s', '--format=%an%n%ae%n%aI', id).split('\n');
const author = { name, email, date };
const message = run('git', ['cat-file', 'commit', id]).toString().split('\n\n').slice(1).join('\n\n');
const stored = send('POST', 'commits', { tree, parents: [parent], message, author, committer: author }).sha;
assert.equal(stored, id);
checked();
const answer = send('PATCH', 'refs/heads/' + site, { sha: id, force: false });
assert.equal(answer.object.sha, id);
console.log('Published the checked website', id);
