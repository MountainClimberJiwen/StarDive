import Foundation
import Testing
@testable import FreefallClient

/// Browsers must receive real key events for typing: an AX value write never
/// arms the omnibox autocomplete (Return does not navigate) and never fires a
/// page's onChange. These tests are offline: the bundle lookup and the browser
/// check are injected, so no browser is launched and no input is posted.
@Suite struct WebAppKeyboardTypingTests {
    private let chrome = URL(fileURLWithPath: "/Applications/Google Chrome.app", isDirectory: true)

    private func executor(bundle: URL?, browser: Bool) -> Executor {
        let ex = Executor(mode: .drive, poster: RecordingPoster())
        ex.appBundleURL = { _ in bundle }
        ex.isBrowser = { _, _ in browser }
        return ex
    }

    @Test func isWebAppRecognisesABrowserProcessOnly() {
        let web = executor(bundle: chrome, browser: true)
        #expect(web.isWebApp(4242))
        #expect(!web.isWebApp(nil))

        // Not a browser by bundle check: AX insertion stays available.
        let notBrowser = executor(bundle: chrome, browser: false)
        #expect(!notBrowser.isWebApp(4242))

        // Unknown bundle (no running app for the pid) is not a browser either.
        let unknown = executor(bundle: nil, browser: true)
        #expect(!unknown.isWebApp(4242))
    }

    /// A browser never reaches the AX write, even when an expected element was
    /// supplied. Without the guard this pid has no focused element, so the AX
    /// path would answer `focus_unverified` instead of nil.
    @Test func browserTypingSkipsAXValueWrites() {
        let app = AXNode.application(pid: 4242)
        let web = executor(bundle: chrome, browser: true)
        #expect(web.axType("hello", app: app, planned: [], expected: app) == nil)
    }

    /// The same call for a non-browser app still consults AX: the guard is
    /// scoped to web apps, it does not disable AX insertion in general.
    @Test func nonBrowserTypingStillConsultsAX() {
        let notes = URL(fileURLWithPath: "/System/Applications/Notes.app", isDirectory: true)
        let app = AXNode.application(pid: 4242)
        let ex = executor(bundle: notes, browser: false)
        #expect(ex.axType("hello", app: app, planned: [], expected: app)?.error == "focus_unverified")
    }
}
