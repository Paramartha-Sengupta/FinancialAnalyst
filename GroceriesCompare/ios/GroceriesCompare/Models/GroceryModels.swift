import Foundation

struct CompareRequest: Encodable {
    let grocery_list: String
    let pincode: String
}

struct ItemPrice: Decodable, Identifiable {
    var id: String { platform }
    let platform: String
    let name: String
    let price: Double
    let unit: String
}

struct PriceRow: Decodable, Identifiable {
    var id: String { query }
    let query: String
    let prices: [ItemPrice]
    let cheapest_platform: String?
}

struct CartSummary: Decodable, Identifiable {
    var id: String { platform }
    let platform: String
    let item_count: Int
    let subtotal: Double
    let delivery_fee: Double
    let total: Double
    let items: [String]
}

struct CompareResult: Decodable {
    let job_id: String
    let price_matrix: [PriceRow]
    let recommended_carts: [CartSummary]
    let single_best_cart: CartSummary?
    let total_savings: Double
    let savings_pct: Double
    let unmatched_items: [String]
}

struct JobStatusResponse: Decodable {
    let status: String
    let progress: [String: String]?
    let result: CompareResult?
    let error: String?
}

let platformColors: [String: String] = [
    "Blinkit": "#F7C900",
    "Zepto": "#8B2FC9",
    "BigBasket": "#84C225",
    "Instamart": "#FC8019",
    "AmazonFresh": "#146EB4",
    "Flipkart Minutes": "#2874F0",
]

let platformIcons: [String: String] = [
    "Blinkit": "bolt.fill",
    "Zepto": "hare.fill",
    "BigBasket": "basket.fill",
    "Instamart": "flame.fill",
    "AmazonFresh": "leaf.fill",
    "Flipkart Minutes": "clock.fill",
]
