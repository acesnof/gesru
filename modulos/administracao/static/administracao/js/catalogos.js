(function () {
    "use strict";

    var root = document.getElementById("catalogos-admin");
    if (!root) {
        return;
    }

    var navItems = Array.prototype.slice.call(
        root.querySelectorAll(".catalogo-nav-item")
    );
    var table = root.querySelector(".catalogos-table");
    var tableHead = table.querySelector("thead");
    var tableBody = table.querySelector("tbody");
    var loading = root.querySelector(".catalogos-loading");
    var empty = root.querySelector(".catalogos-empty");
    var error = root.querySelector(".catalogos-error");
    var headingIcon = root.querySelector(".catalogos-heading-icon i");
    var headingTitle = root.querySelector(".catalogos-heading h3");
    var headingCopy = root.querySelector(".catalogos-heading p");
    var newButton = root.querySelector(".catalogos-new");
    var searchInput = root.querySelector(".catalogos-search");
    var clearSearch = root.querySelector(".catalogos-clear-search");
    var filterInput = root.querySelector(".catalogos-filter");
    var meta = root.querySelector(".catalogos-meta");
    var range = root.querySelector(".catalogos-range");
    var pagination = root.querySelector(".catalogos-pagination");
    var csrfInput = document.querySelector(
        "#catalogos-csrf input[name='csrfmiddlewaretoken']"
    );
    var csrfToken = csrfInput ? csrfInput.value : "";
    var formModal = document.getElementById("catalogoFormModal");
    var formModalTitle = formModal.querySelector(".modal-title");
    var formElement = formModal.querySelector("form");
    var formBody = formModal.querySelector(".catalogo-modal-form-body");
    var saveButton = formModal.querySelector(".catalogo-save");
    var deleteModal = document.getElementById("catalogoDeleteModal");
    var deleteName = deleteModal.querySelector(".catalogo-delete-name");
    var deleteButton = deleteModal.querySelector(".catalogo-delete-confirm");
    var alerta = root.querySelector(".catalogos-alerta");

    // Evita conflitos de posicionamento/z-index causados pelos wrappers animados
    // do dashboard. O Bootstrap recomenda os modais como filhos diretos do body.
    for (const element of [formModal, deleteModal]) {
        if (element.parentElement !== document.body) document.body.appendChild(element);
    }

    var state = {
        active: null,
        page: 1,
        query: "",
        createUrl: "",
        formUrl: "",
        deleteUrl: "",
        request: null,
    };

    function escapeHtml(value) {
        return String(value == null ? "" : value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    function showModal(element) {
        bootstrap.Modal.getOrCreateInstance(element).show();
    }

    function hideModal(element) {
        bootstrap.Modal.getOrCreateInstance(element).hide();
    }

    function toast(message, type) {
        if (type !== "error") {
            alerta.innerHTML = "";
            return;
        }
        alerta.innerHTML =
            '<div class="alert alert-danger alert-dismissible py-2 mb-3" role="alert">' +
            escapeHtml(message) +
            '<button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Fechar"></button></div>';
    }

    function setView(name) {
        table.style.display = name === "table" ? "table" : "none";
        loading.classList.toggle("show", name === "loading");
        empty.classList.toggle("show", name === "empty");
        error.classList.toggle("show", name === "error");
    }

    function buildUrl(baseUrl) {
        var params = new URLSearchParams();
        params.set("pagina", String(state.page));
        if (state.query) {
            params.set("q", state.query);
        }
        return baseUrl + (baseUrl.indexOf("?") === -1 ? "?" : "&") + params.toString();
    }

    function setHeaderFromNav(item) {
        var color = item.dataset.color || "#1ab394";
        root.style.setProperty("--catalogo-accent", color);
        formModal.style.setProperty("--catalogo-accent", color);
        headingTitle.textContent = item.dataset.title;
        headingCopy.textContent = item.dataset.description;
        headingIcon.className = "ti " + item.dataset.icon;
    }

    function updateNavCount(slug, total) {
        var item = root.querySelector(
            '.catalogo-nav-item[data-slug="' + slug + '"]'
        );
        if (item) {
            item.querySelector(".catalogo-nav-count").textContent = total;
        }
    }

    function renderPagination(data) {
        pagination.innerHTML = "";

        var previous = document.createElement("button");
        previous.type = "button";
        previous.className = "btn btn-light btn-sm btn-icon";
        previous.disabled = !data.tem_anterior;
        previous.dataset.page = data.pagina_anterior || "";
        previous.title = "Página anterior";
        previous.innerHTML = '<i class="ti ti-chevron-left"></i>';

        var current = document.createElement("span");
        current.className = "small text-muted";
        current.textContent =
            "Página " + data.pagina + " de " + data.total_paginas;

        var next = document.createElement("button");
        next.type = "button";
        next.className = "btn btn-light btn-sm btn-icon";
        next.disabled = !data.tem_seguinte;
        next.dataset.page = data.pagina_seguinte || "";
        next.title = "Página seguinte";
        next.innerHTML = '<i class="ti ti-chevron-right"></i>';

        pagination.appendChild(previous);
        pagination.appendChild(current);
        pagination.appendChild(next);
        range.textContent = data.total
            ? "A mostrar " +
              data.inicio +
              "–" +
              data.fim +
              " de " +
              data.total +
              " registos"
            : "Sem registos";
    }

    function renderTable(data) {
        tableHead.innerHTML =
            "<tr>" +
            data.colunas
                .map(function (column) {
                    return "<th>" + escapeHtml(column) + "</th>";
                })
                .join("") +
            '<th class="text-end" style="width: 1%;"><span class="visually-hidden">Ações</span></th></tr>';

        tableBody.innerHTML = data.itens
            .map(function (item) {
                return (
                    "<tr>" +
                    item.celulas
                        .map(function (cell) {
                            return "<td>" + escapeHtml(cell) + "</td>";
                        })
                        .join("") +
                    '<td class="text-end text-nowrap">' +
                    '<button type="button" class="btn btn-soft-primary btn-icon btn-sm me-1" aria-label="Editar" ' +
                    'data-action="edit" data-url="' +
                    escapeHtml(item.editar_url) +
                    '" title="Editar"><i class="ti ti-edit" aria-hidden="true"></i></button>' +
                    '<button type="button" class="btn btn-soft-danger btn-icon btn-sm" aria-label="Eliminar" ' +
                    'data-action="delete" data-url="' +
                    escapeHtml(item.eliminar_url) +
                    '" data-name="' +
                    escapeHtml(item.identificacao) +
                    '" title="Eliminar"><i class="ti ti-trash" aria-hidden="true"></i></button>' +
                    "</td></tr>"
                );
            })
            .join("");

        state.createUrl = data.criar_url;
        newButton.disabled = false;
        meta.textContent =
            data.total +
            (data.total === 1 ? " registo" : " registos");
        updateNavCount(data.slug, data.total);
        renderPagination(data);
        setView(data.itens.length ? "table" : "empty");
    }

    function loadCatalog() {
        if (!state.active) {
            return;
        }
        if (state.request) {
            state.request.abort();
        }
        state.request = new AbortController();
        newButton.disabled = true;
        meta.textContent = "A carregar…";
        range.textContent = "";
        pagination.innerHTML = "";
        setView("loading");

        fetch(buildUrl(state.active.dataset.listUrl), {
            headers: {"X-Requested-With": "XMLHttpRequest"},
            signal: state.request.signal,
        })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error("Não foi possível carregar os registos.");
                }
                return response.json();
            })
            .then(renderTable)
            .catch(function (fetchError) {
                if (fetchError.name === "AbortError") {
                    return;
                }
                error.querySelector("span").textContent = fetchError.message;
                setView("error");
            });
    }

    function activateCatalog(item) {
        navItems.forEach(function (navItem) {
            navItem.classList.toggle("active", navItem === item);
        });
        state.active = item;
        state.page = 1;
        state.query = "";
        searchInput.value = "";
        alerta.innerHTML = "";
        setHeaderFromNav(item);
        loadCatalog();
    }

    function enhanceFormControls() {
        if (!window.jQuery || !window.jQuery.fn.select2) {
            return;
        }
        window.jQuery(formBody)
            .find("select")
            .each(function () {
                var select = window.jQuery(this);
                select.select2({
                    width: "100%",
                    dropdownParent: window.jQuery(formModal),
                    minimumResultsForSearch: 8,
                });
            });
    }

    function renderFormResponse(data) {
        formModalTitle.textContent = data.titulo;
        formBody.innerHTML = data.html;
        saveButton.innerHTML = '<i class="ti ti-device-floppy me-1" aria-hidden="true"></i>Guardar';
        enhanceFormControls();
    }

    function openForm(url) {
        state.formUrl = url;
        formModalTitle.textContent = "A carregar…";
        formBody.innerHTML =
            '<div class="text-center text-muted py-4 small"><span class="spinner-border spinner-border-sm me-1"></span>A carregar…</div>';
        saveButton.disabled = true;
        showModal(formModal);

        fetch(url, {headers: {"X-Requested-With": "XMLHttpRequest"}})
            .then(function (response) {
                if (!response.ok) {
                    throw new Error("Não foi possível abrir o formulário.");
                }
                return response.json();
            })
            .then(function (data) {
                renderFormResponse(data);
                saveButton.disabled = false;
            })
            .catch(function (formError) {
                hideModal(formModal);
                toast(formError.message, "error");
            });
    }

    function saveForm(event) {
        event.preventDefault();
        if (!state.formUrl) {
            return;
        }
        saveButton.disabled = true;
        var original = saveButton.innerHTML;
        saveButton.innerHTML =
            '<span class="spinner-border spinner-border-sm me-1"></span>A guardar…';

        fetch(state.formUrl, {
            method: "POST",
            body: new FormData(formElement),
            headers: {"X-Requested-With": "XMLHttpRequest"},
        })
            .then(function (response) {
                return response.json().then(function (data) {
                    return {ok: response.ok, data: data};
                });
            })
            .then(function (result) {
                if (!result.ok) {
                    if (result.data.html) {
                        renderFormResponse(result.data);
                        var firstError = formBody.querySelector(
                            ".catalogo-field-errors, .alert-danger"
                        );
                        if (firstError) {
                            firstError.scrollIntoView({
                                behavior: "smooth",
                                block: "center",
                            });
                        }
                        return;
                    }
                    throw new Error(
                        result.data.message || "Não foi possível guardar o registo."
                    );
                }
                hideModal(formModal);
                toast(result.data.message);
                loadCatalog();
            })
            .catch(function (saveError) {
                hideModal(formModal);
                toast(saveError.message, "error");
            })
            .finally(function () {
                saveButton.disabled = false;
                if (saveButton.innerHTML.indexOf("spinner") !== -1) {
                    saveButton.innerHTML = original;
                }
            });
    }

    function askDelete(url, name) {
        state.deleteUrl = url;
        deleteName.textContent = name;
        deleteButton.disabled = false;
        showModal(deleteModal);
    }

    function deleteRecord() {
        if (!state.deleteUrl) {
            return;
        }
        deleteButton.disabled = true;
        deleteButton.innerHTML =
            '<span class="spinner-border spinner-border-sm me-1"></span>A eliminar…';

        fetch(state.deleteUrl, {
            method: "POST",
            headers: {
                "X-CSRFToken": csrfToken,
                "X-Requested-With": "XMLHttpRequest",
            },
        })
            .then(function (response) {
                return response.json().then(function (data) {
                    return {ok: response.ok, data: data};
                });
            })
            .then(function (result) {
                if (!result.ok) {
                    throw new Error(
                        result.data.message ||
                            "Não foi possível eliminar o registo."
                    );
                }
                hideModal(deleteModal);
                toast(result.data.message);
                loadCatalog();
            })
            .catch(function (deleteError) {
                hideModal(deleteModal);
                toast(deleteError.message, "error");
            })
            .finally(function () {
                deleteButton.disabled = false;
                deleteButton.innerHTML =
                    '<i class="ti ti-trash me-1" aria-hidden="true"></i>Eliminar';
            });
    }

    navItems.forEach(function (item) {
        item.addEventListener("click", function () {
            activateCatalog(item);
        });
    });

    var searchTimer;
    searchInput.addEventListener("input", function () {
        window.clearTimeout(searchTimer);
        searchTimer = window.setTimeout(function () {
            state.query = searchInput.value.trim();
            state.page = 1;
            loadCatalog();
        }, 300);
    });

    clearSearch.addEventListener("click", function () {
        searchInput.value = "";
        state.query = "";
        state.page = 1;
        searchInput.focus();
        loadCatalog();
    });

    if (filterInput) filterInput.addEventListener("input", function () {
        var term = filterInput.value.toLowerCase().trim();
        root.querySelectorAll(".catalogos-group").forEach(function (group) {
            var visible = 0;
            group.querySelectorAll(".catalogo-nav-item").forEach(function (item) {
                var matches =
                    item.textContent.toLowerCase().indexOf(term) !== -1;
                item.style.display = matches ? "" : "none";
                visible += matches ? 1 : 0;
            });
            group.style.display = visible ? "" : "none";
        });
    });

    newButton.addEventListener("click", function () {
        if (state.createUrl) {
            openForm(state.createUrl);
        }
    });

    tableBody.addEventListener("click", function (event) {
        var button = event.target.closest("[data-action]");
        if (!button) {
            return;
        }
        if (button.dataset.action === "edit") {
            openForm(button.dataset.url);
        } else if (button.dataset.action === "delete") {
            askDelete(button.dataset.url, button.dataset.name);
        }
    });

    pagination.addEventListener("click", function (event) {
        var button = event.target.closest("[data-page]");
        if (!button || button.disabled || !button.dataset.page) {
            return;
        }
        state.page = Number(button.dataset.page);
        loadCatalog();
    });

    formElement.addEventListener("submit", saveForm);
    deleteButton.addEventListener("click", deleteRecord);
    error.querySelector("button").addEventListener("click", loadCatalog);

    if (navItems.length) {
        activateCatalog(navItems[0]);
    } else if (root.dataset.listUrl) {
        activateCatalog(root);
    }
})();
