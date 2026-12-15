const IMAGE_VERSION = '?v=2';

export const PHOTO_BANK = {
  alooParatha: `/images/aloo-paratha.jpg${IMAGE_VERSION}`,
  bhelPuri: `/images/bhel-puri.jpg${IMAGE_VERSION}`,
  boiledEgg: `/images/boiled-egg.jpg${IMAGE_VERSION}`,
  toast: `/images/bread-butter-toast.jpg${IMAGE_VERSION}`,
  buttermilk: `/images/buttermilk.jpg${IMAGE_VERSION}`,
  chapati: `/images/chapati-with-sabzi.jpg${IMAGE_VERSION}`,
  chickenBiryani: `/images/chicken-biryani.jpg${IMAGE_VERSION}`,
  chickenBurger: `/images/chicken-burger.jpg${IMAGE_VERSION}`,
  chickenPuff: `/images/chicken-puff.jpg${IMAGE_VERSION}`,
  choleBhature: `/images/chole-bhature.jpg${IMAGE_VERSION}`,
  choleRice: `/images/chole-rice.jpg${IMAGE_VERSION}`,
  coffee: `/images/coffee.jpg${IMAGE_VERSION}`,
  coldCoffee: `/images/cold-coffee.jpg${IMAGE_VERSION}`,
  cornflakes: `/images/cornflakes.jpg${IMAGE_VERSION}`,
  curdRice: `/images/curd-rice.jpg${IMAGE_VERSION}`,
  dalMakhani: `/images/dal-makhani.jpg${IMAGE_VERSION}`,
  eggCurry: `/images/egg-curry.jpg${IMAGE_VERSION}`,
  filterCoffee: `/images/filter-coffee.jpg${IMAGE_VERSION}`,
  fishCurry: `/images/fish-curry.jpg${IMAGE_VERSION}`,
  fries: `/images/french-fries.jpg${IMAGE_VERSION}`,
  limeSoda: `/images/fresh-lime-soda.jpg${IMAGE_VERSION}`,
  fruitJuice: `/images/fruit-juice.jpg${IMAGE_VERSION}`,
  grilledSandwich: `/images/grilled-sandwich.jpg${IMAGE_VERSION}`,
  idli: `/images/idli.jpg${IMAGE_VERSION}`,
  lemonRice: `/images/lemon-rice.jpg${IMAGE_VERSION}`,
  maggi: `/images/maggi-noodles.jpg${IMAGE_VERSION}`,
  mangoLassi: `/images/mango-lassi.jpg${IMAGE_VERSION}`,
  chai: `/images/masala-chai.jpg${IMAGE_VERSION}`,
  masalaDosa: `/images/masala-dosa.jpg${IMAGE_VERSION}`,
  masalaVada: `/images/masala-vada.jpg${IMAGE_VERSION}`,
  meduVada: `/images/medu-vada.jpg${IMAGE_VERSION}`,
  milkshake: `/images/milkshake.jpg${IMAGE_VERSION}`,
  nonVegThali: `/images/non-veg-thali.jpg${IMAGE_VERSION}`,
  omelette: `/images/omelette.jpg${IMAGE_VERSION}`,
  pakora: `/images/onion-pakora.jpg${IMAGE_VERSION}`,
  water: `/images/packaged-water.jpg${IMAGE_VERSION}`,
  paneer: `/images/paneer-butter-masala.jpg${IMAGE_VERSION}`,
  paniPuri: `/images/pani-puri.jpg${IMAGE_VERSION}`,
  pizza: `/images/pizza-slice.jpg${IMAGE_VERSION}`,
  plainDosa: `/images/plain-dosa.jpg${IMAGE_VERSION}`,
  poha: `/images/poha.jpg${IMAGE_VERSION}`,
  pongal: `/images/pongal.jpg${IMAGE_VERSION}`,
  puriBhaji: `/images/puri-bhaji.jpg${IMAGE_VERSION}`,
  rajma: `/images/rajma-chawal.jpg${IMAGE_VERSION}`,
  riceAndDal: `/images/rice-and-dal.jpg${IMAGE_VERSION}`,
  sambarRice: `/images/sambar-rice.jpg${IMAGE_VERSION}`,
  samosa: `/images/samosa.jpg${IMAGE_VERSION}`,
  softDrink: `/images/soft-drink.jpg${IMAGE_VERSION}`,
  springRoll: `/images/spring-roll.jpg${IMAGE_VERSION}`,
  tea: `/images/tea.jpg${IMAGE_VERSION}`,
  upma: `/images/upma.jpg${IMAGE_VERSION}`,
  uttapam: `/images/uttapam.jpg${IMAGE_VERSION}`,
  vadaPav: `/images/vada-pav.jpg${IMAGE_VERSION}`,
  vegBiryani: `/images/veg-biryani.jpg${IMAGE_VERSION}`,
  vegBurger: `/images/veg-burger.jpg${IMAGE_VERSION}`,
  friedRice: `/images/veg-fried-rice.jpg${IMAGE_VERSION}`,
  noodles: `/images/veg-noodles.jpg${IMAGE_VERSION}`,
  vegPuff: `/images/veg-puff.jpg${IMAGE_VERSION}`,
  vegPulao: `/images/veg-pulao.jpg${IMAGE_VERSION}`,
  vegSandwich: `/images/veg-sandwich.jpg${IMAGE_VERSION}`,
  vegThali: `/images/veg-thali.jpg${IMAGE_VERSION}`,
  cutlet: `/images/vegetable-cutlet.jpg${IMAGE_VERSION}`,
};

