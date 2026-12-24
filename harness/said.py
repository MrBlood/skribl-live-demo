"""What a page of the site said when something did not go, wherever it said it.

A feature's words for the page's own line (.say: a like, a post, Home's pill,
a tab) are said IN that line when it is in view, and by the site's toast when
it is not (social.js SocialSay, Dec 24: a heart tapped halfway down Home said
its trouble at the feet of the feed, where nobody was looking). A row that
asks "does it say why" asks this, and not the line alone: which of the two
says it depends on how long the page is, which is no row's business.

    import said
    words = pg.evaluate(said.WORDS)     # the line's, else the toast's while it is up; None for neither
"""

WORDS = """() => { const line = document.querySelector('[data-feed-say], [data-page-say]');
  if (line && !line.hidden && line.textContent.trim()) return line.textContent;
  const toast = document.querySelector('[data-site-toasts] .mu-toast'), words = document.querySelector('[data-site-toasts] [data-mute-said]');
  return toast && !toast.hidden && toast.classList.contains('is-up') && words && words.textContent.trim() ? words.textContent : null; }"""
