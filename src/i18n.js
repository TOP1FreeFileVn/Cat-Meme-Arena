/**
 * Lightweight, non-invasive EN/VI translation layer for Cat Meme Arena.
 *
 * Lives in its own module so index.html stays untouched in areas edited by
 * other sessions. Preserves exact original Vietnamese nodes in a WeakMap so
 * toggling EN <-> VI is lossless, and exports `t()` for upcoming game modes.
 */

const STORAGE_KEY = 'catarena_lang';

// Exact Vietnamese -> English UI dictionary
const VI_TO_EN = {
  // Page title & Lobby
  'Cat Meme Arena: tạo mèo của bạn': 'Cat Meme Arena: Build Your Cat',
  'Đăng nhập': 'Sign in',
  'Đấu': 'Fight',
  'Chơi ngay': 'Play Now',
  'Chọn mèo': 'Cats',
  'Làm mèo': 'Create',
  'Có mã thách đấu?': 'Have a challenge code?',
  'Bạn bị thách đấu!': 'You were challenged!',

  // Nav bar
  'Sảnh': 'Lobby',
  'Cửa hàng': 'Shop',
  'Online': 'Online',
  'chờ': 'wait',
  'được': 'live',
  'sửa': 'edit',

  // Make Cat screen
  'Chỉnh chiêu và dáng': 'Skills & Look',
  'Vào trận': 'Battle',
  'Ảnh mèo nhà bạn': 'Your Cat Photo',
  'Chọn ảnh có sẵn, game tự cắt nền': 'Pick a photo — auto background removal',
  'Chụp ngay': 'Take Photo',
  'Mở máy ảnh, chụp bé mèo': 'Open camera and snap your cat',
  'Tự vẽ': 'Draw Cat',
  'Không có ảnh? Vẽ mèo theo ý bạn': 'No photo? Draw your own cat',
  'Kéo thả hoặc dán ảnh vào đây cũng được.': 'You can also drag, drop, or paste an image here.',
  'Tiếp tục chỉnh': 'Continue Editing',

  // Draw screen
  'Quay lại': 'Back',
  'Vẽ mèo': 'Draw Cat',
  'Xong': 'Done',
  'Bút chì': 'Pencil',
  'Bút dạ': 'Marker',
  'Tô màu': 'Fill',
  'Tẩy': 'Eraser',
  'Hút màu': 'Picker',
  'Đối xứng': 'Mirror',
  'Khuôn': 'Guide',
  'Hoàn tác': 'Undo',
  'Làm lại': 'Redo',
  'Xoá hết': 'Clear',
  'Khuôn:': 'Guide:',
  'Mèo ngồi': 'Sitting',
  'Mặt mèo': 'Face',
  'Mèo nằm': 'Lying',
  'Xong, làm mèo này': 'Done — Use This Cat',

  // Cut screen
  'Cắt mèo khỏi nền': 'Cut Out Your Cat',
  'Chạm vào chỗ đang tối để giữ thêm. Chạm vào chỗ đang sáng để bỏ đi.': 'Tap dark areas to keep. Tap bright areas to erase.',
  'Cắt lại': 'Reset Cut',
  'Tải PNG': 'Save PNG',
  'Tiếp tục': 'Continue',

  // Workshop / Card
  'Mèo mới': 'New Cat',
  'Lực chiến': 'Power',
  'LỰC CHIẾN': 'POWER',
  'Sức mạnh': 'Power',
  'Dáng vẻ': 'Look',
  'Danh tính': 'Identity',
  'Chọn nhanh một kiểu': 'Quick Presets',
  'Chỉ số': 'Stats',
  'Máu': 'HP',
  'Sát thương': 'Attack',
  'Tốc độ': 'Speed',
  'Kéo một chỉ số thì hai chỉ số kia tự co lại để lực chiến giữ nguyên. Chọn chiêu thì chỉ số thấp đi; bỏ trống một ô thì chỉ số cao lên.':
    'Adjusting one stat rebalances the others to keep Power fair. Picking skills lowers raw stats; leaving a slot empty boosts stats.',
  'Viền sticker': 'Sticker Rim',
  'Hào quang': 'Aura',
  'Phụ kiện (tối đa 2)': 'Accessories (max 2)',
  'Phụ kiện': 'Accessories',
  'Tên': 'Name',
  'Câu gáy khi ra sân': 'Battle Taunt',
  'Ví dụ: Tới công chuyện!': 'e.g. Catch these paws!',
  'Ý tưởng của bạn về con mèo này': 'Your Cat Concept / Lore',
  'Mèo béo hay ngủ, cào rất đau…': 'Chonky sleepy cat with deadly claws...',

  // Move slots & 17 Skills
  'Tấn công': 'Attack',
  'Hộ thân': 'Defense',
  'Bỏ trống': 'Empty',
  'Cào': 'Claw',
  'Va chạm đau hơn 40%': 'Contact hits deal +40% damage',
  'Phi tiêu': 'Shuriken',
  '2,2 s ném một phi tiêu về chỗ đối thủ đang đứng': 'Every 2.2s, throw a shuriken toward the foe',
  'Húc': 'Dash',
  '3 s lao thẳng một lần, trúng thì đau hơn 65%': 'Every 3s, charge forward for +65% impact damage',
  'Gầm': 'Roar',
  '4 s gầm một lần, đối thủ ở gần bị hất văng': 'Every 4s, roar to damage and knock back nearby foes',
  'Ngủ hồi máu': 'Catnap',
  'Tự hồi 14 máu mỗi giây': 'Passively regenerate 14 HP per second',
  'Tàng hình': 'Ghost',
  '4,5 s một lần, không dính đòn trong 1,6 s': 'Every 4.5s, turn invisible and dodge all hits for 1.6s',
  'Độc': 'Poison',
  'Va chạm làm đối thủ mất máu dần 3 s': 'Contact hits poison the foe for 3s',
  'Khiên': 'Shield',
  'Giảm 30% sát thương nhận vào': 'Take 30% less damage from all hits',
  'Cuộn len': 'Yarn Ball',
  '3,5 s ném một cuộn len, nảy tường 3 lần': 'Every 3.5s, toss a yarn ball that bounces 3 times',
  'Vồ': 'Pounce',
  '4 s thu mình 0,5 s rồi vồ vào chỗ đối thủ vừa đứng; trúng thì choáng': 'Every 4s, crouch 0.5s then leap — stuns on hit',
  'Búi lông': 'Hairball',
  '4,5 s khạc búi lông, để lại vũng dính làm chậm': 'Every 4.5s, spit a hairball leaving a slow puddle',
  'Bẫy cá': 'Fish Mine',
  '4 s thả một con cá; đối thủ dẫm phải thì nổ': 'Every 4s, drop a fish mine that explodes on step',
  'Liên hoàn': 'Combo',
  'Cứ 3 lần va chạm thì lần thứ 3 đau gấp 2,2 và hất văng': 'Every 3rd bump deals 2.2x damage with knockback',
  'Gai': 'Thorns',
  'Đòn va chạm trúng mình thì dội lại 30%': 'Reflect 30% of contact damage back at attacker',
  'Chín mạng': 'Nine Lives',
  'Một lần mỗi trận: sắp gục thì sống lại với 30% máu': 'Once per fight, revive with 30% HP on fatal blow',
  'Nhanh nhẹn': 'Agile',
  '22% né hẳn một đòn': '22% chance to completely dodge any hit',
  'Liều mạng': 'Berserk',
  'Nội tại': 'Passive',
  'Mài vuốt': 'Sharpen',
  'Bật tường': 'Wall Shot',
  'Ép góc': 'Corner',
  'Lột xác': 'Molt',
  'Mỗi va chạm trúng: +6% sát thương, tối đa +60%. Bị choáng hoặc bị hất vào tường thì mất một nửa': 'Each contact hit: +6% damage, up to +60%. Lose half when stunned or thrown into a wall',
  'Nảy tường 3 lần liền mà chưa chạm ai: thu mình rồi lao thẳng tới, trúng thì đau gấp 2,2 và hất văng. Trượt thì đâm tường, choáng 0,6 s': 'Bounce off walls 3 times without touching anyone: crouch, then shoot straight at the rival for x2.2 and a knockback. Miss and you hit the wall, dazed 0.6 s',
  '2,2 s không dính đòn: va chạm kế hất rất mạnh, đối thủ đập tường mất 9% máu (tường gai: gấp đôi). Dính đòn lúc đã gồng xong thì tự bật lùi': '2.2 s without being hit: the next contact launches the rival; hitting a wall costs them 9% HP (spike wall: double). Get hit from range once charged and you are knocked back',
  'Một lần, khi dưới 50% máu: lột xác thành dạng nhỏ, nhanh hơn 25%, chiêu hồi nhanh hơn 25%, nhưng nhận thêm 20% sát thương': 'Once, below 50% HP: molt into a smaller form, 25% faster, moves recharge 25% faster, but take 20% more damage',
  'Dưới 45% máu: đánh đau hơn 45%, chạy nhanh hơn 20%': 'Below 45% HP: +45% attack and +20% speed',

  // Quick styles (chips display only — does not break ST.name logic)
  'Béo ú': 'Chonky',
  'Nhanh như ninja': 'Ninja Speed',
  'Ngủ cả ngày': 'Sleepy',
  'Hung dữ': 'Fierce',
  'Mèo ma': 'Ghost Cat',
  'To mồm': 'Loud Roar',
  'Húc như trâu': 'Bull Dash',
  'Hôi và độc': 'Toxic',

  // Look items
  'Trắng': 'White',
  'Vàng': 'Gold',
  'Đen': 'Ink',
  'Cầu vồng': 'Rainbow',
  'Không': 'None',
  'Lấp lánh': 'Sparkle',
  'Lửa': 'Fire',
  'Điện': 'Volt',
  'Ma': 'Phantom',
  'Tay mèo': 'Paws',
  'Tay trắng': 'White paws',
  'Tay vàng': 'Ginger paws',
  'Tay đen': 'Black paws',
  'Tay xám': 'Grey paws',
  'Găng len': 'Wool mittens',
  'Găng đấm bốc': 'Boxing gloves',
  'Vuốt khủng long': 'Dino claws',
  'Tay thần tài': 'Lucky paws',
  'Kính râm': 'Shades',
  'Nơ': 'Bow',
  'Băng ninja': 'Headband',
  'Sừng quỷ': 'Horns',
  'Vòng thánh': 'Halo',
  'Vương miện': 'Crown',
  'Đã có': 'Owned',
  'Đang đeo': 'Equipped',

  // Arena
  'Tiếng: bật': 'Sound: ON',
  'Tiếng: tắt': 'Sound: OFF',
  'Đấu lại': 'Rematch',
  'Màn chính': 'Lobby',
  'Đổi đối thủ': 'Switch Opponent',
  'Chiến thắng!': 'Victory!',
  'Thua rồi!': 'Defeat!',

  // Choose Cat / Mine
  'Chỉnh mèo': 'Edit Cat',
  'Thách bạn': 'Challenge',
  'Chép mã': 'Copy Code',
  'Tải thẻ': 'Save Card',
  'Mèo của bạn': 'Your Cats',
  'Mèo có sẵn': 'Featured Cats',
  'Chọn một con mèo bên dưới, hoặc làm mèo của riêng bạn.': 'Pick a cat below, or create your own.',
  'Bấm Chỉnh mèo để đổi chiêu, chỉ số hay dáng vẻ.': 'Tap Edit Cat to customize skills, stats, or look.',
  'Không chiêu: dồn hết sức vào chỉ số.': 'No skills: all power goes into raw stats.',

  // Online
  'Đấu online': 'Online Arena',
  'Đấu với mèo đã được duyệt của người chơi khác. Họ thấy ảnh, tên, câu gáy và dáng vẻ con mèo của bạn.':
    'Battle approved cats from other players. Others will see your cat photo, name, taunt, and look.',
  'Gửi duyệt': 'Submit for Review',
  'Đấu online ngay': 'Fight Online',
  'Đang chờ duyệt': 'Pending Review',

  // Shop
  'Thắng trận được 20 xu, thua được 5 xu.': 'Win a fight: +20 coins · Lose: +5 coins.',
  'Thắng trận +12 xu, thua +5 xu (tối đa 80 xu/ngày).': 'Win +12 coins · Lose +5 coins (max 80/day).',
  'Mua xu': 'Get Coins',
  'Mã quà tặng (Gift Code)': 'Gift Code',
  'Nhập mã từ kênh Shorts (vd: CATARENA)': 'Enter code from Shorts (e.g. CATARENA)',
  'Nhận': 'Redeem',
  'Quà ngày': 'Daily',

  // Account modal
  'Tài khoản': 'Account',
  'Đăng xuất': 'Sign out',
  'Lưu ngay': 'Save Now',
  'Xoá tài khoản': 'Delete Account',
  'hoặc dùng email': 'or with email',
  'Tên hiển thị': 'Display name',
  'Mật khẩu (ít nhất 8 ký tự)': 'Password (min 8 chars)',
  'Chưa có tài khoản? Đăng ký': 'No account? Sign up',
  'Đã có tài khoản? Đăng nhập': 'Have an account? Sign in',
  'Lưu mèo, xu và đồ đã mua vào tài khoản, chơi tiếp trên máy khác.':
    'Save your cat, coins, and items to play across devices.',
  'chính sách quyền riêng tư': 'Privacy Policy',
  'Chính sách quyền riêng tư': 'Privacy Policy',

  // Future Game Modes (M1–M6)
  'Sàn kèo tự do': 'Sandbox X vs Y',
  'Kèo tự do': 'Sandbox',
  'Kèo tự do (X vs Y)': 'Sandbox (X vs Y)',
  'Sàn kèo tự do (X vs Y)': 'Sandbox (X vs Y)',
  'Chép link': 'Copy Link',
  'Bên trái': 'Left',
  'Bên phải': 'Right',
  'Đổi bên': 'Swap',
  'Ngẫu nhiên': 'Random',
  'Đấu ngay': 'Fight Now',
  'Chọn mã': 'Use Code',
  'Đã chép link kèo!': 'Matchup link copied!',
  'Chọn đấu sĩ cho bên trái': 'Pick Left Fighter',
  'Chọn đấu sĩ cho bên phải': 'Pick Right Fighter',
  'Hành trình mèo': 'Cat Odyssey',
  'Bỏ cuộc': 'Abandon',
  'Luyện ngục': 'Purgatory',
  'Hợp thể': 'Fusion',
  'Sổ tay': 'Codex',
  'Đấu 10 trận': 'Sim 10 Fights',
  'Đổi thẻ': 'Reroll',
};

