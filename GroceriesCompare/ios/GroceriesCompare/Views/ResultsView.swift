import SwiftUI

struct ResultsView: View {
    let result: CompareResult
    @State private var selectedTab = 0

    var body: some View {
        ScrollView {
            VStack(spacing: 20) {

                // Savings banner
                if result.total_savings > 0 {
                    SavingsBanner(savings: result.total_savings, pct: result.savings_pct)
                }

                // Recommended carts
                VStack(alignment: .leading, spacing: 12) {
                    Text("Recommended Split")
                        .font(.headline)
                        .padding(.horizontal)

                    ForEach(result.recommended_carts) { cart in
                        CartCard(cart: cart)
                            .padding(.horizontal)
                    }
                }

                // vs. single-app baseline
                if let single = result.single_best_cart {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("vs. Cheapest Single App")
                            .font(.headline)
                            .padding(.horizontal)
                        CartCard(cart: single, dimmed: true)
                            .padding(.horizontal)
                    }
                }

                Divider().padding(.horizontal)

                // Per-item price matrix
                VStack(alignment: .leading, spacing: 8) {
                    Text("Item-by-item Breakdown")
                        .font(.headline)
                        .padding(.horizontal)
                    ForEach(result.price_matrix) { row in
                        PriceRowCard(row: row)
                            .padding(.horizontal)
                    }
                }

                // Unmatched items warning
                if !result.unmatched_items.isEmpty {
                    VStack(alignment: .leading, spacing: 6) {
                        Label("Items not found on any platform", systemImage: "questionmark.circle")
                            .font(.subheadline.bold())
                            .foregroundStyle(.orange)
                        ForEach(result.unmatched_items, id: \.self) { item in
                            Text("• \(item)")
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .padding()
                    .background(.orange.opacity(0.1), in: RoundedRectangle(cornerRadius: 12))
                    .padding(.horizontal)
                }

                Spacer(minLength: 32)
            }
            .padding(.top)
        }
        .navigationTitle("Results")
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct SavingsBanner: View {
    let savings: Double
    let pct: Double

    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text("You save")
                    .font(.subheadline)
                    .foregroundStyle(.white.opacity(0.85))
                Text("₹\(savings, specifier: "%.0f")  (\(pct, specifier: "%.0f")% off)")
                    .font(.title2.bold())
                    .foregroundStyle(.white)
            }
            Spacer()
            Image(systemName: "indianrupeesign.circle.fill")
                .font(.system(size: 44))
                .foregroundStyle(.white.opacity(0.6))
        }
        .padding()
        .background(
            LinearGradient(colors: [.green, .teal], startPoint: .leading, endPoint: .trailing),
            in: RoundedRectangle(cornerRadius: 16)
        )
        .padding(.horizontal)
    }
}

struct CartCard: View {
    let cart: CartSummary
    var dimmed: Bool = false

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Image(systemName: platformIcons[cart.platform] ?? "cart")
                    .foregroundStyle(Color(hex: platformColors[cart.platform] ?? "#888"))
                Text(cart.platform)
                    .font(.headline)
                Spacer()
                Text("₹\(cart.total, specifier: "%.0f")")
                    .font(.title3.bold())
                    .foregroundStyle(dimmed ? .secondary : .primary)
            }

            HStack(spacing: 16) {
                Label("\(cart.item_count) items", systemImage: "list.bullet")
                Label("₹\(cart.subtotal, specifier: "%.0f") + ₹\(cart.delivery_fee, specifier: "%.0f") delivery",
                      systemImage: "bicycle")
            }
            .font(.caption)
            .foregroundStyle(.secondary)

            FlowLayout(cart.items) { item in
                Text(item)
                    .font(.caption2)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(.quaternary, in: Capsule())
            }
        }
        .padding()
        .background(.background, in: RoundedRectangle(cornerRadius: 14))
        .overlay(
            RoundedRectangle(cornerRadius: 14)
                .stroke(dimmed ? Color.secondary.opacity(0.2) : Color.accentColor.opacity(0.3), lineWidth: 1)
        )
        .opacity(dimmed ? 0.7 : 1.0)
    }
}

struct PriceRowCard: View {
    let row: PriceRow

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(row.query.capitalized)
                .font(.subheadline.bold())

            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach(row.prices.sorted(by: { $0.price < $1.price })) { price in
                        VStack(spacing: 4) {
                            Text(price.platform)
                                .font(.caption2)
                                .foregroundStyle(.secondary)
                            Text("₹\(price.price, specifier: "%.0f")")
                                .font(.subheadline.bold())
                                .foregroundStyle(
                                    price.platform == row.cheapest_platform ? .green : .primary
                                )
                            if !price.unit.isEmpty {
                                Text(price.unit)
                                    .font(.caption2)
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .padding(.horizontal, 12)
                        .padding(.vertical, 8)
                        .background(
                            price.platform == row.cheapest_platform
                                ? Color.green.opacity(0.1)
                                : Color(.secondarySystemBackground),
                            in: RoundedRectangle(cornerRadius: 10)
                        )
                        .overlay(
                            RoundedRectangle(cornerRadius: 10)
                                .stroke(
                                    price.platform == row.cheapest_platform ? Color.green : .clear,
                                    lineWidth: 1.5
                                )
                        )
                    }
                }
            }
        }
        .padding()
        .background(.background, in: RoundedRectangle(cornerRadius: 12))
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(.quaternary, lineWidth: 1)
        )
    }
}

// Simple flow layout for item tags
struct FlowLayout<Data: Collection, Content: View>: View where Data.Element: Hashable {
    let items: Data
    let content: (Data.Element) -> Content

    init(_ items: Data, @ViewBuilder content: @escaping (Data.Element) -> Content) {
        self.items = items
        self.content = content
    }

    var body: some View {
        var width: CGFloat = 0
        var rows: [[Data.Element]] = [[]]

        return GeometryReader { geo in
            ZStack(alignment: .topLeading) {
                ForEach(Array(items.enumerated()), id: \.element) { _, item in
                    content(item)
                        .alignmentGuide(.leading) { d in
                            if width + d.width > geo.size.width {
                                width = 0
                                rows.append([])
                            }
                            let offset = width
                            width = offset + d.width + 4
                            return -offset
                        }
                }
            }
        }
    }
}

extension Color {
    init(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        Scanner(string: hex).scanHexInt64(&int)
        let r, g, b: UInt64
        (r, g, b) = ((int >> 16) & 0xFF, (int >> 8) & 0xFF, int & 0xFF)
        self.init(red: Double(r) / 255, green: Double(g) / 255, blue: Double(b) / 255)
    }
}
