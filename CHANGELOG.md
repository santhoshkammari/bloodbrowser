# Changelog

What is new in each version of bloodbrowser, the newest first. Each part begins with `## NUMBER, YEAR-MONTH-DAY`: `tools/pack.py` reads that.

## 0.14.0, 2027-01-01

- **OpenCode and other agents work in your browser**: `opencode mcp add bloodbrowser --global -- hemo mcp`, once. They use hidden tabs, so yours stay as they are. Where you are signed in, the window asks whether an agent may be you there, once for each website; the settings list what you said, and take it back. Websites where you never were open without a question. When an agent needs you, such as for a sign-in, it shows you its tab, and "Give it back" lets it go on. `hemo mcp` had a browser of its own before, where nobody was signed in: `hemo mcp --apart` still does.
- **Extensions** of Firefox and Chrome, from a file or from the pages of their stores. The window says what one may do before it adds it. The settings have a switch, the options and "Remove" for each, and a button in the bar leads to their small windows. What they can use here, and what not yet, is in [`docs/extensions.md`](docs/extensions.md). Who has none pays nothing for it.

## 0.13.0, 2027-01-01

- **Themes**, in the menu and in the settings under "Look". 32 are of blood: the red of fresh blood and the brown of old, moons, vampires and bloodstone, the blue, green and yellow blood that some animals have, and white ones for the day. Some draw a little of it on empty tabs: drops, rain, cells, veins, a heartbeat or a moon. 34 more are famous ones, such as Dracula, Nord, Gruvbox, Solarized, Catppuccin, Tokyo Night and Monokai, and White, Black, Grey and Sepia are plain.
- **One theme for the day and one for the night.** Light, dark or as the system: with the last one the two take turns. Websites hear of dark and light as before. Whatever a theme says, words in the window can be read, and a private window looks like one under each of them.
- **Themes from elsewhere**: "Open a file" takes those of Chrome and Firefox, packed or not, of Visual Studio Code and of Base16, and our own, which "Put it into a file" makes. Only colours are read from such a file, and a broken one changes nothing. `Shift+F8` still brings the standard look back.
- **Bookmarks show the icons of their websites**, in the bar, in its folders, in the list and on the start page. An import takes over those that are in its file. What is missing is asked from the website itself, over an encrypted connection and without cookies, once for each website. "Fetch the icons of bookmarks" in the settings turns that off. Up to now an import threw the icons away, folders never showed any, and the bar didn't hear when one came.
- **Who signs in to Teams or Office stays signed in there.** Their websites ask the one where you sign in from a hidden frame, and got no cookies there. Now those that belong to Microsoft share them among each other, as Microsoft asks for, and nobody else does.
- **What websites know you by is locked**: cookies and what websites keep here, such as the keys of WhatsApp, lie encrypted on the disk, with the key in the keyring of your desktop. Whoever copies these files can't sign in with them. If the keyring is closed at a start it asks you to open it, and until then no page loads. Without a keyring all stays as it was. Older versions can't read these files: whoever goes back to one signs in again.

## 0.12.0, 2027-01-01

- **The tabs go where you want them**: above the page, at the left, at the right, below it, or beside the address in one slim row. Choose it in the settings under "Layout", with a right click on a tab, or drag the tab bar by its three dots to another side of the window.
- **A bar at the side** is as wide as you pull it. It can be thin, with the signs of the websites alone, and get wide while the mouse is on it. It can show all tab groups with their tabs, and a click on a name folds them away. And a tab can stand below the one that it came from: both move together.
- **The address can be below the page**, and its menus then open upwards.
- **All bars can hide.** They come back while the mouse touches the edge of the window, when you press `Ctrl+L`, for a moment at each new website, and as long as a page uses your camera or microphone.
- **Your own buttons**: "Choose buttons" shows all that there are. Drag them along the bar, or away from it. The menu and the address always stay.
- **Your own look**: a colour for the window, or one for each tab group, in the menu of the group. Bars in the colour of the website. Less or more space, and square or round corners. Words on a coloured bar are always black or white, whichever can be read.
- **Layouts have names.** Save some, and `F8` goes from one to the next. "Put it into a file" makes one for others, and "Open a file" takes one in. Such a file can only say how the window looks.
- `Shift+F8` brings the standard layout back, whatever the window looks like, and "Undo" the one before. Whoever updates keeps the window as it was.

