document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".message-close").forEach(function (button) {
        button.addEventListener("click", function () {
            button.closest(".message").remove();
        });
    });

    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!window.confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });

    const quantityInputs = document.querySelectorAll(".quantity-input");
    const totalElement = document.getElementById("order-total");
    if (quantityInputs.length && totalElement) {
        const currency = new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: "INR",
            minimumFractionDigits: 2
        });
        const updateTotal = function () {
            let total = 0;
            document.querySelectorAll(".order-line").forEach(function (row) {
                const quantity = Number(row.querySelector(".quantity-input").value || 0);
                total += Number(row.dataset.price) * quantity;
            });
            totalElement.textContent = currency.format(total);
        };
        quantityInputs.forEach(function (input) {
            input.addEventListener("input", updateTotal);
        });
        updateTotal();
    }
});
