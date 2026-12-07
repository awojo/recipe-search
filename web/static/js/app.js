"use strict";

const $ = id => document.getElementById(id);

const state = {
    configurations: [],
    evaluation: null,
    metric: "P@10"
};

const configNames = {
    E01: "TF-IDF baseline",
    E02: "TF-IDF with whitespace tokenization",
    E03: "TF-IDF with Porter stemming",
    E04: "TF-IDF with stopword removal",
    E05: "Term frequency (TF)",
    E06: "BM25"
};

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[char]));
}

function format(value, digits = 4) {
    return Number(value).toFixed(digits);
}

function formatTime(ms) {
    return ms >= 1000
        ? `${format(ms / 1000, 2)} s`
        : `${format(ms, 2)} ms`;
}

function rankingName(value) {
    return {
        bm25: "BM25",
        tfidf: "TF-IDF",
        tf: "Term frequency"
    }[value] || value;
}

async function api(path, data) {
    const options = data === undefined ? {} : {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    };

    const response = await fetch(path, options);

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error("The server returned an unexpected response.");
    }

    if (!response.ok) {
        throw new Error(result.error || "Request failed.");
    }

    return result;
}

function showError(element, error) {
    element.innerHTML = `
        <div class="error">${escapeHTML(error.message)}</div>
    `;
}

function loading(element, message) {
    element.innerHTML = `
        <div class="loading">${escapeHTML(message)}</div>
    `;
}

function stat(value, label) {
    return `
        <div class="stat">
            <strong>${escapeHTML(value)}</strong>
            <span>${escapeHTML(label)}</span>
        </div>
    `;
}

function table(headers, rows) {
    return `
        <table>
            <thead>
                <tr>
                    ${headers.map(h => `<th>${escapeHTML(h)}</th>`).join("")}
                </tr>
            </thead>
            <tbody>
                ${rows.map(row => `
                    <tr class="${row[0] === "E06" ? "best-row" : ""}">
                        ${row.map(value => `<td>${escapeHTML(value)}</td>`).join("")}
                    </tr>
                `).join("")}
            </tbody>
        </table>
    `;
}

function relevanceLabel(value) {
    if (value === 1) {
        return '<span class="relevance relevant">Relevant</span>';
    }

    if (value === 0) {
        return '<span class="relevance irrelevant">Not relevant</span>';
    }

    return '<span class="relevance unjudged">Not judged</span>';
}

function openRecipe(recipe) {
    $("recipe-detail").innerHTML = `
        <h2>${escapeHTML(recipe.title)}</h2>

        <p class="recipe-meta">
            Recipe ID: ${escapeHTML(recipe.recipe_id)}
            · Retrieval score: ${format(recipe.score)}
        </p>

        <p class="recipe-meta">
            The retrieval score measures how strongly the
            ranking algorithm matches this recipe to the query.
            It is not a relevance percentage or probability.
            Scores from different ranking methods are not
            directly comparable.
        </p>

        <h3>Ingredients</h3>
        <ul>
            ${recipe.ingredients.map(item => `
                <li>${escapeHTML(item)}</li>
            `).join("")}
        </ul>

        <h3>Directions</h3>
        <ol>
            ${recipe.directions.map(item => `
                <li>${escapeHTML(item)}</li>
            `).join("")}
        </ol>
    `;

    $("recipe-dialog").showModal();
}

function recipeCard(recipe) {
    const card = document.createElement("article");

    card.className = "recipe-card";

    const matched = recipe.matched_ingredients || [];

    card.innerHTML = `
        <div class="recipe-top">
            <span class="rank">${recipe.rank}</span>
            <div>
                <h3>${escapeHTML(recipe.title)}</h3>
                <div class="recipe-meta">
                    ${recipe.ingredients.length} ingredients
                    · Retrieval score ${format(recipe.score)}
                </div>
                ${"relevance" in recipe
                    ? relevanceLabel(recipe.relevance)
                    : ""}
            </div>
        </div>

        ${matched.length ? `
            <div class="matched">
                ${matched.map(item => `
                    <span class="ingredient">${escapeHTML(item)}</span>
                `).join("")}
            </div>
        ` : ""}

        <button class="secondary">View recipe</button>
    `;

    card.querySelector("button").addEventListener(
        "click",
        () => openRecipe(recipe)
    );

    return card;
}

