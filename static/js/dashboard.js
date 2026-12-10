(() => {
  const $ = (id) => document.getElementById(id);
  const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

  const today = new Date();
  let month = new Date(today.getFullYear(), today.getMonth(), 1);
  let nextPage = null;
  let editingId = null;
  let formType = "INCOME";
  let latestLoad = 0; // ignores answers that arrive after the month changed

  const MONTHS = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun",
    "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"];

  const pad = (n) => String(n).padStart(2, "0");
  const monthKey = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
  const isoDate = (d) => `${monthKey(d)}-${pad(d.getDate())}`;

  // Works on the string itself, so large amounts are never rounded.
  function money(value) {
    const negative = value.startsWith("-");
    const [whole, cents] = value.replace("-", "").split(".");
    const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, " ");
    const tail = cents && cents !== "00" ? `.${cents}` : "";
    return `${negative ? "−" : ""}${grouped}${tail} UZS`;
  }

  async function api(url, method = "GET", body) {
    const response = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (response.status === 403) {
      // Session ended: reloading sends the user to the login page.
      window.location.reload();
    }
    const data = response.status === 204 ? null : await response.json();
    if (!response.ok) {
      throw new Error(Object.values(data || {}).flat().join(" ") || "Xatolik yuz berdi.");
    }
    return data;
  }

  function row(item) {
    const income = item.transaction_type === "INCOME";
    const button = document.createElement("button");
    button.type = "button";
    button.addEventListener("click", () => openEditor(item.transaction_type, item));

    const text = document.createElement("span");
    text.className = "text";
    text.textContent = item.description || (income ? "Kirim" : "Chiqim");
    const date = document.createElement("small");
    date.textContent = item.date.split("-").reverse().join(".");
    text.append(date);

    const sum = document.createElement("span");
    sum.className = `sum ${income ? "income" : "expense"}`;
    sum.textContent = `${income ? "+" : "−"}${money(item.amount)}`;

    button.append(text, sum);
    const li = document.createElement("li");
    li.append(button);
    return li;
  }

  async function load() {
    const current = ++latestLoad;
    const key = monthKey(month);
    $("month-label").textContent = `${MONTHS[month.getMonth()]} ${month.getFullYear()}`;
    $("export-month").href = `/export/?month=${key}`;
    $("load-error").hidden = true;
    $("empty").hidden = true;
    $("more").hidden = true;
    $("list").replaceChildren();
    $("income").textContent = $("expense").textContent = "…";
    try {
      const [summary, page] = await Promise.all([
        api(`/api/summary/?month=${key}`),
        api(`/api/transactions/?month=${key}`),
      ]);
      if (current !== latestLoad) return;
      $("balance").textContent = money(summary.current_balance);
      $("income").textContent = money(summary.month_income);
      $("expense").textContent = money(summary.month_expense);
      showPage(page);
      $("empty").hidden = page.count > 0;
    } catch (error) {
      if (current !== latestLoad) return;
      $("load-error").textContent = "Ma'lumot yuklanmadi. Internetni tekshirib, sahifani yangilang.";
      $("load-error").hidden = false;
    }
  }

  function showPage(page) {
    $("list").append(...page.results.map(row));
    nextPage = page.next;
    $("more").hidden = !nextPage;
  }

  function openEditor(type, item) {
    formType = type;
    editingId = item ? item.id : null;
    const word = type === "INCOME" ? "Kirim" : "Chiqim";
    $("form-title").textContent = item ? `${word}ni tahrirlash` : `${word} qo'shish`;
    $("save").className = `big ${type.toLowerCase()}`;
    $("amount").value = item ? item.amount.replace(/\.00$/, "") : "";
    $("description").value = item ? item.description : "";
    $("date").value = item ? item.date : isoDate(new Date());
    $("delete").hidden = !item;
    $("form-error").hidden = true;
    updatePreview();
    $("editor").showModal();
    $("amount").focus();
  }

  const cleanAmount = () => $("amount").value.replace(/\s/g, "").replace(",", ".");
  const validAmount = (value) => /^\d{1,13}(\.\d{1,2})?$/.test(value) && Number(value) > 0;

  function updatePreview() {
    const value = cleanAmount();
    $("preview").textContent = validAmount(value) ? money(value) : "";
  }

  function showFormError(message) {
    $("form-error").textContent = message;
    $("form-error").hidden = false;
  }

  // Disables the buttons while saving, so a double tap cannot add money twice.
  async function submit(action) {
    $("save").disabled = $("delete").disabled = true;
    try {
      await action();
      $("editor").close();
      await load();
    } catch (error) {
      showFormError(error.message);
    } finally {
      $("save").disabled = $("delete").disabled = false;
    }
  }

  $("transaction-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const amount = cleanAmount();
    const date = $("date").value;
    if (!validAmount(amount)) return showFormError("0 dan katta summa kiriting.");
    if (!date) return showFormError("Sanani tanlang.");

    submit(async () => {
      const url = editingId ? `/api/transactions/${editingId}/` : "/api/transactions/";
      await api(url, editingId ? "PATCH" : "POST", {
        transaction_type: formType,
        amount,
        description: $("description").value.trim(),
        date,
      });
      // Show the month of the saved transaction, so it is visible right away.
      const [year, monthNumber] = date.split("-").map(Number);
      month = new Date(year, monthNumber - 1, 1);
    });
  });

  $("delete").addEventListener("click", () => {
    if (!window.confirm("Bu yozuv o'chirilsinmi?")) return;
    submit(() => api(`/api/transactions/${editingId}/`, "DELETE"));
  });

  $("amount").addEventListener("input", updatePreview);
  $("add-button").addEventListener("click", () => $("choose").showModal());

  document.querySelectorAll("[data-add]").forEach((button) => {
    button.addEventListener("click", () => {
      $("choose").close();
      openEditor(button.dataset.add);
    });
  });
  document.querySelectorAll("[data-close]").forEach((button) => {
    button.addEventListener("click", () => button.closest("dialog").close());
  });

  function changeMonth(step) {
    month = new Date(month.getFullYear(), month.getMonth() + step, 1);
    load();
  }
  $("prev-month").addEventListener("click", () => changeMonth(-1));
  $("next-month").addEventListener("click", () => changeMonth(1));

  $("more").addEventListener("click", async () => {
    const current = latestLoad;
    $("more").disabled = true;
    try {
      const page = await api(nextPage);
      if (current === latestLoad) showPage(page);
    } finally {
      $("more").disabled = false;
    }
  });

  load();
})();
