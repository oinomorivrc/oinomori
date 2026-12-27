"""狼森 サイトの静的HTMLを生成する。  python3 build.py"""
import re
from pathlib import Path

ROOT = Path(__file__).parent
X_URL = 'https://x.com/nyLUVJpOxV87852'
TAG_URL = 'https://x.com/hashtag/%E3%82%AA%E3%82%A4%E3%83%8E%E3%83%A2%E3%83%AAVRC'

import hashlib as _hl
def _v(path):
    return _hl.md5(open(path, 'rb').read()).hexdigest()[:8]

NAV = [
    ('index.html', 'ホーム'),
    ('about.html', 'オイノモリとは'),
    ('roles.html', '役職'),
    ('residents.html', 'この国に住まう者たち'),
    ('visitors.html', '訪れるアナタへ'),
    ('schedule.html', '開祭日'),
]


import os as _os
_HTML_LINKS = _os.environ.get('LINKS') == 'html'
def link(fname):
    """サイト内リンク。GitHub Pages では about.html を /about で開けるので拡張子を付けない"""
    if _HTML_LINKS: return fname
    return './' if fname == 'index.html' else fname[:-5]

SITE_URL = 'https://oinomorivrc.github.io/oinomori/'
VRC_GROUP_URL = 'https://vrchat.com/home/group/grp_25052fa9-645d-4695-9fa4-4e0b04970bd3'

def page(fname, title, body, extra_head='', scripts='', depth=0):
    nav = '\n'.join(
        f'      <a href="{link(h)}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a>' for h, t in NAV)
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | オイノモリ</title>
  <meta name="description" content="選ばれし者だけが辿り着く、もう一つの和の世界。VRChat 1対1接客RPイベント「狼森-オイノモリ-」">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="狼森-オイノモリ-">
  <meta property="og:title" content="{'狼森-オイノモリ-' if fname == 'index.html' else title + ' | 狼森-オイノモリ-'}">
  <meta property="og:description" content="選ばれし者だけが辿り着く、もう一つの和の世界。VRChat 1対1接客RPイベント「狼森-オイノモリ-」">
  <meta property="og:image" content="{SITE_URL}img/ogp.jpg">
  <meta property="og:url" content="{SITE_URL}{'' if fname == 'index.html' else fname[:-5]}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="img/favicon.png">
  <link rel="preload" href="fonts/tamanegi-a.woff" as="font" type="font/woff" crossorigin>
  <link rel="stylesheet" href="css/style.css?v={_v('css/style.css')}">{extra_head}
</head>
<body>
  <header class="site-header">
    <div class="inner">
      <a class="brand" href="{link('index.html')}"><img src="img/logo_white_112.webp" alt="" width="44" height="44"><span>狼森</span></a>
      <button class="nav-toggle" aria-expanded="false" aria-controls="nav">目録</button>
      <nav class="nav" id="nav" aria-label="サイト内">
{nav}
      </nav>
    </div>
  </header>

  <main>
{body}
  </main>

  <footer class="site-footer">
    <div class="foot-inner">
      <div class="foot-brand">
        <img src="img/logo_white_560.webp" alt="狼森 オイノモリ" loading="lazy">
        <p class="org">VampireClub運営　狼森支部</p>
      </div>
      <div class="foot-links">
        <div class="sns">
          <a href="{VRC_GROUP_URL}" target="_blank" rel="noopener" aria-label="VRChatグループ"><img src="img/icon_vrchat.png" alt="VRChat" width="77" height="36"></a>
          <a href="{X_URL}" target="_blank" rel="noopener" aria-label="X（旧Twitter）"><img src="img/icon_x.png" alt="X" width="36" height="36"></a>
        </div>
        <a class="tag" href="{TAG_URL}" target="_blank" rel="noopener">#オイノモリVRC</a>
      </div>
    </div>
    <small>&copy; 狼森-オイノモリ-</small>
  </footer>
{scripts}
  <script src="js/main.js?v={_v('js/main.js')}"></script>
