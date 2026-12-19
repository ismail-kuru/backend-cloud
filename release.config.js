/**
 * semantic-release configuration.
 *
 * On every push to main, semantic-release reads the commit messages since the last release
 * (Conventional Commits: "fix:" -> patch, "feat:" -> minor, "BREAKING CHANGE" -> major),
 * works out the next version, writes CHANGELOG.md and VERSION, commits them back, tags the
 * release and creates a GitHub release.
 */

// Conventional Commits header "type(scope)!: subject". The type may also be the words
// "BREAKING CHANGE", so a commit titled "BREAKING CHANGE: ..." is understood too.
const parserOpts = {
  headerPattern: /^(\w*|BREAKING CHANGE)(?:\((.*)\))?!?: (.*)$/,
  headerCorrespondence: ["type", "scope", "subject"],
  noteKeywords: ["BREAKING CHANGE", "BREAKING-CHANGE"],
};

module.exports = {
  branches: ["main"],
  plugins: [
    // 1) Decide the release type from the commit messages.
    [
      "@semantic-release/commit-analyzer",
      {
        preset: "conventionalcommits",
        parserOpts,
        releaseRules: [{ type: "BREAKING CHANGE", release: "major" }],
      },
    ],
    // 2) Write the release notes, grouped by commit type.
    [
      "@semantic-release/release-notes-generator",
      {
        preset: "conventionalcommits",
        parserOpts,
        presetConfig: {
          types: [
            // The writer compares types in lower case, so this one is written in lower case.
            { type: "breaking change", section: "Breaking Changes" },
            { type: "feat", section: "Features" },
            { type: "fix", section: "Bug Fixes" },
          ],
        },
      },
    ],
    // 3) Add the release notes to the top of CHANGELOG.md.
    ["@semantic-release/changelog", { changelogFile: "CHANGELOG.md", changelogTitle: "# Changelog" }],
    // 4) "prepare" step: write the new version into the VERSION file.
    ["@semantic-release/exec", { prepareCmd: "python publish/bump_version.py ${nextRelease.version}" }],
    // 5) Commit CHANGELOG.md and VERSION back to main. "[skip ci]" stops this commit from
    //    starting the workflows again.
    [
      "@semantic-release/git",
      {
        assets: ["CHANGELOG.md", "VERSION"],
        message: "chore(release): ${nextRelease.version} [skip ci]\n\n${nextRelease.notes}",
      },
    ],
    // 6) Create the GitHub release (with the same notes) for the new tag.
    "@semantic-release/github",
  ],
};
