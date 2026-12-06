const DRINK_META = {
  espresso: { code: "A1", icon: "☕", note: "Rich, bold single shot" },
  latte: { code: "A2", icon: "🥛", note: "Smooth espresso & milk" },
  cappuccino: { code: "A3", icon: "🤎", note: "Balanced espresso & foam" },
};

const RESOURCE_MAX = { water: 1000, milk: 1000, coffee: 500 };
const RESOURCE_UNIT = { water: "ml", milk: "ml", coffee: "g" };

let menuData = {};
let resourcesData = {};
let selectedDrink = null;
let selectedSugar = "No Sugar";
let isMachineOn = true;
let isBrewing = false;

// DOM Elements
const machineGrid = document.getElementById("machineGrid");
const oledStatus = document.getElementById("oledStatus");
const oledMessage = document.getElementById("oledMessage");
const creditValue = document.getElementById("creditValue");
const drinkGrid = document.getElementById("drinkGrid");
const paymentTitle = document.getElementById("paymentTitle");
const moneyInput = document.getElementById("moneyInput");
const paymentHint = document.getElementById("paymentHint");
const vendBtn = document.getElementById("vendBtn");
const returnBtn = document.getElementById("returnBtn");
const refillBtn = document.getElementById("refillBtn");
const powerBtn = document.getElementById("powerBtn");
const resetBtn = document.getElementById("resetBtn");

const brewStage = document.getElementById("brewStage");
const cupTag = document.getElementById("cupTag");
const changeTray = document.getElementById("changeTray");
const takeCupBtn = document.getElementById("takeCupBtn");

const moneyEarned = document.getElementById("moneyEarned");
const drinksCount = document.getElementById("drinksCount");
const resourceBars = document.getElementById("resourceBars");
const ordersList = document.getElementById("ordersList");

function setOled(status, msg) {
  oledStatus.textContent = `STATUS // ${status}`;
  if (msg !== undefined) {
    oledMessage.textContent = msg;
  }
}

function getCredit() {
  return Math.max(0, parseFloat(moneyInput.value) || 0);
}

function updateCreditDisplay() {
  const credit = getCredit();
  creditValue.textContent = `$${credit.toFixed(2)}`;

  const drink = selectedDrink ? menuData[selectedDrink] : null;
  if (!drink) {
    paymentHint.textContent = "Select a drink (A1–A3) to begin.";
    vendBtn.disabled = true;
    return;
  }
  vendBtn.disabled = isBrewing;
  const diff = credit - drink.cost;
  if (credit === 0) {
    paymentHint.textContent = `Insert $${drink.cost.toFixed(2)} to brew ${selectedDrink}.`;
  } else if (diff < 0) {
    paymentHint.textContent = `Need $${Math.abs(diff).toFixed(2)} more.`;
  } else if (diff === 0) {
    paymentHint.textContent = "Exact amount ready!";
  } else {
    paymentHint.textContent = `Change to return: $${diff.toFixed(2)}`;
  }
}

