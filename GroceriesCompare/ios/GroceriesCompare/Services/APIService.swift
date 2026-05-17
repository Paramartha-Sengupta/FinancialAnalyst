import Foundation

class APIService: ObservableObject {
    static let shared = APIService()

    // Change to your Railway URL after deploy
    private let baseURL = UserDefaults.standard.string(forKey: "api_base_url")
        ?? "http://localhost:8000"

    func startComparison(groceryList: String, pincode: String) async throws -> String {
        let url = URL(string: "\(baseURL)/compare")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(
            CompareRequest(grocery_list: groceryList, pincode: pincode)
        )
        let (data, _) = try await URLSession.shared.data(for: request)
        let json = try JSONDecoder().decode([String: String].self, from: data)
        guard let jobId = json["job_id"] else { throw APIError.noJobId }
        return jobId
    }

    func pollResult(jobId: String) async throws -> JobStatusResponse {
        let url = URL(string: "\(baseURL)/compare/\(jobId)")!
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode(JobStatusResponse.self, from: data)
    }

    func pollUntilDone(
        jobId: String,
        onProgress: @escaping ([String: String]) -> Void
    ) async throws -> CompareResult {
        var attempts = 0
        while attempts < 120 {
            let status = try await pollResult(jobId: jobId)
            if let progress = status.progress {
                await MainActor.run { onProgress(progress) }
            }
            if status.status == "done", let result = status.result {
                return result
            }
            if status.status == "failed" {
                throw APIError.jobFailed(status.error ?? "Unknown error")
            }
            attempts += 1
            try await Task.sleep(nanoseconds: 2_000_000_000) // 2s
        }
        throw APIError.timeout
    }
}

enum APIError: LocalizedError {
    case noJobId
    case jobFailed(String)
    case timeout

    var errorDescription: String? {
        switch self {
        case .noJobId: return "Server did not return a job ID."
        case .jobFailed(let msg): return "Comparison failed: \(msg)"
        case .timeout: return "Timed out waiting for results."
        }
    }
}
