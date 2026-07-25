document.addEventListener("DOMContentLoaded", function () {

    const buttons = document.querySelectorAll(".azure-action");

    const toastElement = document.getElementById("azureToast");

    const toastBody = toastElement.querySelector(".toast-body");

    const toast = new bootstrap.Toast(toastElement);

    buttons.forEach(button => {

        button.addEventListener("click", function () {

            buttons.forEach(btn => {

                btn.classList.add("disabled");

                btn.style.pointerEvents = "none";

            });

            const action = this.dataset.action;

            this.innerHTML = `
                <span class="spinner-border spinner-border-sm me-2"></span>
                ${action}...
            `;

            toastBody.innerHTML = `
                <i class="bi bi-cloud-fill"></i>
                ${action} Azure Virtual Machine...
            `;

            toast.show();

        });

    });

});
document.addEventListener("DOMContentLoaded", function () {

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function(alert) {

        setTimeout(function() {

            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();

        }, 5000);

    });

});