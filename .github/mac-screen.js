// Another screen for as long as this runs, which nobody sees: osascript -l JavaScript .github/mac-screen.js SECONDS. It is as sharp and as quick
// as that of a MacBook Pro. macOS has such screens for its own use, so nothing may count on them.
ObjC.import('Cocoa')
function run([seconds]) {
  const about = $.CGVirtualDisplayDescriptor.alloc.init
  about.queue = $.NSOperationQueue.mainQueue.underlyingQueue
  about.name = 'Sharp'
  about.maxPixelsWide = 3024
  about.maxPixelsHigh = 1964
  about.sizeInMillimeters = { width: 302, height: 196 }
  about.productID = 0x1234
  about.vendorID = 0x3456
  about.serialNum = 1
  const screen = $.CGVirtualDisplay.alloc.initWithDescriptor(about), how = $.CGVirtualDisplaySettings.alloc.init
  how.hiDPI = 1
  how.modes = $([$.CGVirtualDisplayMode.alloc.initWithWidthHeightRefreshRate(1512, 982, 120)])
  console.log(`The sharp screen is there: ${screen.applySettings(how)}`)
  delay(3)
  const all = $.NSScreen.screens, high = all.objectAtIndex(0).frame.size.height, { origin, size } = all.objectAtIndex(all.count - 1).frame
  console.log(`It is at ${origin.x} ${high - origin.y - size.height}`)
  delay(+seconds)
}
