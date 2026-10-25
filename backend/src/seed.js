const { run, get, all, init, db } = require('./db');
const bcrypt = require('bcryptjs');

const hash = bcrypt.hashSync('password123', 10);
const TODAY = () => new Date().toISOString().slice(0, 10);
const YESTERDAY = () => new Date(Date.now() - 86400000).toISOString().slice(0, 10);

async function seed() {
  await init();

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 1. Groq API Keys (vision, reasoning, advice)
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('1. Seeding API keys...');
  const keys = [
    { table: 'vision_apis',   key: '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', model: 'llama-3.2-11b-vision-preview' },
    { table: 'vision_apis',   key: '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', model: 'llama-3.2-11b-vision-preview' },
    { table: 'vision_apis',   key: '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', model: 'llama-3.2-11b-vision-preview' },
    { table: 'vision_apis',   key: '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', model: 'llama-3.2-11b-vision-preview' },
    { table: 'vision_apis',   key: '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', model: 'llama-3.2-11b-vision-preview' },
    { table: 'reasoning_apis', key: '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', model: 'llama-3.3-70b-versatile' },
    { table: 'reasoning_apis', key: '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', model: 'llama-3.3-70b-versatile' },
    { table: 'reasoning_apis', key: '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', model: 'llama-3.3-70b-versatile' },
    { table: 'reasoning_apis', key: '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', model: 'llama-3.3-70b-versatile' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
    { table: 'advice_apis',    key: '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', model: 'llama3-70b-8192' },
  ];
  for (const k of keys) {
    const existing = await get(`SELECT 1 FROM ${k.table} WHERE api_key = ?`, [k.key]);
    if (!existing) await run(`INSERT INTO ${k.table} (api_key, provider, model_name) VALUES (?, 'groq', ?)`, [k.key, k.model]);
  }
  console.log('   Done: 5 vision, 4 reasoning, 7 advice keys');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 2. Users
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('2. Creating users...');
  const users = [
    { name: 'Samah Ali',       email: 'samah@example.com',   coins: 520, streak: 12 },
    { name: 'Mariam Hassan',   email: 'mariam@example.com',  coins: 312, streak: 21 },
    { name: 'Ahmed Khaled',    email: 'ahmed@example.com',   coins: 189, streak: 7 },
    { name: 'Nour Youssef',    email: 'nour@example.com',    coins: 156, streak: 5 },
  ];
  const ids = {};
  for (const u of users) {
    let existing = await get('SELECT id FROM users WHERE email = ?', [u.email]);
    if (existing) {
      ids[u.name.split(' ')[0].toLowerCase()] = existing.id;
      continue;
    }
    const r = await run(
      'INSERT INTO users (name, email, password_hash, eco_coins, streak, last_scan_date) VALUES (?,?,?,?,?,?)',
      [u.name, u.email, hash, u.coins, u.streak, YESTERDAY()]
    );
    ids[u.name.split(' ')[0].toLowerCase()] = r.lastID;
  }
  console.log(`   Samah (${ids.samah}), Mariam (${ids.mariam}), Ahmed (${ids.ahmed}), Nour (${ids.nour})`);

  const allUsers = Object.values(ids); // [samah, mariam, ahmed, nour]

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 3. Products (200 mock)
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('3. Seeding products...');
  const productCount = await get('SELECT COUNT(1) as c FROM products');
  if (productCount.c === 0) {
    const categories = ['meat', 'vegetable', 'dairy', 'grain', 'legume', 'snack'];
    for (let i = 1; i <= 200; i++) {
      await run('INSERT INTO products (barcode, name, carbon_kg) VALUES (?, ?, ?)', [
        `0000${100000 + i}`,
        `${categories[i % categories.length]} product ${i}`,
        parseFloat((Math.random() * 10 + (i % 5)).toFixed(2)),
      ]);
    }
    console.log('   200 products created');
  } else {
    console.log('   Products already exist');
  }

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 4. Scan history (14 days for all users)
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('4. Seeding scan history...');
  const scanCount = await get('SELECT COUNT(1) as c FROM scans WHERE user_id = ?', [ids.samah]);
  if (scanCount.c === 0) {
    for (const uid of allUsers) {
      for (let d = 13; d >= 0; d--) {
        const date = new Date(Date.now() - d * 86400000).toISOString();
        const scansToday = Math.floor(Math.random() * 3) + 1;
        for (let s = 0; s < scansToday; s++) {
          const pid = Math.floor(Math.random() * 200) + 1;
          const p = await get('SELECT carbon_kg FROM products WHERE id = ?', [pid]);
          await run('INSERT INTO scans (user_id, product_id, carbon_kg, created_at) VALUES (?,?,?,?)',
            [uid, pid, p?.carbon_kg || 2.5, date]);
        }
      }
    }
    console.log('   14-day scan history for all users');
  } else {
    console.log('   Scan history already exists');
  }

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 5. Friendships (all pairs)
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('5. Creating friendships...');
  const pairs = [[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]];
  for (const [i, j] of pairs) {
    const a = allUsers[i], b = allUsers[j];
    const exists = await get('SELECT 1 FROM friendships WHERE user_id=? AND friend_id=?', [a, b]);
    if (!exists) {
      await run('INSERT INTO friendships (user_id, friend_id, status) VALUES (?,?,\'accepted\')', [a, b]);
      await run('INSERT INTO friendships (user_id, friend_id, status) VALUES (?,?,\'accepted\')', [b, a]);
    }
  }
  console.log('   All friendships connected');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 6. Squad + Squad Chat
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('6. Creating squad...');
  let squad = await get('SELECT id FROM squads WHERE name = ?', ['Nile Eco-Warriors']);
  if (!squad) {
    const r = await run('INSERT INTO squads (name, invite_code) VALUES (?,?)', ['Nile Eco-Warriors', 'NILE-ECOWAR24']);
    squad = { id: r.lastID };
    for (const uid of allUsers) {
      await run('INSERT INTO squad_members (squad_id, user_id, points) VALUES (?,?,?)',
        [squad.id, uid, Math.floor(Math.random() * 200) + 50]);
    }
  }

  let squadConv = await get('SELECT id FROM conversations WHERE type=\'squad\' AND squad_id=?', [squad.id]);
  if (!squadConv) {
    const r = await run('INSERT INTO conversations (type, name, squad_id) VALUES (\'squad\',?,?)', ['Nile Eco-Warriors', squad.id]);
    squadConv = { id: r.lastID };
    for (const uid of allUsers) await run('INSERT OR IGNORE INTO conversation_participants (conversation_id, user_id) VALUES (?,?)', [r.lastID, uid]);
  }

  const msgCount = await get('SELECT COUNT(1) as c FROM messages WHERE conversation_id=?', [squadConv.id]);
  if (msgCount.c === 0) {
    const msgs = [
      [ids.ahmed, 'Morning team! Who is ready for this week challenge'],
      [ids.mariam, 'I scanned 3 local products yesterday'],
      [ids.samah, 'Nice I am at 5 out of 7 almost there'],
      [ids.nour, 'Just joined what do I need to scan'],
      [ids.ahmed, 'Any Egyptian product Domty Juhayna Sekem Abu Auf'],
      [ids.samah, 'Found Abu Auf date bars at Seoudi'],
    ];
    for (const [sender, content] of msgs) {
      await run('INSERT INTO messages (conversation_id, sender_id, content) VALUES (?,?,?)',
        [squadConv.id, sender, content]);
    }
  }
  console.log('   Squad Nile Eco-Warriors + chat ready');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 7. Direct Chat Samah <-> Mariam
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('7. Creating direct chat...');
  let dmConv = await get(
    `SELECT c.id FROM conversations c
     JOIN conversation_participants cp1 ON cp1.conversation_id=c.id AND cp1.user_id=?
     JOIN conversation_participants cp2 ON cp2.conversation_id=c.id AND cp2.user_id=?
     WHERE c.type='direct'`, [ids.samah, ids.mariam]);
  if (!dmConv) {
    const r = await run('INSERT INTO conversations (type) VALUES (\'direct\')');
    dmConv = { id: r.lastID };
    await run('INSERT INTO conversation_participants (conversation_id, user_id) VALUES (?,?)', [r.lastID, ids.samah]);
    await run('INSERT INTO conversation_participants (conversation_id, user_id) VALUES (?,?)', [r.lastID, ids.mariam]);
  }

  const dmCount = await get('SELECT COUNT(1) as c FROM messages WHERE conversation_id=?', [dmConv.id]);
  if (dmCount.c === 0) {
    const m1 = await run('INSERT INTO messages (conversation_id, sender_id, content) VALUES (?,?,?)',
      [dmConv.id, ids.mariam, 'Your farm is beautiful 12 trees already']);
    const m2 = await run('INSERT INTO messages (conversation_id, sender_id, content) VALUES (?,?,?)',
      [dmConv.id, ids.samah, 'Thanks I been collecting daily advice coins for a month try the quiz too']);
    await run('INSERT INTO messages (conversation_id, sender_id, content, reply_to) VALUES (?,?,?,?)',
      [dmConv.id, ids.mariam, 'I just did got 4 out of 5', m2.lastID]);
    await run('UPDATE messages SET reactions = ? WHERE id = ?',
      [JSON.stringify({ [String(ids.samah)]: 'heart' }), m2.lastID]);
  }
  console.log('   Samah <-> Mariam chat with reply + reaction ready');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 8. Samah Named Scans
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('8. Adding specific products for Samah...');
  const samahScans = [
    { name: 'Domty White Cheese',      carbon: 2.1, cat: 'dairy', tier: 'B' },
    { name: 'Egyptian Strawberries',   carbon: 0.4, cat: 'fruit', tier: 'A' },
    { name: 'Imported Chocolate',      carbon: 3.8, cat: 'snack', tier: 'C' },
    { name: 'Abu Auf Date Bars',       carbon: 0.6, cat: 'snack', tier: 'A' },
    { name: 'Juhayna Low-Fat Milk',    carbon: 1.2, cat: 'dairy', tier: 'B' },
  ];
  for (const s of samahScans) {
    let prod = await get('SELECT id FROM products WHERE name=? LIMIT 1', [s.name]);
    if (!prod) {
      const r = await run('INSERT INTO products (name, carbon_kg, category, score_tier) VALUES (?,?,?,?)',
        [s.name, s.carbon, s.cat, s.tier]);
      prod = { id: r.lastID };
    }
    const existing = await get('SELECT 1 FROM scans WHERE user_id=? AND product_id=?', [ids.samah, prod.id]);
    if (!existing) await run('INSERT INTO scans (user_id, product_id, carbon_kg) VALUES (?,?,?)',
      [ids.samah, prod.id, s.carbon]);
  }
  console.log('   5 branded products scanned by Samah');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 9. Samah Virtual Farm Trees
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('9. Planting trees on all farms...');
  const treeData = [
    { type: 'Neem',        stage: 'mature', charity: 'Sekem Environment Foundation' },
    { type: 'Ficus',       stage: 'young',  charity: 'Sekem Environment Foundation' },
    { type: 'Acacia',      stage: 'mature', charity: 'Sinai Reforestation Initiative' },
    { type: 'Moringa',     stage: 'sapling', charity: 'Sinai Reforestation Initiative' },
    { type: 'Olive',       stage: 'mature', charity: 'Nile Delta Greening Project' },
    { type: 'Jacaranda',   stage: 'young',  charity: 'Nile Delta Greening Project' },
    { type: 'Bougainvillea', stage: 'sapling', charity: 'Green Future Egypt' },
    { type: 'Cassia',      stage: 'young',  charity: 'Green Future Egypt' },
  ];
  const userTreeCounts = { [ids.samah]: 8, [ids.mariam]: 6, [ids.ahmed]: 4, [ids.nour]: 3 };
  for (const [uid, count] of Object.entries(userTreeCounts)) {
    const existing = await get('SELECT COUNT(1) as c FROM planted_trees WHERE user_id=?', [uid]);
    if (existing.c > 0) continue;
    for (let i = 0; i < count; i++) {
      const t = treeData[i % treeData.length];
      await run(
        'INSERT INTO planted_trees (user_id, tree_type, growth_stage, coordinate_lat, coordinate_lng, charity_partner, certificate_id) VALUES (?,?,?,?,?,?,?)',
        [parseInt(uid), t.type, t.stage,
         String(30 + Math.random()).slice(0, 6),
         String(31 + Math.random()).slice(0, 6),
         t.charity,
         `CERT-${String(uid).padStart(4, '0')}-${String(i + 1).padStart(3, '0')}`]
      );
    }
  }
  console.log('   Samah 8 trees, Mariam 6, Ahmed 4, Nour 3');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 10. Daily Advice + Streak
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('10. Setting up daily advice streaks...');
  for (const uid of allUsers) {
    await run(
      'INSERT OR IGNORE INTO daily_advice_streaks (user_id, current_streak, longest_streak, last_claim_date) VALUES (?,?,?,?)',
      [uid, 0, 0, null]);
  }
  await run(
    'INSERT OR IGNORE INTO daily_advice (user_id, advice_text, date, collected) VALUES (?,?,?,?)',
    [ids.samah,
     JSON.stringify({ advice: 'Brewing loose-leaf Egyptian tea saves 0.3kg CO2 per cup', tip: 'Over a year that is like planting 2 trees in the Nile Delta' }),
     TODAY(), 0]);
  await run(
    'UPDATE daily_advice_streaks SET current_streak=1, longest_streak=21, last_claim_date=? WHERE user_id=? AND last_claim_date IS NULL',
    [YESTERDAY(), ids.samah]);
  console.log('   Samah streak: 1 current, 21 longest');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 11. Quiz Session
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('11. Creating quiz session...');
  const quizQ = [
    { q: 'Which Egyptian brand is known for organic products', o: ['A. Domty', 'B. Juhayna', 'C. Sekem', 'D. Lamar'], c: 2, e: 'Sekem is an Egyptian organic farm founded in 1977' },
    { q: 'What does carbon footprint measure', o: ['A. Shoe size', 'B. CO2 emissions from activities', 'C. Your weight', 'D. Air quality index'], c: 1, e: 'It is the total CO2 emitted by your daily activities' },
    { q: 'Most eco-friendly transport method', o: ['A. Private car', 'B. Motorcycle', 'C. Bicycle', 'D. Airplane'], c: 2, e: 'Bicycles produce zero emissions' },
    { q: 'Recycling one aluminum can saves enough energy for', o: ['A. 3 hours of TV', 'B. 1 liter of water', 'C. 1 kg of CO2', 'D. Nothing'], c: 0, e: 'Enough energy to power a TV for about 3 hours' },
    { q: 'Primary greenhouse gas from human activities', o: ['A. Oxygen', 'B. CO2', 'C. Nitrogen', 'D. Hydrogen'], c: 1, e: 'CO2 is the primary greenhouse gas from burning fossil fuels' },
  ];
  const existingQuiz = await get('SELECT 1 FROM quiz_sessions WHERE user_id=? AND completed=1', [ids.samah]);
  if (!existingQuiz) {
    await run(
      'INSERT INTO quiz_sessions (user_id, questions, score, total_questions, completed, coins_awarded) VALUES (?,?,?,?,?,?)',
      [ids.samah, JSON.stringify(quizQ), 4, 5, 1, 10]);
    console.log('   Samah quiz: 4 out of 5 correct + 10 coins');
  } else {
    console.log('   Quiz already exists');
  }

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 12. Notifications
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('12. Creating notifications...');
  const notifs = [
    { u: ids.samah, s: ids.nour,  t: 'friend_accepted', m: 'Nour Youssef accepted your friend request' },
    { u: ids.samah, s: ids.ahmed, t: 'squad_accepted',  m: 'Ahmed Khaled joined Nile Eco-Warriors' },
  ];
  for (const n of notifs) {
    await run(
      'INSERT OR IGNORE INTO notifications (user_id, sender_id, type, status, message) VALUES (?,?,?,?,?)',
      [n.u, n.s, n.t, 'unread', n.m]);
  }
  console.log('   2 notifications for Samah');

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // 13. Challenge + Progress
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('13. Creating challenge...');
  const challenge = await get('SELECT id FROM challenges WHERE name=?', ['Local Hero']);
  if (!challenge) {
    const r = await run(
      'INSERT INTO challenges (week_number, name, description, target, reward_coins, active) VALUES (?,?,?,?,?,?)',
      [26, 'Local Hero', 'Scan 7 Egyptian-made products this week', 7, 15, 1]);
    for (const uid of allUsers) {
      const completed = uid === ids.samah ? 1 : 0;
      await run('INSERT OR IGNORE INTO user_challenges (user_id, challenge_id, completed) VALUES (?,?,?)',
        [uid, r.lastID, completed]);
      await run('INSERT OR IGNORE INTO challenge_progress (user_id, challenge_id, progress, completed) VALUES (?,?,?,?)',
        [uid, r.lastID, completed ? 7 : Math.floor(Math.random() * 5), completed]);
    }
    console.log('   Local Hero challenge active for all users');
  } else {
    console.log('   Challenge already exists');
  }

  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  // Summary
  // ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  console.log('');
  console.log('========================================');
  console.log('        ECOSCAN SEED COMPLETE');
  console.log('========================================');
  console.log('');
  console.log('Users  (password: password123)');
  console.log('  Samah Ali     ->  samah@example.com    - Eco Coins 520 - 12 day streak');
  console.log('  Mariam Hassan ->  mariam@example.com   - Eco Coins 312 - 21 day streak');
  console.log('  Ahmed Khaled  ->  ahmed@example.com    - Eco Coins 189 - 7 day streak');
  console.log('  Nour Youssef  ->  nour@example.com     - Eco Coins 156 - 5 day streak');
  console.log('');
  console.log('Pre-loaded content');
  console.log('  Friendships   - All 4 users are friends with each other');
  console.log('  Squad         - Nile Eco-Warriors with group chat');
  console.log('  Chat          - Samah <-> Mariam direct messages with reply + reaction');
  console.log('  Scans         - 14 days history for all users');
  console.log('  Farm          - Samah 8 trees, Mariam 6, Ahmed 4, Nour 3');
  console.log('  Advice        - Daily eco tip available for Samah to collect');
  console.log('  Quiz          - Samah scored 4/5 and earned 10 coins');
  console.log('  Challenge     - Local Hero scan 7 Egyptian products');
  console.log('  Notifications - 2 unread notifications for Samah');
  console.log('');

  db.close();
}

seed().catch(e => { console.error('Seed failed:', e); process.exit(1); });
