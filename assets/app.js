/* AI 성장권 판정기 — 서울 청년 AI 성장권 자격·접수 시작일 판정 엔진
   청년몽땅정보통 「청년 AI 성장권 지원」 사업 안내(확인 2026-12-29) · 서울시 발표(2026-12-24 일정 변경) 기준 */
(function () {
  'use strict';

  var D = {
    AS_OF: '2026-12-29',
    YEAR_MIN: 1998,
    YEAR_MAX: 2008,
    COUNT: 500000,
    BUDGET: '266억 원',
    PRIORITY_START: '2026-12-21T10:00:00+09:00',
    MAIN_START: '2027-01-04T10:00:00+09:00',
    CLOSE_AT: '2027-01-29T17:00:00+09:00',
    USE_FROM: '2027-02',
    USE_TO: '2028-01',
    BLOCKS: [
      { from: '2026-12-31T23:00:00+09:00', to: '2027-01-01T00:00:00+09:00', label: '2026-12-31 23:00~23:59' },
      { from: '2027-01-04T09:00:00+09:00', to: '2027-01-04T10:00:00+09:00', label: '2027-01-04 09:00~09:59' }
    ],
    TYPES: {
      none: { label: '해당 없음', short: '일반 청년', group: 'none', verify: '거주지·연령 자동 확인', sub: '청년몽땅정보통에서 확인' },
      basic: { label: '기초생활수급자', short: '기초생활수급자', group: 'auto', verify: '비대면 자격검증', sub: '별도 서류 없음' },
      near: { label: '차상위계층', short: '차상위계층', group: 'auto', verify: '비대면 자격검증', sub: '별도 서류 없음' },
      single: { label: '한부모가족', short: '한부모가족', group: 'auto', verify: '비대면 자격검증', sub: '별도 서류 없음' },
      disabled: { label: '장애청년', short: '장애청년', group: 'auto', verify: '비대면 자격검증', sub: '별도 서류 없음' },
      veteran: { label: '국가보훈대상자', short: '국가보훈대상자', group: 'auto', verify: '비대면 자격검증', sub: '별도 서류 없음' },
      care_leaver: { label: '자립준비청년', short: '자립준비청년', group: 'agency', verify: '전담기관 자격 확인', sub: '', agency: '서울자립지원전담기관', tel: '02-2226-1524', email: 'sjarip@sjarip.or.kr' },
      family_care: { label: '가족돌봄청년', short: '가족돌봄청년', group: 'agency', verify: '전담기관 자격 확인', sub: '', agency: '서울시 청년미래센터(가족돌봄형)', tel: '02-497-5110', email: 'careyouth@naver.com' },
      isolated: { label: '고립·은둔청년', short: '고립·은둔청년', group: 'agency', verify: '전담기관 자격 확인', sub: '', agency: '서울청년기지개센터', tel: '02-6953-2520', email: 'seoulyouthlife@daum.net' },
      out_of_home: { label: '가정밖청소년', short: '가정밖청소년', group: 'agency', verify: '전담기관 자격 확인', sub: '', agency: '서울시립청소년자립지원관', tel: '02-6959-5012', email: 'syouthself@naver.com' },
      injured_vet: { label: '청년부상제대군인', short: '청년부상제대군인', group: 'agency', verify: '전담기관 자격 확인', sub: '', agency: '청년부상제대군인 상담센터', tel: '02-6354-2030~1', email: '' }
    },
    TYPE_ORDER: ['none', 'basic', 'near', 'single', 'disabled', 'veteran', 'care_leaver', 'family_care', 'isolated', 'out_of_home', 'injured_vet']
  };

  function ts(iso) { return Date.parse(iso); }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  /* KST 기준 날짜 번호(일 단위) */
  function kstDay(ms) { return Math.floor((ms + 9 * 3600000) / 86400000); }
  function dayDiff(targetIso, nowMs) { return kstDay(ts(targetIso)) - kstDay(nowMs); }
  function pick(obj, key, fallback) {
    return Object.prototype.hasOwnProperty.call(obj, key) ? key : fallback;
  }

  function findBlock(nowMs) {
    for (var i = 0; i < D.BLOCKS.length; i++) {
      var b = D.BLOCKS[i];
      if (nowMs >= ts(b.from) && nowMs < ts(b.to)) return b;
    }
    return null;
  }

  /* 판정 엔진. now 는 ms(밀리초) 또는 생략 시 현재 시각. */
  function calc(st, now) {
    st = st || {};
    var nowMsVal = (typeof now === 'number' && Number.isFinite(now)) ? now : Date.now();
    var birthRaw = st.birth === 'other' ? st.birthOther : st.birth;
    var birthYear = parseInt(birthRaw, 10);
    if (!Number.isFinite(birthYear) || birthYear < 1900 || birthYear > 2100) birthYear = null;
    var inRange = birthYear !== null && birthYear >= D.YEAR_MIN && birthYear <= D.YEAR_MAX;
    var age2027 = birthYear !== null ? (2027 - birthYear) : null;
    var seoul = st.seoul === 'no' ? 'no' : 'yes';
    var typeKey = pick(D.TYPES, st.btype, 'none');
    var ty = D.TYPES[typeKey];
    var eligible = inRange && seoul === 'yes';
    var reason = '';
    if (!eligible) reason = (!inRange && seoul !== 'yes') ? 'both' : (!inRange ? 'year' : 'seoul');
    var track = ty.group === 'auto' ? 'priority' : 'main';
    var startIso = track === 'priority' ? D.PRIORITY_START : D.MAIN_START;
    var blocked = null;
    var phase;
    if (!eligible) phase = 'ineligible';
    else if (nowMsVal >= ts(D.CLOSE_AT)) phase = 'closed';
    else if (nowMsVal < ts(startIso)) phase = 'before';
    else {
      blocked = findBlock(nowMsVal);
      phase = blocked ? 'blocked' : 'open';
    }
    return {
      birth: st.birth || '2002',
      birthYear: birthYear,
      age2027: age2027,
      inRange: inRange,
      seoul: seoul,
      typeKey: typeKey,
      group: ty.group,
      eligible: eligible,
      reason: reason,
      track: track,
      startIso: startIso,
      closeIso: D.CLOSE_AT,
      phase: phase,
      blocked: blocked,
      ddayStart: dayDiff(startIso, nowMsVal),
      ddayClose: dayDiff(D.CLOSE_AT, nowMsVal)
    };
  }

  function startLabel(r) {
    return r.track === 'priority' ? '2026-12-21 10:00' : '2027-01-04 10:00';
  }

  /* ── DOM ─────────────────────────────────── */
  function $(id) { return document.getElementById(id); }
  function setText(id, t) { var e = $(id); if (e) e.textContent = t; }
  function setHTML(id, h) { var e = $(id); if (e) e.innerHTML = h; }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }
  function radioVal(name, fallback) {
    var el = document.querySelector('input[name="' + name + '"]:checked');
    return el ? el.value : fallback;
  }

  function state() {
    return {
      birth: radioVal('birth', '2002'),
      birthOther: $('birth-other') ? $('birth-other').value : '',
      seoul: radioVal('seoul', 'yes'),
      btype: radioVal('btype', 'none')
    };
  }

  function statusCopy(r) {
    var ty = D.TYPES[r.typeKey];
    if (r.phase === 'ineligible') {
      if (r.reason === 'seoul') {
        return {
          tone: 'coral', tag: '대상 아님',
          main: '서울 거주 요건 <em>해당 안 됨</em>',
          sub: '주민등록상 <b>서울시에 거주</b>해야 신청할 수 있어요. 다른 시·도 거주자는 이번 사업 대상이 아니에요.'
        };
      }
      if (r.reason === 'both') {
        return {
          tone: 'coral', tag: '대상 아님',
          main: '두 요건 <em>모두 밖</em>',
          sub: '<b>1998~2008년생(2027년 기준 19~29세)</b>이면서 <b>주민등록상 서울시 거주</b>여야 신청할 수 있어요.'
        };
      }
      if (r.birthYear === null) {
        return {
          tone: 'coral', tag: '대상 아님',
          main: '출생연도를 <em>확인해 주세요</em>',
          sub: '출생연도를 4자리 숫자로 입력해 주세요. 2027년 기준 19~29세는 1998~2008년생이에요.'
        };
      }
      return {
        tone: 'coral', tag: '대상 아님',
        main: '출생연도가 <em>대상 밖</em>',
        sub: '2027년 기준 <b>19~29세(1998~2008년생)</b>만 대상이에요. 입력한 ' + r.birthYear + '년생은 2027년에 만 <b>' + r.age2027 + '세</b>예요.'
      };
    }
    if (r.phase === 'closed') {
      return {
        tone: 'amber', tag: '접수 마감',
        main: '접수 <em>마감</em>',
        sub: '접수는 <b>2027-01-29 17:00</b>에 끝났어요. <b>2027년 2월 청년몽땅정보통 마이페이지</b>에서 결과를 확인하세요. 미사용 이용권 회수분은 추가 모집으로 재배정돼요.'
      };
    }
    if (r.phase === 'blocked') {
      return {
        tone: 'amber', tag: '접수 불가 시간',
        main: '지금은 <em>접수 불가</em> 시간',
        sub: '<b>' + esc(r.blocked.label) + '</b>에는 접수할 수 없어요. 그 시간을 피해 신청하세요. 마감은 <b>2027-01-29 17:00</b>이에요.'
      };
    }
    if (r.phase === 'before') {
      var dlabel = r.ddayStart === 0 ? '오늘 10시' : ('D-' + r.ddayStart + ' · 1월 4일 10시');
      var extra = r.group === 'agency'
        ? ' 신청 후 <b>' + esc(ty.agency) + '</b>에 이름·생년월일·통합회원 아이디를 전달해야 자격이 확인되고, 확인되면 <b>우선 배정</b>돼요.'
        : '';
      return {
        tone: 'amber', tag: '본접수 개시 전',
        main: esc(dlabel) + '에 <em>열려요</em>',
        sub: '본접수는 <b>2027-01-04 10:00</b>에 시작해요(당초 1-18에서 2주 앞당김). 그 전까지는 준비만 해 두세요. <b>1-4 09:00~09:59</b>에는 접수할 수 없어요.' + extra
      };
    }
    /* open */
    if (r.track === 'priority') {
      return {
        tone: 'green', tag: '지금 접수 중 · 우선접수',
        main: '지금 <em>우선접수</em> 가능',
        sub: '사회배려청년 우선접수 기간이에요(<b>2026-12-21 10:00 ~ 2027-01-29 17:00</b>). 청년몽땅정보통 신청페이지에서 <b>비대면 자격검증</b>으로 확인해요 — 별도 서류 없어요.'
      };
    }
    if (r.group === 'agency') {
      return {
        tone: 'green', tag: '지금 접수 중 · 본접수',
        main: '지금 <em>본접수</em> 가능 — 우선 배정',
        sub: '청년몽땅정보통에서 신청한 뒤 <b>' + esc(ty.agency) + '</b>에 이름·생년월일·통합회원 아이디를 전달해야 자격이 확인돼요. 확인되면 <b>우선 배정</b>돼요.'
      };
    }
    return {
      tone: 'green', tag: '지금 접수 중 · 본접수',
      main: '지금 <em>본접수</em> 가능',
      sub: '본접수 기간이에요(<b>2027-01-04 10:00 ~ 2027-01-29 17:00</b>). 50만 명을 넘으면 사회배려청년 우선·나머지 선착순이에요.'
    };
  }

  function render() {
    var st = state();
    var r = calc(st);
    var sc = statusCopy(r);
    var ty = D.TYPES[r.typeKey];

    var verdict = $('verdict');
    if (verdict) verdict.setAttribute('data-tone', sc.tone);
    setHTML('v-main', sc.main);
    setHTML('v-sub', sc.sub);
    setText('v-tag', sc.tag);

    var chips = [
      '<span class="pre">확인일 2026-12-29</span>',
      '<span>' + (r.birthYear === null ? '출생연도 미입력' : r.birthYear + '년생 · 만 ' + r.age2027 + '세') + '</span>',
      '<span>' + (r.seoul === 'yes' ? '주민등록상 서울 거주' : '서울 거주 아님') + '</span>',
      '<span>' + esc(ty.short) + '</span>',
      '<span>' + (r.track === 'priority' ? '우선접수' : '본접수') + '</span>'
    ];
    setHTML('v-chips', chips.join(''));

    /* KPI */
    if (r.eligible) {
      setText('k-start', startLabel(r));
      setText('k-start-s', r.track === 'priority'
        ? '우선접수 시작 · 사회배려 비대면 5종'
        : (r.group === 'agency' ? '본접수 시작 · 전담기관 자격 확인' : '본접수 시작 · 모든 청년'));
      setText('k-close', r.phase === 'closed' ? '마감' : (r.ddayClose === 0 ? 'D-day' : 'D-' + r.ddayClose));
      setText('k-close-s', '2027-01-29 17:00 마감');
      setText('k-verify', ty.verify);
      setText('k-verify-s', r.group === 'agency' ? (ty.agency + ' ' + ty.tel) : ty.sub);
    } else {
      setText('k-start', '—');
      setText('k-start-s', '대상이 아니면 접수할 수 없어요');
      setText('k-close', '—');
      setText('k-close-s', '2027-01-29 17:00 마감');
      setText('k-verify', '—');
      setText('k-verify-s', '대상 아님');
    }

    var agBox = $('k-agency-box');
    if (agBox) {
      if (r.eligible && r.group === 'agency') {
        agBox.hidden = false;
        setText('k-agency', ty.agency);
        setText('k-agency-s', ty.tel + (ty.email ? ' · ' + ty.email : '') + ' · 신청 후 정보 전달');
      } else {
        agBox.hidden = true;
      }
    }

    /* 세 갈래 접수 비교 카드 */
    var cards = [
      { key: 'priority', title: '우선접수', when: '2026-12-21 10:00', who: '기초생활수급자·차상위·한부모·장애청년·국가보훈', foot: '비대면 자격검증 · 별도 서류 없음' },
      { key: 'main-none', title: '본접수', when: '2027-01-04 10:00', who: '모든 청년 (일반)', foot: '거주지·연령 자동 확인' },
      { key: 'main-agency', title: '본접수 + 전담기관', when: '2027-01-04 10:00', who: '자립준비·가족돌봄·고립은둔·가정밖·부상제대군인', foot: '전담기관 자격 확인' }
    ];
    var html = '';
    cards.forEach(function (c) {
      var on = r.eligible && ((c.key === 'priority' && r.track === 'priority') ||
        (c.key === 'main-none' && r.track === 'main' && r.group === 'none') ||
        (c.key === 'main-agency' && r.track === 'main' && r.group === 'agency'));
      html += '<article class="cmp-card' + (on ? ' is-on' : '') + '" data-track="' + c.key + '">' +
        '<div class="cc-top"><b>' + esc(c.title) + '</b>' + (on ? '<span>내 구간</span>' : '') + '</div>' +
        '<strong class="cc-cost">' + esc(c.when) + '</strong>' +
        '<p class="cc-sub">' + esc(c.who) + '</p>' +
        '<p class="cc-fee">' + esc(c.foot) + '</p></article>';
    });
    setHTML('cmp-cards', html);

    /* 사회배려청년 10종 표 */
    var rows = '';
    D.TYPE_ORDER.forEach(function (k) {
      var t = D.TYPES[k];
      var stt = t.group === 'auto' ? '12-21 10:00 우선접수' : (t.group === 'agency' ? '1-4 10:00 본접수' : '1-4 10:00 본접수');
      var vf = t.group === 'auto' ? '비대면 자격검증' : (t.group === 'agency' ? '전담기관 확인' : '거주지·연령 확인');
      rows += '<tr' + (k === r.typeKey ? ' class="is-on"' : '') + ' data-type="' + k + '">' +
        '<th scope="row"><b>' + esc(t.label) + '</b><span>' + (t.group === 'auto' ? '비대면 5종' : (t.group === 'agency' ? '전담기관 5종' : '일반')) + '</span></th>' +
        '<td>' + esc(vf) + '</td><td>' + esc(stt) + '</td></tr>';
    });
    setHTML('type-body', rows);

    /* 결과 고지 */
    var notes = [];
    notes.push('<b>확인일 2026-12-29 기준 — 일정이 한 번 바뀌었어요.</b> 서울시는 2026-12-24 본접수 시작일을 1월 18일에서 <b>1월 4일 10:00</b>으로 2주 앞당기고, 우선접수 마감을 1월 15일에서 <b>1월 29일 17:00</b>으로 연장했어요.');
    notes.push('<b>접수 불가 시간</b> — 2026-12-31 23:00~23:59, 2027-01-04 09:00~09:59에는 접수할 수 없어요.');
    notes.push('<b>50만 명을 넘으면</b> 사회배려청년 우선 선정, 나머지는 선착순이에요.');
    notes.push('<b>결과는 2027년 2월</b> 청년몽땅정보통 마이페이지에서 확인. 이용 기간은 <b>2027-02 ~ 2028-01(12개월)</b>이에요.');
    notes.push('<b>이용권 회수</b> — 배정 후 15일간 미활성화·15일 연속 미접속·이용률 저조 시 사전 안내 후 회수·재배정돼요.');
    notes.push('<b>소득·재산 기준은 없어요.</b> 주민등록상 서울 거주와 출생연도(2027년 기준 19~29세)만 확인해요.');
    if (r.eligible && r.group === 'agency') notes.push('<b>전담기관 5종</b> — 청년몽땅정보통에서 신청한 뒤 <b>' + esc(ty.agency) + '(' + esc(ty.tel) + ')</b>에 이름·생년월일·통합회원 아이디를 전달해야 자격이 확인돼요.');
    if (r.eligible && r.group === 'auto') notes.push('<b>비대면 자격검증</b> — 별도 서류 없이 신청페이지에서 자격을 조회·확인해요.');
    if (r.phase === 'before' && r.eligible) notes.push('<b>본접수 개시 전</b> — 지금은 우선접수(사회배려 비대면 5종)만 접수 중이에요. 일반 청년은 2027-01-04 10:00에 신청하세요.');
    notes.push('이 결과는 <b>참고용</b>이에요. 서울시·청년몽땅정보통 공식 서비스가 아니며, 최종 자격은 청년몽땅정보통 신청페이지의 자격 확인과 공고로 정해져요.');
    setHTML('notes', notes.map(function (n) { return '<li>' + n + '</li>'; }).join(''));

    updateChecklist();
    return r;
  }

  /* ── 체크리스트 ───────────────────────────── */
  var CHECK_KEY = 'seoul_ai_pass_check_v1';
  var CHECK_ITEMS = 8;
  function getChecks() {
    try { return JSON.parse(localStorage.getItem(CHECK_KEY) || '{}') || {}; } catch (e) { return {}; }
  }
  function saveChecks(c) {
    try { localStorage.setItem(CHECK_KEY, JSON.stringify(c)); } catch (e) { /* ignore */ }
  }
  function loadChecks() {
    var c = getChecks();
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      if (el) el.checked = !!c[String(i)];
    }
    updateChecklist();
  }
  function updateChecklist() {
    var n = 0;
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      if (el && el.checked) n++;
    }
    var bar = $('cl-bar-i');
    if (bar) bar.style.width = (n / CHECK_ITEMS * 100) + '%';
    setText('cl-count', n + ' / ' + CHECK_ITEMS + ' 완료');
  }
  function checklistText() {
    var c = getChecks();
    var lines = [];
    for (var i = 1; i <= CHECK_ITEMS; i++) {
      var el = $('cl' + i);
      var span = el ? el.closest('label').querySelector('span:last-child') : null;
      var label = span ? (span.innerText || '') : '';
      label = label.replace(/\s+/g, ' ').trim();
      lines.push((c[String(i)] ? '[x] ' : '[ ] ') + label);
    }
    return lines.join('\n');
  }

  function shareText(withChecklist) {
    var st = state();
    var r = calc(st);
    var sc = statusCopy(r);
    var ty = D.TYPES[r.typeKey];
    var cleanMain = sc.main.replace(/<[^>]+>/g, '');
    var cleanSub = sc.sub.replace(/<[^>]+>/g, '').replace(/&gt;/g, '>').replace(/&lt;/g, '<');
    var lines = [
      'AI 성장권 판정기 — 서울 청년 AI 성장권 내 접수일 확인',
      '확인일 2026-12-29 · 청년몽땅정보통 사업 안내·서울시 발표 기준',
      '',
      '판정: ' + cleanMain + ' (' + sc.tag + ')',
      cleanSub,
      '',
      '• 출생연도: ' + (r.birthYear === null ? '미입력' : r.birthYear + '년생 (2027년 만 ' + r.age2027 + '세)'),
      '• 주민등록상 서울 거주: ' + (r.seoul === 'yes' ? '예' : '아니요'),
      '• 사회배려청년: ' + ty.label,
      '• 내 접수 구간: ' + (r.track === 'priority' ? '우선접수(2026-12-21 10:00~)' : '본접수(2027-01-04 10:00~)'),
      '• 자격 확인: ' + ty.verify + (r.group === 'agency' ? ' — ' + ty.agency + ' ' + ty.tel : ''),
      '• 마감: 2027-01-29 17:00 · 결과: 2027년 2월 청년몽땅정보통 마이페이지',
      '',
      '※ 접수 불가: 2026-12-31 23:00~23:59, 2027-01-04 09:00~09:59',
      '※ 50만 명 초과 시 사회배려 우선·나머지 선착순 · 지원 2027-02~2028-01(12개월)',
      '※ 공식 서비스 아님 · 참고용 · 최종 자격은 청년몽땅정보통 신청페이지 자격 확인'
    ];
    if (withChecklist) {
      lines.push('', '[신청 전 체크리스트]', checklistText(),
        '',
        '[접수 4단계]',
        '1. 청년몽땅정보통(youth.seoul.go.kr) 로그인',
        '2. 청년 AI 성장권 신청페이지에서 자격 확인(거주지·출생연도) 및 신청',
        '3. (전담기관 5종만) 신청 후 해당 전담기관에 이름·생년월일·통합회원 아이디 전달',
        '4. 2027년 2월 청년몽땅정보통 마이페이지에서 결과 확인');
    }
    return lines.join('\n');
  }

  function toast(msg) {
    var t = $('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toast._tm);
    toast._tm = setTimeout(function () { t.classList.remove('show'); }, 2400);
  }

  function copyText(text, msg) {
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        toast(msg);
      } catch (e) {
        toast('복사가 막혔어요. 길게 눌러 직접 복사해 주세요.');
      }
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { toast(msg); }, fallback);
    } else {
      fallback();
    }
  }

  function syncYearOther() {
    var isOther = radioVal('birth', '2002') === 'other';
    var box = $('year-other');
    if (box) box.hidden = !isOther;
  }

  function init() {
    var form = $('form');
    if (form) {
      form.addEventListener('submit', function (e) { e.preventDefault(); });
      form.addEventListener('change', function (e) {
        if (e.target && e.target.name === 'birth') syncYearOther();
        render();
      });
      form.addEventListener('input', function (e) {
        if (e.target && e.target.id === 'birth-other') render();
      });
    }

    var reset = $('reset');
    if (reset) reset.addEventListener('click', function () {
      if (form) HTMLFormElement.prototype.reset.call(form);
      var bo = $('birth-other');
      if (bo) bo.value = '1997';
      syncYearOther();
      render();
      toast('기본 예시값으로 되돌렸어요.');
    });

    for (var i = 1; i <= CHECK_ITEMS; i++) {
      (function (idx) {
        var el = $('cl' + idx);
        if (el) el.addEventListener('change', function () {
          var c = getChecks();
          for (var j = 1; j <= CHECK_ITEMS; j++) {
            var x = $('cl' + j);
            if (x) c[String(j)] = !!x.checked;
          }
          saveChecks(c);
          updateChecklist();
        });
      })(i);
    }
    var clr = $('cl-reset');
    if (clr) clr.addEventListener('click', function () {
      try { localStorage.removeItem(CHECK_KEY); } catch (e) { /* ignore */ }
      for (var j = 1; j <= CHECK_ITEMS; j++) { var x = $('cl' + j); if (x) x.checked = false; }
      updateChecklist();
      toast('체크를 비웠어요.');
    });

    var s1 = $('share-btn'); if (s1) s1.addEventListener('click', function () { copyText(shareText(false), '결과 요약을 복사했어요.'); });
    var s2 = $('share-btn2'); if (s2) s2.addEventListener('click', function () { copyText(shareText(false), '결과 요약을 복사했어요.'); });
    var cc = $('copy-check-btn'); if (cc) cc.addEventListener('click', function () { copyText(shareText(true), '결과와 체크리스트를 복사했어요.'); });
    var cc2 = $('copy-check-btn2'); if (cc2) cc2.addEventListener('click', function () { copyText(shareText(true), '결과와 체크리스트를 복사했어요.'); });
    var p1 = $('print-btn'); if (p1) p1.addEventListener('click', function () { window.print(); });
    var p2 = $('print-btn2'); if (p2) p2.addEventListener('click', function () { window.print(); });

    var pd = $('print-date');
    if (pd) pd.textContent = new Date().toLocaleDateString('ko-KR');
    syncYearOther();
    loadChecks();
    render();
  }

  window.AiPass = {
    D: D, calc: calc, state: state, render: render, shareText: shareText,
    checklistText: checklistText, startLabel: startLabel
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
