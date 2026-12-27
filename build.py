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


def page(fname, title, body, extra_head='', scripts='', depth=0):
    nav = '\n'.join(
        f'      <a href="{h}"{" aria-current=\"page\"" if h == fname else ""}>{t}</a>' for h, t in NAV)
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | オイノモリ</title>
  <meta name="description" content="選ばれし者だけが辿り着く、もう一つの和の世界。VRChat 1対1接客RPイベント「狼森-オイノモリ-」">
  <link rel="icon" href="img/logo_white.png">
  <link rel="stylesheet" href="css/style.css?v={_v('css/style.css')}">{extra_head}
</head>
<body>
  <header class="site-header">
    <div class="inner">
      <a class="brand" href="index.html"><img src="img/logo_white.png" alt=""><span>狼森</span></a>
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
    <img src="img/logo_white.png" alt="狼森 オイノモリ">
    <p class="org">VampireClub運営　狼森支部</p>
    <div class="links">
      <a href="{X_URL}" target="_blank" rel="noopener">X（Twitter）</a>
      <a href="{TAG_URL}" target="_blank" rel="noopener">#オイノモリVRC</a>
      <a href="#" aria-disabled="true">Steam</a>
      <a href="#" aria-disabled="true">VRChat</a>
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
      <div class="hero-bg" style="background-image:url('img/{img}');background-position:{pos} center"></div>
      <div class="mist"></div>
      <div><h1>{title}</h1><p class="sub">{sub}</p></div>
    </section>'''


# ---------------- ホーム ----------------
page('index.html', 'ホーム', '''    <div class="veil" aria-hidden="true"><img src="img/logo_white.png" alt=""></div>
    <section class="hero">
      <div class="hero-bg" style="background-image:url('img/bg_street.webp')"></div>
      <div class="mist"></div><div class="mist m2"></div>
      <div>
        <p class="catch">選ばれし者だけが辿り着く<br>もう一つの和の世界</p>
        <img class="logo" src="img/logo_white.png" alt="狼森 オイノモリ">
      </div>
    </section>

    <section class="section wide reveal">
      <div class="feature">
        <div class="pimg"><img src="img/bg_moon_sakura.webp" alt="満月と夜桜" style="object-position:38% center"></div>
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

    <section class="section reveal">
      <h2 class="heading">約束</h2>
      <p class="heading-sub">オイノモリを楽しむ為に</p>
      <div class="prose">
        <p class="center">オイノモリを楽しむ為には下記の約束をお守りください。</p>
        <ul class="plain stagger">
          <li>（約束の内容は準備中です）</li>
        </ul>
      </div>
    </section>

    <section class="section reveal">
      <h2 class="heading">PR動画</h2>
      <p class="heading-sub">狼森-オイノモリ- ザラーシャPR</p>
      <a class="yt" href="https://www.youtube.com/watch?v=UMfy9POmwvQ" data-yt="UMfy9POmwvQ" target="_blank" rel="noopener" aria-label="PR動画を再生（YouTube）">
        <img src="https://i.ytimg.com/vi/UMfy9POmwvQ/maxresdefault.jpg" alt="" loading="lazy" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='https://i.ytimg.com/vi/UMfy9POmwvQ/hqdefault.jpg'}else{this.remove()}">
        <span class="yt-play" aria-hidden="true"></span>
      </a>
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
        <figure class="beast"><img src="img/crest_seiryu.webp" alt="青龍の紋"><figcaption>青龍</figcaption></figure>
        <figure class="beast"><img src="img/crest_byakko.webp" alt="白虎の紋"><figcaption>白虎</figcaption></figure>
        <figure class="beast"><img src="img/crest_suzaku.webp" alt="朱雀の紋"><figcaption>朱雀</figcaption></figure>
        <figure class="beast"><img src="img/crest_genbu.webp" alt="玄武の紋"><figcaption>玄武</figcaption></figure>
        <figure class="beast"><img src="img/crest_kitsune.webp" alt="黒狐の紋"><figcaption>黒狐</figcaption></figure>
      </div>
      <p class="center" style="margin-top:20px">黒狐　「選択を背負う神獣」</p>
    </section>''')

# ---------------- 訪れるアナタへ ----------------
page('visitors.html', '訪れるアナタへ', hero_small('訪れるアナタへ', 'あなたは「観客」ではありません', 'bg_torii_path.webp') + '''

    <section class="section prose reveal">
      <p class="lead">――あなたは「観客」ではありません。</p>
      <p>オイノモリは、物語を眺めるための国ではなく、あなた自身が物語の一部として足を踏み入れる国です。</p>
      <p>この地に招かれた時点で、あなたはすでに“何者か”として扱われます。</p>

      <h3>あなたは何者として訪れるのか</h3>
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
      <p class="center">――霧の森の奥で、あなたという存在が訪れるのを、オイノモリは静かに待っています。</p>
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
    ('影喰い', 'role_kagegui', '18%', 'かげぐい', [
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
page('residents.html', 'この国に住まう者たち', hero_small('この国に<br class="sp-br">住まう者たち', 'あちこちに物語が落ちている', 'bg_alley.webp', '46%') + '''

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