function renderRecipes(container, recipes) {
    container.innerHTML = "";

    if (!recipes.length) {
        container.innerHTML = `
            <div class="empty-state">
                <h3>No matching recipes</h3>
                <p>Try different ingredients or a shorter query.</p>
            </div>
        `;
        return;
    }

    recipes.forEach(recipe => {
        container.appendChild(recipeCard(recipe));
    });
}

let searchVersion = 0;
let refreshTimer;

async function runSearch() {
    clearTimeout(refreshTimer);
    const version = ++searchVersion;
    const container = $("search-results");
    const button = $("search-form").querySelector("button");

    const data = {
        query: $("search-query").value,
        ranking: $("ranking").value,
        tokenizer: $("tokenizer").value,
        stemming: $("stemming").checked,
        remove_stopwords: $("stopwords").checked,
        k: Number($("result-count").value)
    };

    button.disabled = true;

    $("search-stats").innerHTML = "";

    loading(container, "Searching recipes...");

    try {
        const result = await api("/api/search", data);

        if (version !== searchVersion) return;

        $("search-summary").innerHTML = `
            <h2>${result.result_count} results</h2>
            <p>
                Query: ${escapeHTML(result.query)}
                · ${escapeHTML(rankingName(result.settings.ranking))}
            </p>
        `;

        $("search-stats").innerHTML = [
            stat(result.corpus_size.toLocaleString(), "Indexed recipes"),
            stat(result.vocabulary_size.toLocaleString(), "Vocabulary"),
            stat(formatTime(result.search_ms), "Search time"),
            stat(formatTime(result.index_setup_ms), "Index setup")
        ].join("");

        renderRecipes(container, result.results);

    } catch (error) {
        if (version === searchVersion) {
            showError(container, error);
        }

    } finally {
        if (version === searchVersion) {
            button.disabled = false;
        }
    }
}

function comparisonColumn(result) {
    const column = document.createElement("div");

    column.className = "comparison-column";

    const settings = result.settings;

    column.innerHTML = `
        <div class="panel">
            <div class="eyebrow">Configuration</div>
            <h2>${escapeHTML(result.experiment_id)} · ${escapeHTML(configNames[result.experiment_id])}</h2>
            <p class="recipe-meta">
                Ranking: ${escapeHTML(rankingName(settings.ranking))}
                <br>
                Tokenizer: ${escapeHTML(settings.tokenizer)}
                <br>
                Stemming: ${settings.stemming ? "On" : "Off"}
                · Stopwords: ${settings.remove_stopwords ? "Removed" : "Kept"}
                <br>
                Search: ${format(result.search_ms, 2)} ms
            </p>
        </div>
    `;

    result.results.forEach(recipe => {
        column.appendChild(recipeCard(recipe));
    });

    return column;
}

async function runComparison() {
    const container = $("compare-results");
    const button = $("compare-form").querySelector("button");

    const configurations = [
        $("compare-a").value,
        $("compare-b").value,
        $("compare-c").value
    ].filter(Boolean);

    if (new Set(configurations).size !== configurations.length) {
        showError(container, new Error("Select distinct configurations."));
        return;
    }

    button.disabled = true;

    loading(container, "Comparing retrieval configurations...");

    try {
        const result = await api("/api/compare", {
            query: $("compare-query").value,
            configurations,
            k: 10
        });

        container.innerHTML = "";

        result.comparisons.forEach(item => {
            container.appendChild(comparisonColumn(item));
        });

    } catch (error) {
        showError(container, error);

    } finally {
        button.disabled = false;
    }
}

function chartRow(label, value, className = "") {
    const width = Math.max(0, Math.min(100, Number(value) * 100));

    return `
        <div class="chart-row">
            <span>${escapeHTML(label)}</span>
            <div class="chart-track">
                <div class="chart-bar ${className}"
                     style="width:${width}%"></div>
            </div>
            <strong>${format(value)}</strong>
        </div>
    `;
}

