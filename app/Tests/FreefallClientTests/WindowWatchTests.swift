import Foundation
import Testing
@testable import FreefallClient

/// The close-type intent table and the cancelling verdict are pure; the
/// cursor-based corner check reads the live window server and is not exercised
/// offline.
@Suite struct WindowWatchTests {
    @Test func closeChordsArmAWindowWatch() {
        #expect(WindowWatch.intent(.press(keys: ["cmd", "w"]), cursor: nil, own: 99) == 1.2)
        #expect(WindowWatch.intent(.press(keys: ["cmd", "q"]), cursor: nil, own: 99) == 1.2)
        #expect(WindowWatch.intent(.press(keys: ["cmd", "shift", "w"]), cursor: nil, own: 99) == 0.9)
        #expect(WindowWatch.intent(.press(keys: ["cmd", "option", "w"]), cursor: nil, own: 99) == 0.9)
    }

    @Test func otherCommandsDoNotArmAWindowWatch() {
        #expect(WindowWatch.intent(.press(keys: ["cmd", "c"]), cursor: nil, own: 99) == nil)
        #expect(WindowWatch.intent(.type(text: "hello"), cursor: nil, own: 99) == nil)
        #expect(WindowWatch.intent(.click(x: 10, y: 10, button: .left, count: 1), cursor: nil, own: 99) == nil)
        #expect(WindowWatch.intent(.wait(ms: 100), cursor: nil, own: 99) == nil)
    }

    /// A session that was superseded mid-watch must not report an effect, and
    /// the wait must end at once instead of holding the serial queue.
    @Test func supersededWatchReportsNothing() {
        let started = Date()
        let verdict = WindowWatch.verdict(
            before: WindowWatch.Snapshot(entries: ["1:1": "x|0,0,100x100"]),
            excluding: 99,
            wait: 1.2,
            isCurrent: { false }
        )
        #expect(verdict == nil)
        #expect(Date().timeIntervalSince(started) < 0.5)
    }
}
