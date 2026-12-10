#!/usr/bin/env bash
# Ubuntu's own package archive, put back where a CI runner's image left it out.
#
# WHY (Dec 10, Mountain Time). GitHub's ubuntu-26.04 runner image, version
# 20261207.23.1, came up on some runners with apt pointed at
# packages.microsoft.com and nothing else: no mirror list, no
# archive.ubuntu.com. `playwright install --with-deps` then found none of the
# libraries a browser needs ("E: Unable to locate package fonts-unifont", and
# twenty more), exit 100, and the job was red before a single suite ran: the
# sqlite 2/8 shard after #1283, and the WebKit lane after #1284. The same
# jobs on version 20261129.15.1, whose apt reads /etc/apt/apt-mirrors.txt,
# installed and passed an hour earlier. Nothing in the tree had changed; the
# runner had.
#
# WHAT IT DOES. Every step that installs a browser with its system libraries
# (.github/workflows/harness.yml) runs this first. Where apt's sources already
# name Ubuntu's archive for this release (an enabled entry for the release's
# own codename at an ubuntu.com host, or GitHub's mirror+file list), it does
# nothing at all: on a good image the job is exactly what it was. Where they
# do not, it says so as a warning on the run, writes the archive for this
# release (the release, -updates and -backports from archive.ubuntu.com,
# -security from security.ubuntu.com; ports.ubuntu.com on an arm runner) and
# runs `apt-get update` once, so the install that follows can find its
# libraries.
#
# IT NEVER FAILS A JOB. It exits 0 whatever happens: a job that would have
# passed is untouched, and one it cannot rescue fails at the install, where it
# failed before, with apt's own words.
#
# For its own check (verify_docs.py), every outside thing it touches can be
# pointed elsewhere: APT_ETC (/etc/apt), OS_RELEASE (/etc/os-release),
# KEYRING (Ubuntu's archive key), DPKG_ARCH (the machine's architecture),
# SUDO ("sudo"; empty to write as yourself) and APT_GET ("apt-get").

set -u
APT_ETC=${APT_ETC:-/etc/apt}
OS_RELEASE=${OS_RELEASE:-/etc/os-release}
KEYRING=${KEYRING:-/usr/share/keyrings/ubuntu-archive-keyring.gpg}
SUDO=${SUDO-sudo}
APT_GET=${APT_GET:-apt-get}
ARCH=${DPKG_ARCH:-$(dpkg --print-architecture 2>/dev/null || echo amd64)}
WHO="harness/ci-apt-sources.sh"

codename=$(. "$OS_RELEASE" 2>/dev/null; echo "${VERSION_CODENAME:-${UBUNTU_CODENAME:-}}")
if [ -z "$codename" ]; then
  echo "$WHO: no release codename in $OS_RELEASE; apt is left as it is"
  exit 0
fi

# An Ubuntu archive URI: an ubuntu.com host (archive, a country's mirror,
# security, ports, Azure's) or GitHub's own mirror list. packages.microsoft.com
# serves a directory called ubuntu and is not one. Written with brackets, not
# backslashes, because the awks disagree about a backslash in a -v value:
# mawk (Ubuntu's default, and this box's) keeps it, and gawk's manual says it
# takes an unknown escape as the plain character, which would make the + of
# mirror+file a repeat. A bracket means the same to both.
ARCHIVE_URI='^(mirror[+]file:.*apt-mirrors|[a-z0-9+]+://([a-z0-9.-]+[.])?ubuntu[.]com(:[0-9]+)?(/|$))'

# One-line sources: deb [options] URI SUITE COMPONENT...
one_line() {
  awk -v c="$codename" -v re="$ARCHIVE_URI" '
    /^[[:space:]]*#/ { next }
    $1 == "deb" {
      i = 2
      if ($i ~ /^\[/) { while ($i !~ /\]$/ && i < NF) i++; i++ }
      if (tolower($i) ~ re && $(i + 1) == c) found = 1
    }
    END { exit found ? 0 : 1 }' "$1"
}

# deb822 sources: stanzas of Field: value, a blank line between them, a
# value going on over lines that begin with a space.
deb822() {
  awk -v c="$codename" -v re="$ARCHIVE_URI" '
    function take(field, s,    n, t, k) {
      n = split(s, t, /[[:space:]]+/)
      for (k = 1; k <= n; k++) {
        if (t[k] == "") continue
        if (field == "types" && t[k] == "deb") deb = 1
        if (field == "enabled") enabled = tolower(t[k])
        if (field == "uris" && tolower(t[k]) ~ re) uri = 1
        if (field == "suites" && t[k] == c) suite = 1
      }
    }
    function flush() {
      if (deb && enabled != "no" && uri && suite) found = 1
      deb = 0; enabled = "yes"; uri = 0; suite = 0; field = ""
    }
    BEGIN { enabled = "yes" }
    /^#/ { next }
    /^[[:space:]]*$/ { flush(); next }
    /^[[:space:]]/ { take(field, $0); next }
    {
      p = index($0, ":")
      if (!p) next
      field = tolower(substr($0, 1, p - 1))
      take(field, substr($0, p + 1))
    }
    END { flush(); exit found ? 0 : 1 }' "$1"
}

has_archive() {
  local f
  for f in "$APT_ETC/sources.list" "$APT_ETC"/sources.list.d/*.list; do
    [ -f "$f" ] && one_line "$f" && return 0
  done
  for f in "$APT_ETC"/sources.list.d/*.sources; do
    [ -f "$f" ] && deb822 "$f" && return 0
  done
  return 1
}

if has_archive; then
  echo "$WHO: apt already has Ubuntu's archive for $codename; nothing to do"
  exit 0
fi

case "$ARCH" in
  amd64|i386) main_uri=http://archive.ubuntu.com/ubuntu/; sec_uri=http://security.ubuntu.com/ubuntu/ ;;
  *)          main_uri=http://ports.ubuntu.com/ubuntu-ports/; sec_uri=http://ports.ubuntu.com/ubuntu-ports/ ;;
esac
signed=""
[ -f "$KEYRING" ] && signed="Signed-By: $KEYRING"
target="$APT_ETC/sources.list.d/ci-ubuntu-archive.sources"

echo "::warning title=apt has no Ubuntu archive::${ImageOS:-this runner} ${ImageVersion:-(image version unknown)} came up without Ubuntu's archive in apt's sources; $WHO adds it for $codename ($main_uri) before the browser's libraries are installed."
{
  printf 'Types: deb\nURIs: %s\nSuites: %s %s-updates %s-backports\nComponents: main restricted universe multiverse\n' \
    "$main_uri" "$codename" "$codename" "$codename"
  [ -n "$signed" ] && printf '%s\n' "$signed"
  printf '\nTypes: deb\nURIs: %s\nSuites: %s-security\nComponents: main restricted universe multiverse\n' \
    "$sec_uri" "$codename"
  [ -n "$signed" ] && printf '%s\n' "$signed"
} | $SUDO tee "$target" > /dev/null || echo "$WHO: could not write $target"
$SUDO $APT_GET update -q || echo "$WHO: apt-get update did not finish cleanly; the install below says what is missing"
exit 0
