import Testing
import VictualCore
import VictualTestSupport

@Suite("Read errors")
struct VictualReadErrorTests {
    @Test("Reads preserve the 400 message and keep unknown statuses distinct", arguments: [400, 418])
    func readErrors(status: Int) async {
        let message = "Send either an access token or an API key, not both"
        let client = VictualClient.stubbed(
            StubTransport(status: status, json: #"{"error_message":"\#(message)"}"#)
        )
        let expected: VictualError = status == 400
            ? .badRequest(message: message)
            : .unexpectedStatus(statusCode: status)

        await #expect(throws: expected) { try await client.systemInfo() }
        await #expect(throws: expected) { try await client.currentStock() }
        await #expect(throws: expected) { try await client.volatileStock() }
        await #expect(throws: expected) { try await client.databaseChangedTime() }
        await #expect(throws: expected) { try await client.resolveLabel("vctl:0123456789ABC") }
    }
}
