import SwiftUI

struct GroceryListInputView: View {
    @StateObject private var vm = CompareViewModel()
    @State private var groceryText = ""
    @State private var pincode = UserDefaults.standard.string(forKey: "saved_pincode") ?? ""
    @State private var showingResults = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {

                    // Header
                    VStack(alignment: .leading, spacing: 6) {
                        Text("GroceriesCompare")
                            .font(.largeTitle.bold())
                        Text("Find the cheapest cart across all apps")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.top, 8)

                    // Pincode field
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Delivery Pincode", systemImage: "location.fill")
                            .font(.headline)
                        TextField("e.g. 500032", text: $pincode)
                            .keyboardType(.numberPad)
                            .padding(12)
                            .background(.quaternary, in: RoundedRectangle(cornerRadius: 10))
                            .onChange(of: pincode) { _, new in
                                UserDefaults.standard.set(new, forKey: "saved_pincode")
                            }
                    }

                    // Grocery list
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Your Grocery List", systemImage: "list.bullet")
                            .font(.headline)
                        Text("One item per line, or comma-separated. Include quantity if needed.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        TextEditor(text: $groceryText)
                            .frame(minHeight: 160)
                            .padding(8)
                            .background(.quaternary, in: RoundedRectangle(cornerRadius: 10))
                            .overlay(
                                RoundedRectangle(cornerRadius: 10)
                                    .stroke(.quaternary, lineWidth: 1)
                            )
                    }

                    // Example chips
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack {
                            ForEach(exampleLists, id: \.self) { example in
                                Button(example) {
                                    groceryText = example
                                }
                                .buttonStyle(.bordered)
                                .font(.caption)
                            }
                        }
                    }

                    // Compare button
                    Button {
                        Task { await vm.compare(groceryText: groceryText, pincode: pincode) }
                        showingResults = true
                    } label: {
                        Label("Compare Prices", systemImage: "magnifyingglass")
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 4)
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                    .disabled(groceryText.trimmingCharacters(in: .whitespaces).isEmpty || pincode.count < 6)
                }
                .padding(.horizontal)
            }
            .navigationBarTitleDisplayMode(.inline)
            .navigationDestination(isPresented: $showingResults) {
                if vm.isLoading || vm.result != nil || vm.error != nil {
                    ScanProgressView(vm: vm)
                }
            }
        }
    }

    private let exampleLists = [
        "2L milk, eggs 12, amul butter 500g",
        "tomatoes 1kg, onions 2kg, potatoes",
        "bread, atta 5kg, sugar 1kg, oil 1L",
    ]
}
