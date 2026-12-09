const products = [
  ['Moonminded', 'Calm, boundaries, and returning to yourself.'],
  ['Love Sees All', 'Affection with discernment.'],
  ['Held by Night', 'Rest without earning it first.'],
  ['Same Pond', 'For the person who understands you.'],
  ['Inner Oracle', 'Trusting your instinct.'],
  ['Little Wizard', 'Protected creative power.'],
  ['Exit the Ordinary', 'Escape and reinvention.'],
  ['Bottled Moon', 'Privacy and protected dreams.'],
  ['Beautiful Ending', 'Transformation after loss.'],
  ['Soft Power', 'Quiet authority.'],
  ['First Pond — Complete Set', 'All ten symbolic relics.']
];

function readCart() {
  try {
    const rows = JSON.parse(localStorage.getItem('wo') || '[]');
    if (!Array.isArray(rows)) return [];
    const cart = [];
    for (const row of rows) {
      if (!row || !Number.isInteger(row.i) || row.i < 0 || row.i >= products.length ||
          !Number.isSafeInteger(row.q) || row.q < 1) continue;
      const previous = cart.find(item => item.i === row.i);
      if (!previous) cart.push({ i: row.i, q: row.q });
      else if (Number.isSafeInteger(previous.q + row.q)) previous.q += row.q;
    }
    return cart;
  } catch {
    return [];
  }
}

let cartItems = readCart();

const grid = document.querySelector('#grid');
products.slice(0, 10).forEach(([name, description], i) => {
  const position = `${(i % 5) * 25}% ${i < 5 ? 0 : 100}%`;
  grid.insertAdjacentHTML('beforeend', `
    <article class="card">
      <div class="pic">
        <span class="n">RELIC ${String(i + 1).padStart(2, '0')}</span>
        <div class="sprite" style="background-position:${position}"></div>
      </div>
      <div class="body">
        <h3>${name}</h3><p>${description}</p><div class="price">$6</div>
        <button class="add" onclick="add(${i})">Add to pond</button>
      </div>
    </article>`);
});

function save() {
  try {
    localStorage.setItem('wo', JSON.stringify(cartItems));
  } catch {
    // Storage can be blocked or full; the cart still works in memory.
  }
  render();
}

function add(i) {
  const previous = cartItems.find(item => item.i === i);
  if (!previous) cartItems.push({ i, q: 1 });
  else if (previous.q < Number.MAX_SAFE_INTEGER) previous.q++;
  save();
  openCart();
}

function render() {
  const quantity = cartItems.reduce((sum, item) => sum + BigInt(item.q), 0n);
  const amount = cartItems.reduce((sum, item) => sum + BigInt(item.q) * (item.i === 10 ? 42n : 6n), 0n);
  document.querySelector('#count').textContent = String(quantity);
  document.querySelector('#total').textContent = '$' + amount;
  document.querySelector('#lines').innerHTML = cartItems.length ? cartItems.map(item => `
    <div class="line">
      <div><strong>${products[item.i][0]}</strong><br><small>${item.q} × $${item.i === 10 ? 42 : 6}</small></div>
      <button onclick="rm(${item.i})">Remove</button>
    </div>`).join('') : '<p>Your pond is empty.</p>';
}

function rm(i) {
  cartItems = cartItems.filter(item => item.i !== i);
  save();
}

const cart = document.querySelector('#cart');
const overlay = document.querySelector('#ov');
const modal = document.querySelector('#modal');

function openCart() {
  cart.classList.add('open');
  overlay.classList.remove('hide');
}

function closeCart() {
  cart.classList.remove('open');
  overlay.classList.add('hide');
}

function checkout() {
  if (!cartItems.length) return;
  closeCart();
  modal.classList.remove('hide');
  overlay.classList.remove('hide');
}

function done() {
  cartItems = [];
  save();
  modal.innerHTML = '<h2>Preview order complete.</h2><p>The customer journey works. Connect verified merchant payments to accept real orders.</p><button class="btn" onclick="location.reload()">Return to pond</button>';
}

document.querySelector('#open').addEventListener('click', openCart);
overlay.addEventListener('click', () => {
  closeCart();
  modal.classList.add('hide');
});
render();