// Dynamic pattern rules (applied when exact match isn't found)
const PATTERNS = [
  [/^(\d+)\s*xu$/i, '$1 coins'],
  [/^🔒\s*(\d+)\s*xu$/i, '🔒 $1'],
  [/^Tốc độ ×(\d+)$/i, 'Speed ×$1'],
  [/^Lực chiến\s*(\d+)$/i, 'Power $1'],
  [/^LC\s*(\d+)$/i, 'PWR $1'],
  [/^Máu\s+(\d+)\s*\/\s*(\d+)$/i, 'HP $1 / $2'],
  [/^Máu\s+(\d+)$/i, 'HP $1'],
  [/^Tiếp tục chỉnh\s+(.+)$/i, 'Continue editing $1'],
  [/^Xin chào\s+(.+)!$/i, 'Welcome, $1!'],
  [/^(.+)\s+thắng!$/i, '$1 wins!'],
  [/^(.+)\s+hạ\s+(.+),\s*còn\s*(\d+)\s*máu\s*sau\s*([\d.,]+)\s*(?:giây|s)\.?$/i, '$1 beat $2 with $3 HP left ($4s).'],
  [/^Hết giờ\.\s*(.+)\s+còn nhiều máu hơn\s+(.+)\.?$/i, 'Time up. $1 has more HP than $2.'],
  [/^Mô phỏng\s+(\d+)\s+trận\s*\(đổi bên công bằng\)\s*·\s*Trung bình\s+([\d.,]+)\s*giây\/trận$/i, 'Simulated $1 fights (alternating sides) · Avg $2s'],
  [/^Có\s*(\d+)\s*mèo đã duyệt đang chờ đấu\.?$/i, '$1 approved cats ready in the arena.'],
  [/^\+(\d+)\s*xu$/i, '+$1 coins'],
];