function renderMenu() {
  drinkGrid.innerHTML = "";
  const sortedMenu = Object.entries(menuData).sort(([a], [b]) => {
    const codeA = DRINK_META[a]?.code || "ZZ";
    const codeB = DRINK_META[b]?.code || "ZZ";
    return codeA.localeCompare(codeB);
  });
  for (const [name, info] of sortedMenu) {
    const meta = DRINK_META[name] || { code: "A?", icon: "☕", note: "" };
    const missing = Object.entries(info.ingredients)
      .filter(([item, amt]) => (resourcesData[item] || 0) < amt)
      .map(([item]) => item);

    const card = document.createElement("div");
    card.className = `drink-card ${selectedDrink === name ? "is-selected" : ""}`;
    const ingStr = Object.entries(info.ingredients)
      .map(([k, v]) => `${k}: ${v}${RESOURCE_UNIT[k]}`)
      .join(" | ");

    card.innerHTML = `
      <div>
        <span class="vending-code">${meta.code}</span>
        <h3 class="drink-name">${meta.icon} ${name}</h3>
        <div class="drink-meta"><strong>$${info.cost.toFixed(2)}</strong> · ${meta.note}</div>
        <div class="drink-ing">${ingStr}</div>
      </div>
      <button
        type="button"
        class="pill-btn ${selectedDrink === name ? "btn-primary" : "btn-soft"}"
        ${missing.length ? "disabled" : ""}
      >
        ${missing.length ? `Out of ${missing.join(", ")}` : selectedDrink === name ? "Selected ✓" : `Pick ${meta.code}`}
      </button>
    `;

    card.querySelector("button").addEventListener("click", () => {
      if (isBrewing) return;
      selectedDrink = name;
      paymentTitle.textContent = `2. Coin & Cash Slot — ${name.charAt(0).toUpperCase() + name.slice(1)} ($${info.cost.toFixed(2)})`;
      setOled(
        `CODE ${meta.code} // ${name.toUpperCase()}`,
        `Price: $${info.cost.toFixed(2)}. Drop coins below!`,
      );
      renderMenu();
      updateCreditDisplay();
    });

    drinkGrid.appendChild(card);
  }
}

function renderResources() {
  moneyEarned.textContent = `$${(resourcesData.money || 0).toFixed(2)}`;
  resourceBars.innerHTML = "";

  for (const item of ["water", "milk", "coffee"]) {
    const current = resourcesData[item] || 0;
    const max = RESOURCE_MAX[item];
    const pct = Math.max(0, Math.min(100, (current / max) * 100));

    const row = document.createElement("div");
    row.innerHTML = `
      <div class="res-meta">
        <span><strong>${item.charAt(0).toUpperCase() + item.slice(1)}</strong></span>
        <span>${current}${RESOURCE_UNIT[item]} / ${max}${RESOURCE_UNIT[item]}</span>
      </div>
      <div class="res-track">
        <div class="res-fill" style="width: ${pct}%"></div>
      </div>
    `;
    resourceBars.appendChild(row);
  }
}

function renderOrders(orders) {
  drinksCount.textContent = orders.length;
  ordersList.innerHTML = "";
  if (!orders.length) {
    ordersList.innerHTML = "<li>No drinks vended yet.</li>";
    return;
  }
  orders.slice(0, 10).forEach((order) => {
    const li = document.createElement("li");
    const changeStr =
      order.change > 0 ? ` · change $${order.change.toFixed(2)}` : "";
    li.textContent = `${order.drink} (${order.sugar}) — $${order.cost.toFixed(2)}${changeStr}`;
    ordersList.appendChild(li);
  });
}

function applyPowerUI() {
  machineGrid.classList.toggle("is-off", !isMachineOn);
  powerBtn.classList.toggle("is-on", isMachineOn);
  powerBtn.textContent = isMachineOn ? "🟢 ON" : "🔴 OFF";
}

async function loadState() {
  const res = await fetch("/api/state");
  const data = await res.json();
  menuData = data.menu;
  resourcesData = data.resources;
  isMachineOn = data.machine_on;

  applyPowerUI();
  renderMenu();
  renderResources();
  renderOrders(data.orders);
  updateCreditDisplay();
}

// Sugar pills
document.querySelectorAll("#sugarPills .btn-chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document
      .querySelectorAll("#sugarPills .btn-chip")
      .forEach((b) => b.classList.remove("is-active"));
    btn.classList.add("is-active");
    selectedSugar = btn.dataset.sugar;
  });
});

// Coin buttons
document.querySelectorAll(".btn-coin").forEach((btn) => {
  btn.addEventListener("click", () => {
    const next = getCredit() + parseFloat(btn.dataset.add);
    moneyInput.value = next.toFixed(2);
    updateCreditDisplay();
  });
});

moneyInput.addEventListener("input", updateCreditDisplay);

