// Ask before deleting a record
document.querySelectorAll("form[data-confirm]").forEach(form => {
  form.addEventListener("submit", event => {
    if (!confirm(form.dataset.confirm)) {
      event.preventDefault();
    }
  });
});

// Work out the new balances for a new record
function newBalances(type, amount, charge, wallet, cash, chargeInCash) {
  const fee = chargeInCash ? charge : 0;
  if (type === "Cash-in" || type === "Load") return [wallet - amount, cash + amount + fee];
  if (type === "Cash-out") return [wallet + amount, cash - amount + fee];
  return [wallet, cash];
}

const entry = document.querySelector("form[data-wallet]");
if (entry) {
  const field = name => entry.elements[name];
  const update = () => {
    const type = field("Transaction_type").value;
    const adjusting = type === "Adjustment";
    ["Phone", "Name", "Amount", "Charge"].forEach(name => {
      field(name).required = !adjusting;
      field(name).closest("label").hidden = adjusting;
    });
    const [wallet, cash] = newBalances(type, Number(field("Amount").value),
      Number(field("Charge").value), Number(entry.dataset.wallet),
      Number(entry.dataset.cash), document.getElementById("chargeCash").checked);
    field("Wallet").value = wallet;
    field("Cash").value = cash;
  };
  [field("Transaction_type"), field("Amount"), field("Charge"), document.getElementById("chargeCash")]
    .forEach(input => input.addEventListener("input", update));
  update();
}