const origText = new WeakMap();
const lastTranslated = new WeakMap();
const origAttr = new WeakMap();

let currentLang = 'vi';
let observer = null;
let rafPending = false;
let toggleBtn = null;

export function detectDefaultLang() {
  const q = new URLSearchParams(location.search).get('lang');
  if (q === 'en' || q === 'vi') return q;
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === 'en' || saved === 'vi') return saved;
  } catch (e) {}
  // Keep localhost/127.0.0.1 Vietnamese by default so local dev & smoke_test.py stay untouched.
  const host = location.hostname;
  if (host === '127.0.0.1' || host === 'localhost' || !host) return 'vi';
  const nav = (navigator.language || 'en').toLowerCase();
  return nav.startsWith('vi') ? 'vi' : 'en';
}

export function getLang() {
  return currentLang;
}

export function t(viStr) {
  if (currentLang === 'vi' || typeof viStr !== 'string') return viStr;
  const trimmed = viStr.trim();
  if (!trimmed) return viStr;
  let translated = VI_TO_EN[trimmed];
  if (!translated) {
    for (const [re, rep] of PATTERNS) {
      if (re.test(trimmed)) {
        translated = trimmed.replace(re, rep);
        break;
      }
    }
  }
  if (!translated) return viStr;
  // Preserve leading/trailing whitespace
  const lead = viStr.match(/^\s*/)[0];
  const trail = viStr.match(/\s*$/)[0];
  return lead + translated + trail;
}