## 0.11.0, 2026-12-31

- **Bookmarks that you can see.** A star in the address field, or `Ctrl+D`, saves the page. Another press changes its name and folder, makes a new folder, or takes the bookmark away. A bar below the address shows what is in "Bookmark bar", with folders as menus; it is there once something is in it, and `Ctrl+Shift+B` or the settings hide it. "Bookmarks" in the menu lists all of them by folder, with a pencil to change one. "Import" there takes them over from Chrome, Firefox and others at any time, or from a file. Newer versions of Chrome lock theirs: export them there, and choose that file.
- **Tab groups**, as in Safari: sets of tabs with a name. "Tab groups" in the menu, or `Ctrl+Alt+G`, makes one, goes to one, and gives it another name or deletes it, which asks first. A right click on a tab moves it to a group. The window shows the tabs of one group at a time, and groups are there again after a restart. Whoever has none only sees a line more in the menu.
- **Sizes and fonts are yours to choose**, in the settings. The first window fits your screen, and later ones open as you left the last one, or always the same way. Text and buttons of the window can be larger or smaller, apart from websites. The window and websites can have any font that is installed, and "Use my font on every website" shows it everywhere. The system's own size for text counts as before.
- Titles, bookmarks and menus show the letters of every script that a font on the computer has, such as Telugu, Hindi or Chinese. Since 0.3.0 the window had those of Western Europe alone.
- Websites work a little more as they do in Chrome: styles that ask for something with a word that nobody knows, fields for numbers that are stepped down from nothing, distances in centimetres and inches where a script watches what comes into view, empty pages that a script loads, and addresses whose path is taken away. Found with 4,910 pages of web-platform-tests: ours passes 99.2 % of the checks that Chrome passes, and 2,288 pages made to bring browsers down left it standing.
- Films in AV1 take a little less work again, about 4 %.

## 0.10.0, 2026-12-31

- Pages full of photos take a lot less memory, and are there sooner. A large photo that shows small is kept with only as many pixels as it needs for that, and one in JPEG isn't even read with more. It gets the others as soon as you zoom in or a script asks for them. 24 photos of 1600 by 1200 pixels, six in a row: 65 MB for the whole browser, before 229 MB, and there after 186 ms, before 239 ms. More photos are read at the same time, too, on computers with four cores or more.
- Films and photos in AV1, a format that YouTube uses, take about a quarter less work to unpack. The pictures are the very same.

## 0.9.0, 2026-12-31

- Links to other websites open sooner. When the mouse rests on one, the connection is made already, and a click only has to ask for the page: 211 ms on the simulated line, before 296 ms. The website learns your address on the internet a little earlier, and nothing else. Never in a private window, never for names on the list of trackers, and "Connect to a website while I point at a link to it" in the settings turns it off.

## 0.8.0, 2026-12-31

- Google's results are drawn before you press Enter. When they came ahead, as they do since 0.2.0 for what Google offers, a page behind the one that you see reads them, runs the scripts in them and paints them. At Enter it only has to come to the front: 16 ms on the simulated Google with 0.3 s between the last letter and Enter, before 50 ms. Nobody hears a word of that page before: what it wants to load, to keep or to tell anybody waits, and is gone with the page if you go elsewhere. It goes by the same switch, "Offer words while I type".
- Words are offered sooner, by about 85 ms: each letter opened a connection of its own to Google before. Now one stays for all of them. Those requests still carry no cookies.
- The first page of a start is there sooner, after 23 ms in place of 26: its process begins while the window is made, and scripts for the mouse and the focus wait until there is something to point at.
- Tabs that you don't look at go to sleep: after an hour, or after 10 minutes if there are more than 10. They keep their place and their picture, and load again when you go there. 100 open tabs take 82 MB then, and 278 MB while they are awake. Tabs with sound, notifications, a title that changes or something that you wrote stay awake, and a switch in the settings turns it off.
- A page that opens in a tab behind no longer hears that it was hidden: it never was anything else.

## 0.7.0, 2026-12-31

