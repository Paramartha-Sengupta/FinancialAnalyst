import Foundation
import SwiftUI

@MainActor
class CompareViewModel: ObservableObject {
    @Published var isLoading = false
    @Published var result: CompareResult?
    @Published var error: String?
    @Published var statusMessage = "Starting comparison..."
    @Published var platformProgress: [String: String] = [:]

    func compare(groceryText: String, pincode: String) async {
        isLoading = true
        result = nil
        error = nil
        platformProgress = [:]
        statusMessage = "Normalizing your list..."

        do {
            let jobId = try await APIService.shared.startComparison(
                groceryList: groceryText,
                pincode: pincode
            )
            statusMessage = "Scanning all 6 apps..."
            let compareResult = try await APIService.shared.pollUntilDone(jobId: jobId) { [weak self] progress in
                self?.platformProgress = progress
                let done = progress.values.filter { $0 == "done" }.count
                self?.statusMessage = "Scanned \(done)/6 platforms..."
            }
            self.result = compareResult
        } catch {
            self.error = error.localizedDescription
        }

        isLoading = false
    }
}