function translateNode(node) {
  if (node.nodeType === Node.TEXT_NODE) {
    const parent = node.parentElement;
    if (!parent) return;
    const tag = parent.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE' || parent.id === 'langbtn') return;
    if (!origText.has(node) || (lastTranslated.has(node) && node.nodeValue !== lastTranslated.get(node))) {
      origText.set(node, node.nodeValue);
    }
    const base = origText.get(node);
    const next = currentLang === 'en' ? t(base) : base;
    lastTranslated.set(node, next);
    if (node.nodeValue !== next) node.nodeValue = next;
    return;
  }
  if (node.nodeType === Node.ELEMENT_NODE) {
    if (node.id === 'langbtn') return;
    for (const attr of ['placeholder', 'title', 'aria-label']) {
      if (node.hasAttribute(attr)) {
        let map = origAttr.get(node);
        if (!map) {
          map = {};
          origAttr.set(node, map);
        }
        if (!(attr in map)) map[attr] = node.getAttribute(attr);
        const base = map[attr];
        const next = currentLang === 'en' ? t(base) : base;
        if (node.getAttribute(attr) !== next) node.setAttribute(attr, next);
      }
    }
    for (let c = node.firstChild; c; c = c.nextSibling) translateNode(c);
  }
}

export function applyI18n(root = document.body) {
  document.documentElement.lang = currentLang;
  const titleBase = 'Cat Meme Arena: tạo mèo của bạn';
  document.title = currentLang === 'en' ? t(titleBase) : titleBase;
  if (root) translateNode(root);
  if (toggleBtn) toggleBtn.textContent = currentLang === 'en' ? 'VI' : 'EN';
}

