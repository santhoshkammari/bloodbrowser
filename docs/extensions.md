# Extensions

For those of Firefox (`.xpi`) and Chrome (`.crx`), with manifest version 2 or 3.

**Add one**: settings, "Extensions", "Add from a file". Or open its page on addons.mozilla.org or in the Chrome Web Store, and choose "Add this extension" in the menu. The window says what it may do, and adds nothing before you agree. The same list has a switch for each, its options and "Remove". Its button is in the bar, behind the piece of a puzzle. Without any extension nothing of this runs.

**What works**

| | |
|---|---|
| Pages | Content scripts and styles, apart from the scripts of the page or among them (`world: "MAIN"`), `scripting`, `tabs.executeScript`, `tabs.insertCSS` |
| Itself | A background page or service worker, a popup, options, messages and ports, `storage`, `i18n`, `alarms`, `permissions`, `commands` without keys |
| Tabs | `tabs` with pictures of them, `windows`, `webNavigation` |
| Network | `webRequest`, in Firefox's way also to stop, lead elsewhere or change a request; requests of its own to the websites that it may see |
| Others | `cookies`, `notifications`, `downloads`, lines in the menu of a page |

Tried: OpenCode's Browse, Vimium (its search box wants a click first and suggests nothing yet), and eight of Mozilla's example extensions. Most extensions of the stores are untried.

**What doesn't yet**

- `declarativeNetRequest`, which newer ad blockers for Chrome need. Ours is built in.
- `debugger`, `devtools`, `nativeMessaging` (so no desktop apps of password managers), `sidePanel` and sidebars, `omnibox`, `bookmarks`, `history`, `identity`, `proxy`, `offscreen`.
- Keys of an extension, the pages that take the place of a new tab, and themes: those go to "Themes".
- The first page after a start loads before the background of an extension is there, so `webRequest` can miss it.
- Private windows have none, and none updates itself: add the newer file.

**Safety.** An extension has no more than it asked you for, and its pages and scripts are in the same locked processes as websites. In one thing it is weaker than in Chrome: its script in a page has names of its own, but shares the memory of the page's process, and a website that breaks out of the script engine could use what the extension may do there. Signatures of packages aren't checked, so take them from where you trust the sender.
