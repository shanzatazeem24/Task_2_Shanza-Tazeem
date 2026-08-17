const form = document.getElementById("expenseForm");


// -----------------------------
// ADD EXPENSE
// -----------------------------

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const date = document.getElementById("date").value;
    const amount = document.getElementById("amount").value;
    const category = document.getElementById("category").value;

    const response = await fetch("/add", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            date: date,
            amount: amount,
            category: category
        })

    });

    const data = await response.json();

    if (response.ok) {

        alert("Expense added successfully!");

        form.reset();

        loadAllData();

    } else {

        alert(data.error);

    }

});


// -----------------------------
// LOAD SUMMARY
// -----------------------------

async function loadSummary() {

    const response = await fetch("/summary");

    const data = await response.json();


    document.getElementById("totalTransactions")
        .textContent = data.total_transactions;


    document.getElementById("averageExpense")
        .textContent = "Rs. " + data.average_expense.toFixed(2);


    document.getElementById("largestExpense")
        .textContent = "Rs. " + data.largest_expense.toFixed(2);


    document.getElementById("totalAmount")
        .textContent = "Rs. " + data.total_amount.toFixed(2);
}


// -----------------------------
// LOAD TRANSACTIONS
// -----------------------------

async function loadTransactions() {

    const response = await fetch("/transactions");

    const transactions = await response.json();

    const container =
        document.getElementById("transactions");


    if (transactions.length === 0) {

        container.innerHTML =
            '<p class="empty">No transactions yet.</p>';

        return;
    }


    container.innerHTML = "";


    transactions.forEach(transaction => {

        const row = document.createElement("div");

        row.className = "transaction";


        row.innerHTML = `

            <div class="transaction-info">

                <div class="transaction-icon">
                    💳
                </div>

                <div>

                    <strong>${transaction.category}</strong>

                    <small>
                        ${transaction.date}
                    </small>

                </div>

            </div>


            <div class="transaction-right">

                <strong>
                    Rs. ${transaction.amount.toFixed(2)}
                </strong>

                <button
                    class="delete-btn"
                    onclick="deleteTransaction(${transaction.id})">

                    Delete

                </button>

            </div>

        `;


        container.appendChild(row);

    });
}


// -----------------------------
// DELETE TRANSACTION
// -----------------------------

async function deleteTransaction(id) {

    if (!confirm("Delete this transaction?")) {
        return;
    }


    await fetch(`/delete/${id}`, {

        method: "DELETE"

    });


    loadAllData();
}


// -----------------------------
// MONTHLY SUMMARY
// -----------------------------

async function loadMonthlySummary() {

    const response =
        await fetch("/monthly-summary");

    const data = await response.json();

    const container =
        document.getElementById("monthlySummary");


    if (data.length === 0) {

        container.innerHTML =
            '<p class="empty">No monthly data available.</p>';

        return;
    }


    container.innerHTML = "";


    data.forEach(item => {

        const row =
            document.createElement("div");

        row.className = "monthly-row";


        row.innerHTML = `

            <span>
                ${item.month}
            </span>

            <strong>
                Rs. ${item.total.toFixed(2)}
            </strong>

        `;


        container.appendChild(row);

    });
}


// -----------------------------
// LOAD EVERYTHING
// -----------------------------

function loadAllData() {

    loadSummary();

    loadTransactions();

    loadMonthlySummary();

}


// Load when page opens

loadAllData();