function renderAggregateChart() {
    if (!state.evaluation) return;

    const rows = state.evaluation.summary;
    const metric = state.metric;

    const best = Math.max(
        ...rows.map(row => Number(row[metric]))
    );

    $("metric-chart").innerHTML = `
        <p class="recipe-meta">
            ${escapeHTML(metric)} · Scale: 0 to 1
        </p>
        ${rows.map(row => chartRow(
            `${row.experiment_id} ${configNames[row.experiment_id]}`,
            row[metric],
            Number(row[metric]) === best ? "best" : ""
        )).join("")}
    `;
}

function renderPairedChart() {
    const data = state.evaluation.per_query;

    function average(rows) {
        return rows.reduce(
            (sum, row) => sum + Number(row.precision), 0
        ) / rows.length;
    }

    $("paired-chart").innerHTML = `
        <p class="recipe-meta">
            Mean P@10 · Green: base queries · Orange: modified queries
        </p>

        ${Object.entries(data).map(([id, rows]) => {
            const base = rows.filter(
                row => Number(row.query_id.slice(1)) % 2 === 1
            );

            const modified = rows.filter(
                row => Number(row.query_id.slice(1)) % 2 === 0
            );

            return `
                <h3>${id} · ${escapeHTML(configNames[id])}</h3>
                ${chartRow("Base queries", average(base), "best")}
                ${chartRow("Modified queries", average(modified), "modified")}
            `;
        }).join("")}
    `;
}

function renderQueryMetrics() {
    if (!state.evaluation) return;

    const id = $("evaluation-query").value;

    const query = state.evaluation.queries.find(
        row => row.query_id === id
    );

    if (!query) return;

    $("query-rubric").innerHTML = `
        <strong>Relevance criteria</strong>
        <p>${escapeHTML(query.relevance_determination)}</p>
        <strong>Boolean analog</strong>
        <p>${escapeHTML(query.boolean_analog)}</p>
    `;

    const rows = Object.entries(
        state.evaluation.per_query
    ).map(([configId, records]) => {
        const record = records.find(
            row => row.query_id === id
        );

        return [
            configId,
            configNames[configId],
            format(record.precision),
            format(record.ndcg),
            format(record.reciprocal_rank)
        ];
    });

    $("query-metrics").innerHTML = table(
        ["ID", "Configuration", "P@10", "nDCG@10", "MRR@10"],
        rows
    );

    $("query-inspection").innerHTML = "";
}

async function inspectQuery() {
    const container = $("query-inspection");
    const button = $("inspect-query");
    const queryId = $("evaluation-query").value;

    button.disabled = true;

    loading(container, "Retrieving and checking relevance judgments...");

    try {
        const data = await api(
            `/api/evaluation/query/${encodeURIComponent(queryId)}`
        );

        if ($("evaluation-query").value !== queryId) return;

        container.innerHTML = "";

        const grid = document.createElement("div");
        grid.className = "comparison-grid";

        data.comparisons.forEach(result => {
            grid.appendChild(comparisonColumn(result));
        });

        container.appendChild(grid);

    } catch (error) {
        showError(container, error);

    } finally {
        button.disabled = false;
    }
}

