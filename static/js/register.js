document.addEventListener("DOMContentLoaded", function () {
    const loadButton = document.getElementById("loadRoutes");
    const routeContainer = document.getElementById("routeContainer");
    const routeSelect = document.getElementById("routeSelect");
    const formContainer = document.getElementById("formContainer");
    const registerForm = document.getElementById("registerForm");

    loadButton.addEventListener("click", async () => {
        const response = await fetch("/get_routes");
        const data = await response.json();

        routeSelect.innerHTML = "";
        data.routes.forEach(r => {
            const opt = document.createElement("option");
            opt.value = r.route_id;
            opt.textContent = `${r.route_name} (${r.available_seats} seats left)`;
            routeSelect.appendChild(opt);
        });

        routeContainer.style.display = "block";
    });

    routeSelect.addEventListener("change", () => {
        formContainer.style.display = "block";
    });

    registerForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const selectedRoute = routeSelect.value;
        const formData = {
            name: registerForm.name.value,
            email: registerForm.email.value,
            phone: registerForm.phone.value,
            route_id: selectedRoute
        };

        const res = await fetch("/api/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(formData)
        });

        const data = await res.json();
        if (data.success) {
            alert(`Registration Successful!\nRegistration ID: ${data.registration_id}\nPayment ID: ${data.payment_id}`);
        } else {
            alert(data.error || "Something went wrong");
        }
    });
});