returnBtn.addEventListener("click", () => {
  const credit = getCredit();
  if (credit > 0) {
    setOled("COINS RETURNED", `Returned $${credit.toFixed(2)} to coin tray.`);
  }
  moneyInput.value = "0.00";
  updateCreditDisplay();
});

// Vend Coffee
vendBtn.addEventListener("click", async () => {
  if (!isMachineOn || isBrewing) return;
  if (!selectedDrink) {
    setOled("SELECT DRINK", "Please pick a beverage (A1–A3) first!");
    return;
  }
  isBrewing = true;
  vendBtn.disabled = true;
  changeTray.hidden = true;
  takeCupBtn.hidden = true;

  brewStage.classList.remove("is-ready");
  brewStage.classList.add("is-brewing");
  cupTag.textContent = "";
  setOled(
    "BREWING...",
    `Preparing your ${selectedDrink} (${selectedSugar})...`,
  );

  const res = await fetch("/api/vend", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      drink: selectedDrink,
      money: getCredit(),
      sugar: selectedSugar,
    }),
  });
  const data = await res.json();

  if (!res.ok || !data.ok) {
    brewStage.classList.remove("is-brewing");
    setOled("CHECK INPUT", data.message || "Could not vend drink.");
    isBrewing = false;
    vendBtn.disabled = false;
    if (data.resources) {
      resourcesData = data.resources;
      renderMenu();
      renderResources();
    }
    return;
  }

  setTimeout(() => {
    brewStage.classList.remove("is-brewing");
    brewStage.classList.add("is-ready");
    cupTag.textContent = selectedDrink;

    resourcesData = data.resources;
    moneyInput.value = "0.00";
    updateCreditDisplay();
    renderMenu();
    renderResources();
    renderOrders(data.orders);
    setOled("VEND COMPLETE", data.message);

    if (data.change > 0) {
      changeTray.innerHTML = `🪙 Change Tray: <strong>$${data.change.toFixed(2)}</strong> ready to collect!`;
      changeTray.hidden = false;
    }
    takeCupBtn.hidden = false;
    isBrewing = false;
    vendBtn.disabled = false;
  }, 1100);
});

takeCupBtn.addEventListener("click", () => {
  brewStage.classList.remove("is-ready");
  cupTag.textContent = "";
  changeTray.hidden = true;
  takeCupBtn.hidden = true;
  setOled("READY", "Pick a drink code (A1–A3), insert coins, and vend!");
});

refillBtn.addEventListener("click", async () => {
  const res = await fetch("/api/refill", { method: "POST" });
  const data = await res.json();
  resourcesData = data.resources;
  renderMenu();
  renderResources();
  setOled("REFILLED", data.message);
});

powerBtn.addEventListener("click", async () => {
  const res = await fetch("/api/power", { method: "POST" });
  const data = await res.json();
  isMachineOn = data.machine_on;
  applyPowerUI();
  setOled(isMachineOn ? "READY" : "POWER OFF", data.message);
});

resetBtn.addEventListener("click", async () => {
  const res = await fetch("/api/reset", { method: "POST" });
  const data = await res.json();
  resourcesData = data.resources;
  isMachineOn = data.machine_on;
  selectedDrink = null;
  paymentTitle.textContent = "2. Coin & Cash Slot";
  moneyInput.value = "0.00";
  brewStage.classList.remove("is-ready", "is-brewing");
  cupTag.textContent = "";
  changeTray.hidden = true;
  takeCupBtn.hidden = true;
  applyPowerUI();
  renderMenu();
  renderResources();
  renderOrders(data.orders);
  updateCreditDisplay();
  setOled("READY", data.message);
});

// Tabs
document.querySelectorAll(".btn-tab").forEach((tabBtn) => {
  tabBtn.addEventListener("click", () => {
    document
      .querySelectorAll(".btn-tab")
      .forEach((b) => b.classList.remove("is-active"));
    tabBtn.classList.add("is-active");
    document.querySelectorAll(".tab-panel").forEach((p) => (p.hidden = true));
    document.getElementById(tabBtn.dataset.tab).hidden = false;
  });
});

loadState();