- A window opens at once when you come back. After the last window is closed a small process waits, and the next start gets its window from that. It begins anew each time, so no page of yours stays open in it, and as before, whatever ends with the browser ends when you close the last window. It has 1.6 MB of memory of its own. On the cloud computer that we measure on, the window is there after 10 ms, and without the process after 13, Chrome's after 229. The switch is in the settings, under "Start", and so is one that has it wait from when you sign in to the computer. That one is off at first.
- Every start is quicker: the first picture of the window no longer goes through a socket on X11, gets its memory at once, and the icon for the task bar comes after it. A small page is there after 26 ms, before 33.
- Less memory while you read. On X11 the window gives back the memory in which its picture went to the screen, 4 MB, after two seconds without a new one. And the part of a page that is painted ahead for the mouse wheel, another 4 MB, goes after five seconds if you don't turn it, where it stayed for a minute. One page takes 36 MB, before 37, an empty tab 33 MB, before 35.

## 0.6.0, 2026-12-31

- New tabs open their pages sooner. The style sheets of the browser and the built-in scripts that most websites use are read and compiled once for all pages, and not in each one again. A small page that uses many of them is there after 27 ms in a new tab, before 33 ms.
- Many tabs take less memory again, for the same reason. The picture of a tab in the back takes a sixth of what it did, and such a tab gives back its stack as well. 100 open tabs take 301 MB, before 451 MB, Chrome 1,456 MB. All on the cloud computer that we measure on.

## 0.5.0, 2026-12-31

- Many tabs take less memory. The font files of the system are there once for all pages, and not once in each. And from the second page on, a page is a copy of one that is ready, and shares with the others what is the same in all. A tab in the back also gives back what its picture and its boxes took, where up to 2 MB stayed before.
- 100 open tabs take 451 MB, before 814 MB, Chrome 1,495 MB. One page takes 37 MB as before, Chrome 416 MB, and an empty tab 35 MB, before 37 MB, Chrome 450 MB. All on the cloud computer that we measure on.

## 0.4.0, 2026-12-31

- "Offer words while I type" is on from the start: Google offers words, and likely results are there before you press Enter. Google then hears what you type into the address bar before Enter, but no addresses, and nothing in a private window. If you had turned it off yourself, it stays off. The switch is in the settings, under "New tab and search".
- A second search on Google takes a third fewer bytes: the results before it stand for what both have in common, as in Chrome. That helps most on a slow line.
- One page takes 37 MB of memory, before 46 MB, Chrome 423 MB. An empty tab takes as much. 100 open tabs take 814 MB, before 826 MB, Chrome 1,518 MB. The parts of the program that seldom run stay on the disk more, a process for the next page waits only while you use the window, and the window's first picture is given back once it is shown.

## 0.3.0, 2026-12-31

- A new window: one calm bar with a rounded address field in the middle, and tabs below it once there are two. All else is behind one button. It is light or dark as your system is. The browser draws it itself, in Blood; before, it was a website with a process of its own.
- An empty tab shows 17 ms after the start, before 63 ms, in Chrome 337 ms. A page from the same computer shows after 37 ms, before 43 ms, in Chrome 332 ms.
- With an empty tab it takes 45 MB of memory, before 58 MB, Chrome 454 MB. With one page 46 MB, before 62 MB, Chrome 419 MB. 100 open tabs take 831 MB, before 1,047 MB, Chrome 1,482 MB: those behind others give back the memory of their pictures sooner. All on the cloud computer that we measure on.
- Films on YouTube come without their ads, and the places for ads in its lists stay empty. No extension: it is part of "Block ads and trackers" in the settings, and "Allow ads and trackers here" in the menu turns it off for a website. It works on the real YouTube, on a laptop.
- Gone, as everyday browsing does without: the developer tools, tabs at the side with their spaces, pinned tabs and folders, the bar of bookmarks, the list of commands, and pages side by side. Your bookmarks are all still there.
- Kept: tabs, search, sign-ins, passwords, forms, downloads, video and sound, find in page, zoom, printing, history, bookmarks, private windows, screen readers, and all that protects you.

## 0.2.0, 2026-12-30

- Results are there before Enter: with "Offer words while I type" on, likely results are asked for while you type. On a simulated Google they show 51 ms after Enter, in Chrome 93 ms. The setting is off at first, as Google then hears what you type.
- There is a package for Debian and Ubuntu.

## 0.1.0, 2026-12-30

- The first bloodbrowser from the code of Hemoglobin 0.7.3.
- Google is the search engine, and for now the only one. It is connected to Google before you search.
- No update button: it would have put Hemoglobin's own release in the place of this program.
