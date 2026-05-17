import SwiftUI

struct ScanProgressView: View {
    @ObservedObject var vm: CompareViewModel

    private let platforms = ["Blinkit", "Zepto", "BigBasket", "Instamart", "AmazonFresh", "Flipkart Minutes"]

    var body: some View {
        VStack(spacing: 32) {
            if vm.isLoading {
                Spacer()
                VStack(spacing: 20) {
                    ProgressView()
                        .scaleEffect(1.5)
                    Text(vm.statusMessage)
                        .font(.headline)
                        .multilineTextAlignment(.center)
                }

                VStack(spacing: 12) {
                    ForEach(platforms, id: \.self) { platform in
                        PlatformStatusRow(
                            platform: platform,
                            status: vm.platformProgress[platform]
                        )
                    }
                }
                .padding(.horizontal)
                Spacer()

            } else if let error = vm.error {
                ContentUnavailableView(
                    "Comparison Failed",
                    systemImage: "exclamationmark.triangle",
                    description: Text(error)
                )
            } else if let result = vm.result {
                ResultsView(result: result)
            }
        }
        .navigationTitle("Scanning...")
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct PlatformStatusRow: View {
    let platform: String
    let status: String?

    var icon: String {
        platformIcons[platform] ?? "cart"
    }

    var statusIcon: String {
        switch status {
        case "done": return "checkmark.circle.fill"
        case nil, "scraping": return "arrow.triangle.2.circlepath"
        default: return status?.hasPrefix("error") == true ? "xmark.circle.fill" : "circle"
        }
    }

    var statusColor: Color {
        switch status {
        case "done": return .green
        case nil: return .secondary
        default: return status?.hasPrefix("error") == true ? .red : .orange
        }
    }

    var body: some View {
        HStack {
            Image(systemName: icon)
                .frame(width: 28)
                .foregroundStyle(Color(hex: platformColors[platform] ?? "#888"))
            Text(platform)
                .font(.subheadline)
            Spacer()
            Image(systemName: statusIcon)
                .foregroundStyle(statusColor)
                .symbolEffect(.pulse, isActive: status == "scraping")
        }
        .padding(.vertical, 6)
        .padding(.horizontal, 12)
        .background(.quaternary, in: RoundedRectangle(cornerRadius: 8))
    }
}