async function loadEvaluation() {
    if (state.evaluation) return;

    loading($("evaluation-stats"), "Loading experimental results...");

    try {
        state.evaluation = await api("/api/evaluation");

        const summary = state.evaluation.summary;

        const baseline = summary.find(
            row => row.experiment_id === "E01"
        );

        const bm25 = summary.find(
            row => row.experiment_id === "E06"
        );

        const improvement = (
            (Number(bm25["P@10"]) - Number(baseline["P@10"]))
            / Number(baseline["P@10"])
        ) * 100;

        $("evaluation-stats").innerHTML = [
            stat(format(bm25["P@10"]), "BM25 precision"),
            stat(format(bm25["NDCG@10"]), "BM25 nDCG"),
            stat(format(bm25["MRR@10"]), "BM25 MRR"),
            stat(`+${format(improvement, 2)}%`, "Relative precision gain")
        ].join("");

        $("evaluation-table").innerHTML = table(
            ["ID", "Configuration", "P@10", "nDCG@10", "MRR@10"],
            summary.map(row => [
                row.experiment_id,
                configNames[row.experiment_id],
                format(row["P@10"]),
                format(row["NDCG@10"]),
                format(row["MRR@10"])
            ])
        );

        $("evaluation-query").innerHTML =
            state.evaluation.queries.map(row => `
                <option value="${escapeHTML(row.query_id)}">
                    ${escapeHTML(row.query_id)} · ${escapeHTML(row.query)}
                </option>
            `).join("");

        renderAggregateChart();
        renderPairedChart();
        renderQueryMetrics();

    } catch (error) {
        state.evaluation = null;
        showError($("evaluation-stats"), error);
    }
}

async function initialize() {
    try {
        const health = await api("/api/health");

        $("system-status").textContent =
            health.dataset_available && health.evaluation_available
                ? "● System ready"
                : "Required files missing";

        state.configurations = await api("/api/configurations");

        const options = state.configurations.map(row => `
            <option value="${escapeHTML(row.experiment_id)}">
                ${escapeHTML(row.experiment_id)}
                · ${escapeHTML(configNames[row.experiment_id])}
            </option>
        `).join("");

        $("compare-a").innerHTML = options;
        $("compare-b").innerHTML = options;

        $("compare-c").innerHTML =
            '<option value="">None</option>' + options;

        $("compare-a").value = "E01";
        $("compare-b").value = "E06";

    } catch (error) {
        $("system-status").textContent = "System unavailable";
        console.error(error);
    }
}

document.querySelectorAll(".nav-button").forEach(button => {
    button.addEventListener("click", () => {
        document.querySelectorAll(".nav-button").forEach(item => {
            item.classList.toggle("active", item === button);
        });

        document.querySelectorAll(".page").forEach(page => {
            page.classList.toggle(
                "active",
                page.id === `page-${button.dataset.page}`
            );
        });

        if (button.dataset.page === "evaluation") {
            loadEvaluation();
        }

        window.scrollTo({top: 0, behavior: "smooth"});
    });
});

$("search-form").addEventListener("submit", event => {
    event.preventDefault();
    runSearch();
});

document.querySelectorAll("[data-query]").forEach(button => {
    button.addEventListener("click", () => {
        $("search-query").value = button.dataset.query;
        if (!$("search-form").querySelector("button").disabled) {
            runSearch();
        }
    });
});

function scheduleSearchRefresh() {
    clearTimeout(refreshTimer);

    if (!$("search-query").value.trim()) return;

    ++searchVersion;

    loading($("search-results"), "Updating search results...");
    $("search-stats").innerHTML = "";
    $("search-summary").innerHTML =
        "<h2>Updating results...</h2>";

    refreshTimer = setTimeout(runSearch, 300);
}

[
    "ranking",
    "tokenizer",
    "stemming",
    "stopwords",
    "result-count"
].forEach(id => {
    $(id).addEventListener("change", scheduleSearchRefresh);
});

$("reset-settings").addEventListener("click", () => {
    $("ranking").value = "bm25";
    $("tokenizer").value = "regex";
    $("stemming").checked = false;
    $("stopwords").checked = false;
    $("result-count").value = "10";
    scheduleSearchRefresh();
});

$("compare-form").addEventListener("submit", event => {
    event.preventDefault();
    runComparison();
});

document.querySelectorAll("[data-metric]").forEach(button => {
    button.addEventListener("click", () => {
        state.metric = button.dataset.metric;

        document.querySelectorAll("[data-metric]").forEach(item => {
            item.classList.toggle("active", item === button);
        });

        renderAggregateChart();
    });
});

$("evaluation-query").addEventListener(
    "change", renderQueryMetrics
);

$("inspect-query").addEventListener(
    "click", inspectQuery
);

$("close-dialog").addEventListener("click", () => {
    $("recipe-dialog").close();
});

initialize();