export function getFallbackSVG(name, category) {
  const palettes = {
    breakfast: ['#FFF7ED', '#EA580C', '🍳'],
    lunch: ['#ECFDF5', '#16A34A', '🍛'],
    snacks: ['#FEF2F2', '#DC2626', '🥪'],
    beverages: ['#EFF6FF', '#2563EB', '🥤'],
  };
  const [bg, accent, emoji] = palettes[category] || palettes.breakfast;
  const safeName = (name || 'Dish').replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300">
    <rect width="400" height="300" fill="${bg}"/>
    <circle cx="200" cy="130" r="64" fill="${accent}" fill-opacity="0.12"/>
    <text x="200" y="148" font-size="60" text-anchor="middle">${emoji}</text>
    <text x="200" y="232" font-family="sans-serif" font-weight="700" font-size="18" fill="#1C1917" text-anchor="middle">${safeName}</text>
  </svg>`;
  return 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg);
}

export const INITIAL_MENU_ITEMS = [
  { id: 'F008', name: 'Aloo Paratha', sub: 'Breakfast', category: 'breakfast', price: 42, veg: true, inStock: true, img: PHOTO_BANK.alooParatha },
  { id: 'F038', name: 'Bhel Puri', sub: 'Chaat', category: 'snacks', price: 32, veg: true, inStock: true, img: PHOTO_BANK.bhelPuri },
  { id: 'F011', name: 'Boiled Egg', sub: 'Breakfast', category: 'breakfast', price: 16, veg: false, inStock: true, img: PHOTO_BANK.boiledEgg },
  { id: 'F009', name: 'Bread Butter Toast', sub: 'Breakfast', category: 'breakfast', price: 21, veg: true, inStock: true, img: PHOTO_BANK.toast },
  { id: 'F057', name: 'Buttermilk', sub: 'Beverage', category: 'beverages', price: 21, veg: true, inStock: true, img: PHOTO_BANK.buttermilk },
  { id: 'F027', name: 'Chapati with Sabzi', sub: 'Main Course', category: 'lunch', price: 53, veg: true, inStock: true, img: PHOTO_BANK.chapati },
  { id: 'F024', name: 'Chicken Biryani', sub: 'Biryani', category: 'lunch', price: 159, veg: false, inStock: true, img: PHOTO_BANK.chickenBiryani },
  { id: 'F044', name: 'Chicken Burger', sub: 'Fast Food', category: 'snacks', price: 101, veg: false, inStock: true, img: PHOTO_BANK.chickenBurger },
  { id: 'F041', name: 'Chicken Puff', sub: 'Bakery', category: 'snacks', price: 37, veg: false, inStock: true, img: PHOTO_BANK.chickenPuff },
  { id: 'F016', name: 'Chole Bhature', sub: 'Breakfast', category: 'breakfast', price: 64, veg: true, inStock: true, img: PHOTO_BANK.choleBhature },
  { id: 'F030', name: 'Chole Rice', sub: 'Rice', category: 'lunch', price: 64, veg: true, inStock: true, img: PHOTO_BANK.choleRice },
  { id: 'F052', name: 'Coffee', sub: 'Beverage', category: 'beverages', price: 21, veg: true, inStock: true, img: PHOTO_BANK.coffee },
  { id: 'F054', name: 'Cold Coffee', sub: 'Beverage', category: 'beverages', price: 64, veg: true, inStock: true, img: PHOTO_BANK.coldCoffee },
  { id: 'F015', name: 'Cornflakes with Milk', sub: 'Breakfast', category: 'breakfast', price: 32, veg: true, inStock: true, img: PHOTO_BANK.cornflakes },
  { id: 'F021', name: 'Curd Rice', sub: 'Rice', category: 'lunch', price: 48, veg: true, inStock: true, img: PHOTO_BANK.curdRice },
  { id: 'F032', name: 'Dal Makhani with Rice', sub: 'Main Course', category: 'lunch', price: 90, veg: true, inStock: true, img: PHOTO_BANK.dalMakhani },
  { id: 'F025', name: 'Egg Curry with Rice', sub: 'Main Course', category: 'lunch', price: 95, veg: false, inStock: true, img: PHOTO_BANK.eggCurry },
  { id: 'F053', name: 'Filter Coffee', sub: 'Beverage', category: 'beverages', price: 20, veg: true, inStock: true, img: PHOTO_BANK.filterCoffee },
  { id: 'F033', name: 'Fish Curry Rice', sub: 'Main Course', category: 'lunch', price: 148, veg: false, inStock: true, img: PHOTO_BANK.fishCurry },
  { id: 'F042', name: 'French Fries', sub: 'Fast Food', category: 'snacks', price: 64, veg: true, inStock: true, img: PHOTO_BANK.fries },
  { id: 'F056', name: 'Fresh Lime Soda', sub: 'Beverage', category: 'beverages', price: 32, veg: true, inStock: true, img: PHOTO_BANK.limeSoda },
  { id: 'F061', name: 'Fruit Juice', sub: 'Beverage', category: 'beverages', price: 42, veg: true, inStock: true, img: PHOTO_BANK.fruitJuice },
  { id: 'F046', name: 'Grilled Sandwich', sub: 'Fast Food', category: 'snacks', price: 53, veg: true, inStock: true, img: PHOTO_BANK.grilledSandwich },
  { id: 'F001', name: 'Idli', sub: 'Breakfast', category: 'breakfast', price: 30, veg: true, inStock: true, img: PHOTO_BANK.idli },
  { id: 'F022', name: 'Lemon Rice', sub: 'Rice', category: 'lunch', price: 42, veg: true, inStock: true, img: PHOTO_BANK.lemonRice },
  { id: 'F047', name: 'Maggi Noodles', sub: 'Fast Food', category: 'snacks', price: 42, veg: true, inStock: true, img: PHOTO_BANK.maggi },
  { id: 'F058', name: 'Mango Lassi', sub: 'Beverage', category: 'beverages', price: 48, veg: true, inStock: true, img: PHOTO_BANK.mangoLassi },
  { id: 'F055', name: 'Masala Chai', sub: 'Beverage', category: 'beverages', price: 16, veg: true, inStock: true, img: PHOTO_BANK.chai },
  { id: 'F002', name: 'Masala Dosa', sub: 'Breakfast', category: 'breakfast', price: 50, veg: true, inStock: true, img: PHOTO_BANK.masalaDosa },
  { id: 'F039', name: 'Masala Vada', sub: 'Snack', category: 'snacks', price: 16, veg: true, inStock: true, img: PHOTO_BANK.masalaVada },
  { id: 'F006', name: 'Medu Vada', sub: 'Breakfast', category: 'breakfast', price: 21, veg: true, inStock: true, img: PHOTO_BANK.meduVada },
  { id: 'F062', name: 'Milkshake', sub: 'Beverage', category: 'beverages', price: 64, veg: true, inStock: true, img: PHOTO_BANK.milkshake },
  { id: 'F018', name: 'Non-Veg Thali', sub: 'Main Course', category: 'lunch', price: 138, veg: false, inStock: true, img: PHOTO_BANK.nonVegThali },
  { id: 'F010', name: 'Omelette', sub: 'Breakfast', category: 'breakfast', price: 37, veg: false, inStock: true, img: PHOTO_BANK.omelette },
  { id: 'F048', name: 'Onion Pakora', sub: 'Snack', category: 'snacks', price: 21, veg: true, inStock: true, img: PHOTO_BANK.pakora },
  { id: 'F060', name: 'Packaged Water', sub: 'Beverage', category: 'beverages', price: 16, veg: true, inStock: true, img: PHOTO_BANK.water },
  { id: 'F026', name: 'Paneer Butter Masala with Roti', sub: 'Main Course', category: 'lunch', price: 127, veg: true, inStock: true, img: PHOTO_BANK.paneer },
  { id: 'F037', name: 'Pani Puri', sub: 'Chaat', category: 'snacks', price: 32, veg: true, inStock: true, img: PHOTO_BANK.paniPuri },
  { id: 'F045', name: 'Pizza Slice', sub: 'Fast Food', category: 'snacks', price: 85, veg: true, inStock: true, img: PHOTO_BANK.pizza },
  { id: 'F003', name: 'Plain Dosa', sub: 'Breakfast', category: 'breakfast', price: 37, veg: true, inStock: true, img: PHOTO_BANK.plainDosa },
  { id: 'F004', name: 'Poha', sub: 'Breakfast', category: 'breakfast', price: 26, veg: true, inStock: true, img: PHOTO_BANK.poha },
  { id: 'F012', name: 'Pongal', sub: 'Breakfast', category: 'breakfast', price: 32, veg: true, inStock: true, img: PHOTO_BANK.pongal },
  { id: 'F007', name: 'Puri Bhaji', sub: 'Breakfast', category: 'breakfast', price: 42, veg: true, inStock: true, img: PHOTO_BANK.puriBhaji },
  { id: 'F020', name: 'Rajma Chawal', sub: 'Rice', category: 'lunch', price: 74, veg: true, inStock: true, img: PHOTO_BANK.rajma },
  { id: 'F019', name: 'Rice and Dal', sub: 'Rice', category: 'lunch', price: 53, veg: true, inStock: true, img: PHOTO_BANK.riceAndDal },
  { id: 'F031', name: 'Sambar Rice', sub: 'Rice', category: 'lunch', price: 48, veg: true, inStock: true, img: PHOTO_BANK.sambarRice },
  { id: 'F035', name: 'Samosa', sub: 'Snack', category: 'snacks', price: 16, veg: true, inStock: true, img: PHOTO_BANK.samosa },
  { id: 'F059', name: 'Soft Drink', sub: 'Beverage', category: 'beverages', price: 26, veg: true, inStock: true, img: PHOTO_BANK.softDrink },
  { id: 'F050', name: 'Spring Roll', sub: 'Snack', category: 'snacks', price: 48, veg: true, inStock: true, img: PHOTO_BANK.springRoll },
  { id: 'F051', name: 'Tea', sub: 'Beverage', category: 'beverages', price: 13, veg: true, inStock: true, img: PHOTO_BANK.tea },
  { id: 'F005', name: 'Upma', sub: 'Breakfast', category: 'breakfast', price: 26, veg: true, inStock: true, img: PHOTO_BANK.upma },
  { id: 'F013', name: 'Uttapam', sub: 'Breakfast', category: 'breakfast', price: 37, veg: true, inStock: true, img: PHOTO_BANK.uttapam },
  { id: 'F036', name: 'Vada Pav', sub: 'Snack', category: 'snacks', price: 21, veg: true, inStock: true, img: PHOTO_BANK.vadaPav },
  { id: 'F023', name: 'Veg Biryani', sub: 'Biryani', category: 'lunch', price: 95, veg: true, inStock: true, img: PHOTO_BANK.vegBiryani },
  { id: 'F043', name: 'Veg Burger', sub: 'Fast Food', category: 'snacks', price: 74, veg: true, inStock: true, img: PHOTO_BANK.vegBurger },
  { id: 'F028', name: 'Veg Fried Rice', sub: 'Rice', category: 'lunch', price: 74, veg: true, inStock: true, img: PHOTO_BANK.friedRice },
  { id: 'F029', name: 'Veg Noodles', sub: 'Noodles', category: 'lunch', price: 69, veg: true, inStock: true, img: PHOTO_BANK.noodles },
  { id: 'F040', name: 'Veg Puff', sub: 'Bakery', category: 'snacks', price: 21, veg: true, inStock: true, img: PHOTO_BANK.vegPuff },
  { id: 'F034', name: 'Veg Pulao', sub: 'Rice', category: 'lunch', price: 69, veg: true, inStock: true, img: PHOTO_BANK.vegPulao },
  { id: 'F014', name: 'Veg Sandwich', sub: 'Breakfast', category: 'breakfast', price: 37, veg: true, inStock: true, img: PHOTO_BANK.vegSandwich },
  { id: 'F017', name: 'Veg Thali', sub: 'Main Course', category: 'lunch', price: 85, veg: true, inStock: true, img: PHOTO_BANK.vegThali },
  { id: 'F049', name: 'Vegetable Cutlet', sub: 'Snack', category: 'snacks', price: 26, veg: true, inStock: true, img: PHOTO_BANK.cutlet },
];

export function refreshMenuImages(savedItems) {
  if (!Array.isArray(savedItems)) return INITIAL_MENU_ITEMS;

  const currentImages = new Map(
    INITIAL_MENU_ITEMS.map((item) => [item.id, item.img])
  );

  return savedItems.map((item) => {
    const currentImage = currentImages.get(item.id);
    return currentImage ? { ...item, img: currentImage } : item;
  });
}

export const STORAGE_KEYS = {
  MENU: 'campusbite_menu_v2',
  USERS: 'campusbite_users_v2',
  SESSION: 'campusbite_session_v2',
  ORDERS: 'campusbite_orders_v2',
  CART: 'campusbite_cart_v2',
};
