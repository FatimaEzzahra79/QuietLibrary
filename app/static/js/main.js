/* QuietLibrary — interactions générales de l'interface. */
(function () {
    "use strict";

    /* Validation Bootstrap des formulaires. */
    document.querySelectorAll(".needs-validation").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });

    /* Confirmation du mot de passe lors de l'inscription. */
    var registerForm = document.querySelector("[data-register-form]");
    if (registerForm) {
        var password = document.getElementById("mot_de_passe");
        var confirmation = document.getElementById("confirmation_mot_de_passe");

        var validatePasswords = function () {
            if (!password || !confirmation) {
                return;
            }
            if (confirmation.value && password.value !== confirmation.value) {
                confirmation.setCustomValidity("Les deux mots de passe ne correspondent pas.");
            } else {
                confirmation.setCustomValidity("");
            }
        };

        if (password && confirmation) {
            password.addEventListener("input", validatePasswords);
            confirmation.addEventListener("input", validatePasswords);
        }
    }

    /* Affichage / masquage d'un mot de passe. */
    document.querySelectorAll("[data-password-toggle]").forEach(function (button) {
        button.addEventListener("click", function () {
            var input = document.getElementById(button.dataset.target);
            if (!input) {
                return;
            }
            var isPassword = input.type === "password";
            input.type = isPassword ? "text" : "password";
            var icon = button.querySelector("i");
            if (icon) {
                icon.className = isPassword ? "bi bi-eye-slash" : "bi bi-eye";
            }
            button.setAttribute(
                "aria-label",
                isPassword ? "Masquer le mot de passe" : "Afficher le mot de passe"
            );
        });
    });

    /* Confirmation avant une action destructive. */
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            var message = form.getAttribute("data-confirm") || "Confirmez-vous cette action ?";
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    /* Recherche instantanée dans la liste des salles. */
    var searchInput = document.getElementById("room-search");
    if (searchInput) {
        var normalize = function (value) {
            return value
                .normalize("NFD")
                .replace(/[\u0300-\u036f]/g, "")
                .toLowerCase()
                .trim();
        };

        var filterRooms = function () {
            var query = normalize(searchInput.value);
            var visibleCount = 0;
            var cards = document.querySelectorAll(".room-grid-item");

            cards.forEach(function (card) {
                var article = card.querySelector("[data-room-search]");
                var haystack = article ? normalize(article.dataset.roomSearch) : "";
                var matches = !query || haystack.indexOf(query) !== -1;
                card.hidden = !matches;
                if (matches) {
                    visibleCount += 1;
                }
            });

            var emptyMessage = document.getElementById("room-search-empty");
            if (emptyMessage) {
                emptyMessage.hidden = visibleCount !== 0 || cards.length === 0;
            }
        };

        searchInput.addEventListener("input", filterRooms);
    }

    /* Empêche les formulaires de partir deux fois après un double clic. */
    document.querySelectorAll("form[data-submit-once]").forEach(function (form) {
        form.addEventListener("submit", function () {
            var button = form.querySelector("button[type='submit']");
            if (button) {
                window.setTimeout(function () {
                    button.disabled = true;
                }, 0);
            }
        });
    });
})();