</body>
</html>
'''
    if depth:
        pre = '../' * depth
        for attr in ('href="', 'src="'):
            html = re.sub(attr + r'(?!https?:|#|/|\.\./)', attr + pre, html)
        html = html.replace("url('img/", "url('" + pre + "img/")
    out = ROOT / fname
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')


def hero_small(title, sub, img, pos='50%'):
    # pos: 縦長の画面で背景を切り抜くときの横位置（主役が真ん中からずれている写真用）
    return f'''    <section class="hero small">
      <div class="hero-bg-wrap"><div class="hero-bg" style="background-image:url('img/{img}');background-position:{pos} center"></div></div>
      <div class="mist"></div>
      <div><h1>{title}</h1><p class="sub">{sub}</p></div>
    </section>'''


# ---------------- ホーム ----------------
MENU = [  # ホームの目録（各ページの見出しと同じ写真・見出し・小見出し）
    ('about.html', 'オイノモリ<wbr>とは', '狼森の国と<wbr>物語', 'about', '46%'),
    ('roles.html', '役職', 'ヤクショク', 'roles', '62%'),
    ('residents.html', 'この国に<wbr>住まう者たち', 'あちこちに<wbr>物語が<wbr>落ちている', 'residents', '46%'),
    ('visitors.html', '訪れる<wbr>アナタへ', 'あなたは<wbr>「観客」<wbr>ではありません', 'visitors', '50%'),
    ('schedule.html', '開祭日', '-不定期-', 'schedule', '48%'),
]
MENU_HTML = '\n'.join(
    f'''        <a class="menu-card" href="{link(h)}"><img src="img/menu_{im}.webp" alt="" loading="lazy" width="900" height="506" style="object-position:{pos} center"><span class="menu-txt"><b class="kp">{t}</b><small class="kp">{s}</small></span></a>'''
    for h, t, s, im, pos in MENU)

page('index.html', 'ホーム', '''    <div class="veil" aria-hidden="true"><img src="img/logo_white_560.webp" alt=""></div>
    <section class="hero">
      <div class="hero-bg-wrap"><div class="hero-bg" style="background-image:url('img/bg_street.webp')"></div></div>
      <div class="mist"></div>
      <div>
        <p class="catch">選ばれし者だけが辿り着く<br>もう一つの和の世界</p>
        <h1 class="logo-wrap"><img class="logo" src="img/logo_hero.webp" alt="狼森 オイノモリ" width="656" height="657" fetchpriority="high"></h1>
      </div>
    </section>

    <section class="section reveal pr" aria-label="PR動画">
      <h2 class="heading">PR動画</h2>
      <div class="pr-slider" aria-roledescription="カルーセル">
        <div class="pr-tabs" role="tablist"><button type="button" role="tab" aria-selected="true">ザラーシャ</button><button type="button" role="tab" aria-selected="false">斑鳩</button></div>
        <div class="pr-view">
          <div class="pr-track">
          <figure class="pr-slide" aria-roledescription="スライド" aria-label="1 / 2：ザラーシャ">
            <a class="yt" href="https://www.youtube.com/watch?v=UMfy9POmwvQ" data-yt="UMfy9POmwvQ" target="_blank" rel="noopener" aria-label="ザラーシャのPR動画を再生（YouTube）">
              <img src="https://i.ytimg.com/vi/UMfy9POmwvQ/maxresdefault.jpg" alt="" loading="lazy" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='https://i.ytimg.com/vi/UMfy9POmwvQ/hqdefault.jpg'}else{this.remove()}">
              <span class="yt-play" aria-hidden="true"></span>
            </a>
            <figcaption>狼森-オイノモリ- ザラーシャPR</figcaption>
          </figure>
          <figure class="pr-slide" aria-roledescription="スライド" aria-label="2 / 2：斑鳩">
            <a class="yt" href="https://www.youtube.com/watch?v=QrIHWYp6mYo" data-yt="QrIHWYp6mYo" target="_blank" rel="noopener" aria-label="斑鳩のPR動画を再生（YouTube）">
              <img src="https://i.ytimg.com/vi/QrIHWYp6mYo/maxresdefault.jpg" alt="" loading="lazy" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='https://i.ytimg.com/vi/QrIHWYp6mYo/hqdefault.jpg'}else{this.remove()}">
              <span class="yt-play" aria-hidden="true"></span>
            </a>
            <figcaption>狼森-オイノモリ- 斑鳩PR</figcaption>
          </figure>
          </div>
          <button type="button" class="pr-nav pr-prev" aria-label="前の動画">&#x2039;</button>
          <button type="button" class="pr-nav pr-next" aria-label="次の動画">&#x203A;</button>
        </div>
      </div>
    </section>

    <section class="section wide reveal menu" aria-label="目録">
      <h2 class="heading">目録</h2>
      <div class="menu-grid stagger">
