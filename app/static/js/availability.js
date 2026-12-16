/* QuietLibrary — vérification des disponibilités via l'API JSON. */
(function () {
    "use strict";

    var widgets = document.querySelectorAll("[data-availability-widget]");
    if (!widgets.length) {
        return;
    }

    widgets.forEach(function (widget) {
        var apiUrl = widget.dataset.apiUrl;
        var fixedRoomId = widget.dataset.roomId || "";
        var roomSelect = widget.querySelector("select[name='salle_id']");
        var dateInput = widget.querySelector("[data-date-input]");
        var startInput = widget.querySelector("[data-start-input]");
        var endInput = widget.querySelector("[data-end-input]");
        var checkButton = widget.querySelector("[data-check-availability]");
        var resultBox =
            widget.querySelector("[data-availability-result]") ||
            document.querySelector("[data-availability-result]");
        var bookedBox =
            widget.querySelector("[data-booked-slots]") ||
            document.querySelector("[data-booked-slots]");

        if (!apiUrl || !dateInput) {
            return;
        }

        var currentRoomId = function () {
            if (roomSelect) {
                return roomSelect.value;
            }
            return fixedRoomId;
        };

        var showResult = function (type, message) {
            if (!resultBox) {
                return;
            }
            resultBox.hidden = false;
            resultBox.className = "availability-result availability-result--" + type;
            resultBox.textContent = "";

            var icon = document.createElement("i");
            icon.className =
                type === "success"
                    ? "bi bi-check-circle-fill"
                    : type === "danger"
                    ? "bi bi-x-circle-fill"
                    : type === "warning"
                    ? "bi bi-exclamation-triangle-fill"
                    : "bi bi-info-circle-fill";
            icon.setAttribute("aria-hidden", "true");

            var text = document.createElement("span");
            text.textContent = message;

            resultBox.appendChild(icon);
            resultBox.appendChild(text);
        };

        var clearResult = function () {
            if (!resultBox) {
                return;
            }
            resultBox.hidden = true;
            resultBox.textContent = "";
        };

        var renderBookedSlots = function (slots) {
            if (!bookedBox) {
                return;
            }
            bookedBox.textContent = "";

            if (!slots || slots.length === 0) {
                var empty = document.createElement("span");
                empty.className = "slot-empty";
                empty.innerHTML = '<i class="bi bi-check2-circle" aria-hidden="true"></i> Aucun créneau réservé à cette date.';
                bookedBox.appendChild(empty);
                return;
            }

            slots.forEach(function (slot) {
                var chip = document.createElement("span");
                chip.className = "slot-chip";
                chip.innerHTML = '<i class="bi bi-clock" aria-hidden="true"></i>';
                chip.appendChild(
                    document.createTextNode(slot.debut + " – " + slot.fin)
                );
                bookedBox.appendChild(chip);
            });
        };

        var buildParams = function (includeSlot) {
            var params = new URLSearchParams();
            params.set("salle_id", currentRoomId());
            params.set("date", dateInput.value);
            if (includeSlot) {
                params.set("debut", startInput ? startInput.value : "");
                params.set("fin", endInput ? endInput.value : "");
            }
            return params;
        };

        var requestAvailability = async function (params) {
            var response = await fetch(apiUrl + "?" + params.toString(), {
                headers: { Accept: "application/json" },
                credentials: "same-origin"
            });
            var data = await response.json().catch(function () {
                return {};
            });
            if (!response.ok) {
                var messages = data.messages || [data.erreur || "La vérification a échoué."];
                throw new Error(messages.join(" "));
            }
            return data;
        };

        var loadBookedSlots = async function () {
            if (!bookedBox) {
                return;
            }
            if (!currentRoomId() || !dateInput.value) {
                bookedBox.innerHTML = '<span class="text-muted">Sélectionnez une salle et une date.</span>';
                return;
            }

            bookedBox.innerHTML = '<span class="slot-loading"><span class="spinner-border spinner-border-sm" aria-hidden="true"></span> Chargement des créneaux…</span>';
            try {
                var data = await requestAvailability(
                    buildParams(false)
                );
                renderBookedSlots(data.creneaux_occupes);
            } catch (error) {
                bookedBox.innerHTML = "";
                var errorMessage = document.createElement("span");
                errorMessage.className = "slot-empty slot-empty--error";
                errorMessage.textContent = error.message;
                bookedBox.appendChild(errorMessage);
            }
        };

        var checkAvailability = async function () {
            var missing = [];
            if (!currentRoomId()) {
                missing.push("la salle");
            }
            if (!dateInput.value) {
                missing.push("la date");
            }
            if (!startInput || !startInput.value) {
                missing.push("l'heure de début");
            }
            if (!endInput || !endInput.value) {
                missing.push("l'heure de fin");
            }

            if (missing.length) {
                showResult("warning", "Veuillez renseigner " + missing.join(", ") + ".");
                return;
            }
            if (startInput.value >= endInput.value) {
                showResult(
                    "warning",
                    "L'heure de début doit être strictement antérieure à l'heure de fin."
                );
                return;
            }

            var initialHtml = checkButton ? checkButton.innerHTML : "";
            if (checkButton) {
                checkButton.disabled = true;
                checkButton.innerHTML = '<span class="spinner-border spinner-border-sm" aria-hidden="true"></span> Vérification…';
            }

            try {
                var data = await requestAvailability(buildParams(true));
                renderBookedSlots(data.creneaux_occupes);
                if (data.disponible === true) {
                    showResult("success", data.message);
                } else {
                    showResult("danger", data.message || "Ce créneau n'est pas disponible.");
                }
            } catch (error) {
                showResult("danger", error.message);
            } finally {
                if (checkButton) {
                    checkButton.disabled = false;
                    checkButton.innerHTML = initialHtml;
                }
            }
        };

        if (checkButton) {
            checkButton.addEventListener("click", checkAvailability);
        }

        dateInput.addEventListener("change", function () {
            clearResult();
            loadBookedSlots();
        });
        if (roomSelect) {
            roomSelect.addEventListener("change", function () {
                clearResult();
                loadBookedSlots();
            });
        }

        /* Sur la fiche salle, la date du jour est préremplie : on affiche
           immédiatement les créneaux occupés. */
        if (currentRoomId() && dateInput.value) {
            loadBookedSlots();
        }
    });
})();
