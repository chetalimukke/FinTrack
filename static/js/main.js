// Client-side JavaScript and Chart.js setup for FinTrack
document.addEventListener("DOMContentLoaded", () => {
    const typeSelect = document.getElementById("tx-type");
    const categorySelect = document.getElementById("tx-category");

    function filterCategoriesByType() {
        if (!typeSelect || !categorySelect) {
            return;
        }
        const selectedType = typeSelect.value;
        let firstVisibleValue = null;
        let currentSelectionVisible = false;

        Array.from(categorySelect.options).forEach((option) => {
            const matches = option.dataset.type === selectedType;
            option.hidden = !matches;
            option.disabled = !matches;

            if (matches) {
                if (firstVisibleValue === null) {
                    firstVisibleValue = option.value;
                }
                if (option.value === categorySelect.value) {
                    currentSelectionVisible = true;
                }
            }
        });

        if (!currentSelectionVisible && firstVisibleValue !== null) {
            categorySelect.value = firstVisibleValue;
        }
    }

    if (typeSelect && categorySelect) {
        filterCategoriesByType();
        typeSelect.addEventListener("change", filterCategoriesByType);
    }

    document.querySelectorAll("form[data-confirm-delete]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!window.confirm("Delete this transaction?")) {
                event.preventDefault();
            }
        });
    });

    loadDashboardCharts();
});

async function loadDashboardCharts() {
    const expenseCanvas = document.getElementById("expenseCategoryChart");
    const monthlyCanvas = document.getElementById("monthlyComparisonChart");
    if (!expenseCanvas || !monthlyCanvas || typeof Chart === "undefined") {
        return;
    }

    try {
        const response = await fetch("/api/chart-data");
        if (!response.ok) {
            return;
        }
        const data = await response.json();

        renderExpenseCategoryChart(expenseCanvas, data.expense_by_category);
        renderMonthlyComparisonChart(monthlyCanvas, data.monthly_summary);
    } catch (error) {
        console.error("Failed to load chart data:", error);
    }
}

function renderExpenseCategoryChart(canvas, categoryData) {
    const chartBox = document.getElementById("expense-chart-box");
    const emptyMsg = document.getElementById("expense-chart-empty");

    if (!categoryData.labels.length) {
        if (chartBox) chartBox.hidden = true;
        if (emptyMsg) emptyMsg.hidden = false;
        return;
    }

    const palette = [
        "#2563eb",
        "#dc2626",
        "#d97706",
        "#16a34a",
        "#7c3aed",
        "#0891b2",
        "#db2777",
        "#475569",
    ];

    new Chart(canvas, {
        type: "doughnut",
        data: {
            labels: categoryData.labels,
            datasets: [
                {
                    data: categoryData.values,
                    backgroundColor: categoryData.labels.map(
                        (_, idx) => palette[idx % palette.length]
                    ),
                    borderWidth: 2,
                    borderColor: "#ffffff",
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                },
            },
        },
    });
}

function renderMonthlyComparisonChart(canvas, monthlyData) {
    const chartBox = document.getElementById("monthly-chart-box");
    const emptyMsg = document.getElementById("monthly-chart-empty");

    if (!monthlyData.labels.length) {
        if (chartBox) chartBox.hidden = true;
        if (emptyMsg) emptyMsg.hidden = false;
        return;
    }

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: monthlyData.labels,
            datasets: [
                {
                    label: "Income",
                    data: monthlyData.income,
                    backgroundColor: "#16a34a",
                    borderRadius: 6,
                },
                {
                    label: "Expenses",
                    data: monthlyData.expense,
                    backgroundColor: "#dc2626",
                    borderRadius: 6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                },
            },
            plugins: {
                legend: {
                    position: "bottom",
                },
            },
        },
    });
}