''' + MENU_HTML + '''
      </div>
    </section>

    <section class="section wide reveal">
      <div class="feature">
        <div class="pimg"><img src="img/bg_moon_sakura.webp" alt="満月と夜桜" loading="lazy" style="object-position:38% center"></div>
        <div class="feature-text">
          <h2 class="heading">開祭日</h2>
          <p class="heading-sub">-不定期-</p>
          <dl class="schedule stack stagger">
            <div><dt>第一幕</dt><dd>22:15～</dd></div>
            <div><dt>曜日</dt><dd>土日いずれか</dd></div>
          </dl>
        </div>
      </div>
    </section>

    <section class="section reveal" id="promise">
      <h2 class="heading">約束</h2>
      <p class="heading-sub">オイノモリを楽しむ為に</p>
      <div class="vows">
        <article class="vow vow-set">
          <h3 class="vow-title">お願い</h3>
          <p class="vow-lead">VRChat の【設定】→ ※UIの要素※ を、下記の通りにお願いいたします。</p>
          <dl class="vow-settings stagger">
            <div><dt>ネームプレートの表示形式</dt><dd>非表示</dd></div>
            <div><dt>クイックメニューを開いているときの追加情報</dt><dd>オフ</dd></div>
            <div><dt>HUDの表示</dt><dd>最小</dd></div>
          </dl>
        </article>
        <article class="vow">
          <h3 class="vow-title kp">ご来森に<wbr>際しての<wbr>お願い</h3>
          <p>この度は、霊域【オイノモリ】へ足をお運びいただき、誠にありがたく存じます。<br>皆さまに静謐にして心安らぐ刻をお過ごしいただくため、下記のお願いと禁則を、あらかじめお目通し願います。</p>
          <h4>撮影・離席について</h4>
          <p>この地にて記録（撮影・録画・配信・画面共有 等）を行う折は、必ず女帝アヤツヒメ、もしくは関わる者（霊災調律官・守刀衆 等）の許しをお取りください。<br>無断での記録行為は、固くこれを禁じます。</p>
          <p>また、不要な離席はご遠慮ください。<br>やむを得ず席を外される際は、必ず一言、近くに控える者へお声がけをお願いいたします。</p>
          <h4>接触について</h4>
          <p>演目・調律の一環として、調律官や守刀衆より、皆さまへ触れる場面が生じることがございます。</p>
          <p>されど、お客様から演者・役目を負う者への接触は、原則としてお控えください。<br>森の理を乱さぬよう、ご理解を賜りますと幸いです。</p>
        </article>
        <article class="vow vow-ban">
          <h3 class="vow-title">禁則事項</h3>
          <p class="vow-lead">以下の行いは、オイノモリの理に反するものとして、固く禁じます。</p>
          <ol class="vow-list stagger">
            <li><span class="no">壱</span><span>許可なき撮影・配信・録画・録音・画面共有</span></li>
            <li><span class="no">弐</span><span>著しく大きなお姿、または過度なパーティクルの使用</span></li>
            <li><span class="no">参</span><span>演出を損なう急なお姿の変更</span></li>
            <li><span class="no">肆</span><span>NSFW（性的表現を含む）ご容姿・行為を伴うご参加</span></li>
            <li><span class="no">伍</span><span>役目を負う者（女帝・調律官・守刀衆 等）への過度な接触</span></li>
            <li><span class="no">陸</span><span>または私的な友人申請、つきまとい行為</span></li>
            <li><span class="no">漆</span><span>過度な飲酒状態でのご参加</span></li>
            <li><span class="no">捌</span><span>他の来訪者の体験を損なう言動・立ち振る舞い</span></li>
            <li><span class="no">玖</span><span>演者・関係者に負担や迷惑を及ぼす一切の行為</span></li>
          </ol>
          <p class="vow-close">何卒ご理解とご協力を賜りますよう、<br>オイノモリ一同、心よりお願い申し上げます。</p>
        </article>
      </div>
    </section>''')

# ---------------- オイノモリとは ----------------
page('about.html', 'オイノモリとは', hero_small('オイノモリとは', '狼森の国と物語', 'bg_aerial.webp', '46%') + '''

    <section class="section prose reveal">
      <p class="lead">――深い森と霧に抱かれた、調律の国。</p>
      <p>オイノモリは、現世と霊の境が薄く重なり合う地に存在する、小さくも特異な国です。昼なお仄暗い森、夜に囁く風、そして人の目には映らぬ“ゆがみ”。この国は、世界に生じる歪みと災いを静かに受け止め、調え続けることで存続しています。</p>

      <h3>国の成り立ち</h3>
      <p>はるか昔、世界は幾度となく霊災に見舞われました。死者の想い、残された者の後悔、叶わなかった願い――それらが積み重なり、世界に歪みを生んだのです。</p>
      <p>オイノモリは、その歪みが最も濃く現れた地に築かれました。災いを拒むのではなく、受け入れ、理解し、調律する。その思想のもと、人と人ならざるものが共に生きる国として歩み始めたのです。</p>

      <h3>女帝アヤツヒメと統治</h3>
      <p>オイノモリを治めるのは、女帝アヤツヒメ。彼女は決して玉座に縛られた存在ではなく、時に民の中へと姿を変え、国の声に耳を傾けます。威厳を持つその在り方は、この国そのものを象徴しています。</p>
      <p>女帝のもと、国は厳格な法よりも「均衡」と「調律」を重んじて治められています。正しさ一つでは裁けぬものが、この国には多く存在するからです。</p>

      <h3>四神獣</h3>
      <p class="center">――オイノモリを護りし古き守護者たち――</p>
      <p>はるか昔、オイノモリがまだ人と理が安定していた時代。<br>この地には四柱の神獣が存在し、国と民、そして森そのものを静かに護っていたと伝えられている。<br>彼らは姿を現すことは稀であり、名を呼ばれることすら畏れ多い存在であった。</p>
      <div class="beasts stagger">
        <figure class="beast"><img src="img/crest_seiryu.webp" alt="青龍の紋" loading="lazy"><figcaption><b>青龍</b><span>青龍は、森に流れる「気」と「時」の流れを司る神獣。</span></figcaption></figure>
        <figure class="beast"><img src="img/crest_byakko.webp" alt="白虎の紋" loading="lazy"><figcaption><b>白虎</b><span>白虎は、戦と覚悟を司る神獣。</span></figcaption></figure>
        <figure class="beast"><img src="img/crest_suzaku.webp" alt="朱雀の紋" loading="lazy"><figcaption><b>朱雀</b><span>朱雀は、火と命、終わりと始まりを司る神獣。</span></figcaption></figure>
        <figure class="beast"><img src="img/crest_genbu.webp" alt="玄武の紋" loading="lazy"><figcaption><b>玄武</b><span>玄武は、死と記憶、そして封印を司る神獣。</span></figcaption></figure>
      </div>
      <div class="fallen-block">
        <h3 class="fallen-title">堕神獣</h3>
        <figure class="beast fallen"><img src="img/crest_kitsune.webp" alt="黒狐の紋" loading="lazy"><figcaption><b>黒狐</b><span>「選択を背負う神獣」</span></figcaption></figure>
      </div>
    </section>''')

# ---------------- 訪れるアナタへ ----------------
page('visitors.html', '訪れるアナタへ', hero_small('訪れるアナタへ', 'あなたは「観客」ではありません', 'bg_torii_path.webp') + '''

    <section class="section prose reveal">
      <p class="lead">――あなたは「観客」ではありません。</p>
      <p>オイノモリは、物語を眺めるための国ではなく、あなた自身が物語の一部として足を踏み入れる国です。</p>
      <p>この地に招かれた時点で、あなたはすでに“何者か”として扱われます。</p>

      <h3 class="kp">あなたは<wbr>何者として<wbr>訪れるのか</h3>
      <p>オイノモリに明確な肩書きは用意されていません。それは、あなた自身の選択と振る舞いによって決まるからです。</p>
      <ul class="plain stagger">
        <li>森に迷い込み、導かれるまま歩く旅人</li>
        <li>国の空気に惹かれ、しばし滞在する客人</li>
        <li>何かを求め、あるいは失い、この地へ辿り着いた者</li>
      </ul>
      <p>誰であるかを決めるのは、国ではなくあなた自身。オイノモリは、その在り方を拒みません。</p>

      <h3>出会う者たち</h3>
      <p>オイノモリには、さまざまな役目を持つ者たちが存在します。</p>
      <ul class="plain stagger">
        <li>世界の歪みを調える霊災調律官</li>
        <li>女帝と国を守る守刀衆</li>
        <li>闇に潜み、闇を断つ影喰い</li>
        <li>国に溶け込み、人と情報を繋ぐ通し手</li>
        <li>死と生の境に立つ夜返し</li>
      </ul>
      <p>彼らはあなたを試す存在ではありません。ですが、あなたの振る舞い次第で、味方にも、無関心にも、時には壁にもなります。</p>

      <h3>この国の物語について</h3>
      <p>オイノモリに用意された“正解の物語”はありません。</p>
      <p>ある人にとっては、救いの国。ある人にとっては、傷を思い出す国。</p>
      <p>あなたが何を見て、何を選び、何を語らずに去るのか。それらすべてが、あなた自身の物語となります。</p>

      <h3>最後に</h3>
      <p>ここは舞台であり、同時に現実です。あなたが足を踏み入れた瞬間から、オイノモリは動き始めます。</p>
      <p>どうか、無理に演じる必要はありません。あなたのままで、あなたの選択で、この国と向き合ってください。</p>
      <p class="center kp">――霧の森の奥で、<wbr>あなたという<wbr>存在が<wbr>訪れるのを、<wbr>オイノモリは<wbr>静かに<wbr>待っています。</p>
    </section>''')

# ---------------- 役職 ----------------
ROLES = [
    ('霊災調律官', 'role_reisai', '30%', 'れいさいちょうりつかん', [
        '霊災調律官とは、霊的な異変や災い――「霊災」が発生した際に、その歪みを鎮め、世界を本来あるべき状態へと調律する者たちです。',
        '霊災は、感情・怨念・未練・呪いなどが引き金となり、人や土地、世界そのものに悪影響を及ぼします。霊災調律官は、単に討伐する存在ではなく、原因を見極め、鎮め、必要であれば救済する役割を担っています。']),
    ('学徒', 'role_gakuto', '22%', 'がくと', [
        '学徒とは、霊災や世界の歪みについて学び、将来、霊災調律官やそれに準ずる役割を担うことを目指す者たちです。',
        'まだ正式な調律官ではありませんが、知識・観測・補助・記録などを通して現場に関わり、霊災と世界の在り方を学んでいます。']),
    ('守刀衆', 'role_shutou', '25%', 'しゅとうしゅう', [
        '守刀衆とは、霊災調律官および学徒を護衛し、霊災現場における武力・制圧・防衛を担う実働部隊です。',
        '霊災が必ずしも「対話」や「調律」だけで収まらない場合、前線に立ち、脅威を抑え、道を切り開く役目を負っています。']),
    ('影喰い', 'role_kagegui', '18%', 'かげくい', [
        '影喰いとは、霊災の裏側に潜む「影」――怨念、歪み、穢れ、未発生の霊災の芽を喰らい、表に現れる前に事態を終わらせる者たちです。',
        '彼らは正規の前線には立たず、記録にも多くは残りません。気づかれぬまま動き、気づかれぬまま消える存在です。']),
    ('通し手', 'role_tooshite', '45%', 'とおして', [
        '通し手とは、物と情報、人と人を繋ぐ存在。金、信用、噂――交渉と駆け引きによって街の血流を担う重要な役職です。']),
    ('夜返し', 'role_yogaeshi', '38%', 'よがえし', [
        '禁忌に近い術を扱う者。死者を従えるその力は畏怖と嫌悪の対象でありながら、必要悪として黙認されている存在です。']),
]
cards = '\n'.join(
    f'''        <article class="role-card reveal {'from-left' if i % 2 == 0 else 'from-right'}">
          <figure class="role-ph"><img src="img/{f}.webp" alt="{n}の者たち" loading="lazy" style="object-position:50% {pos}"></figure>
          <div><h3>{n}</h3><span class="kana">{k}</span></div>
          <div>{''.join(f'<p>{p}</p>' for p in ps)}</div>
        </article>''' for i, (n, f, pos, k, ps) in enumerate(ROLES))
page('roles.html', '役職', hero_small('役職', 'ヤクショク', 'bg_garden.webp', '62%') + f'''

    <section class="section reveal">
      <p class="center" style="font-family:var(--serif);font-size:1.15rem;line-height:2.2;margin:0 0 56px">
        此処（ここ）に掲ぐは、<br>オイノモリの国に生き、<br>それぞれの業（わざ）をもって世を支うる者どもの職なり。
      </p>
      <div class="roles">
{cards}
      </div>
    </section>''')

# ---------------- 在籍する人々達 ----------------
page('residents.html', 'この国に住まう者たち', hero_small('この国に<br class="sp-br">住まう者たち', 'あちこちに<wbr>物語が<wbr>落ちている', 'bg_alley.webp', '46%') + '''

    <section class="section reveal">
      <p class="center" style="font-family:var(--serif);font-size:1.15rem;line-height:2.2;margin:0">
        幽き森の奥、オイノモリに仕える者どもを此処に記す。<br><br>
        それぞれに名と役目を授かり、<br>国の調律を保つため、日々を生きる者たちなり。<br><br>
        彼らが語る言葉、振るう所作、歩む道すら、<br>すべてがこの国の物語の一頁である。
      </p>
    </section>

    <section class="section wide" id="residents" aria-label="この国に住まう者たち"></section>''',
     scripts=f'  <script src="data/residents.js?v={_v("data/residents.js")}"></script>')

# ---------------- 開祭日 ----------------
page('schedule.html', '開祭日', hero_small('開祭日', '-不定期-', 'bg_gate.webp', '48%') + '''

    <section class="section reveal">
      <dl class="schedule stagger">
        <div><dt>開祭</dt><dd>不定期</dd></div>
        <div><dt>第一幕</dt><dd>22:15～</dd></div>
        <div><dt>曜日</dt><dd>土日いずれか</dd></div>
      </dl>
      <p class="center" style="margin-top:40px">開祭の報せは公式Xにて記します。</p>
      <p class="center"><a href="''' + X_URL + '''" target="_blank" rel="noopener">狼森-オイノモリ-（@nyLUVJpOxV87852）</a></p>
    </section>''')


print('built')