function scheduleRefresh() {
  if (rafPending) return;
  rafPending = true;
  requestAnimationFrame(() => {
    rafPending = false;
    if (currentLang === 'en') applyI18n(document.querySelector('.app') || document.body);
  });
}

function ensureToggleButton() {
  const top = document.querySelector('.lobbytop');
  if (!top || document.getElementById('langbtn')) return;
  const btn = document.createElement('button');
  btn.id = 'langbtn';
  btn.className = 'btn';
  btn.type = 'button';
  btn.style.cssText = 'padding:6px 10px;font-size:12px;min-width:42px';
  btn.title = 'Switch language (EN / VI)';
  btn.textContent = currentLang === 'en' ? 'VI' : 'EN';
  btn.onclick = () => setLang(currentLang === 'en' ? 'vi' : 'en');
  const coins = document.getElementById('coins2');
  top.insertBefore(btn, coins || null);
  toggleBtn = btn;
}

export function setLang(lang, persist = true) {
  if (lang !== 'en' && lang !== 'vi') return false;
  currentLang = lang;
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (e) {}
  }
  applyI18n(document.querySelector('.app') || document.body);
  return currentLang;
}

export function initI18n() {
  currentLang = detectDefaultLang();
  ensureToggleButton();
  if (!observer) {
    const app = document.querySelector('.app') || document.body;
    observer = new MutationObserver(() => {
      if (currentLang === 'en') scheduleRefresh();
    });
    observer.observe(app, { childList: true, subtree: true, characterData: true });
  }
  if (currentLang === 'en') applyI18n(document.querySelector('.app') || document.body);
  return currentLang;
}
