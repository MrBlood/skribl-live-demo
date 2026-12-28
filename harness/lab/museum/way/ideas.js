const DOCS = {}; SEVEN.forEach((d) => { DOCS[d.id] = { drawn: d.drawn }; });
const ME = { name: { s: SIGN.name.map((s) => s.map(([x, y]) => [x + 118, y - 30])), wide: 237 }, drawn: null, place: null, low: 66 };      // (the drawing stands high on the paper here, where it can be seen under the words)
const IDEAS = [
  { id: 'pill', pic: 'pill', name: 'The pill', go: 'Push it across, or touch a word.', what: 'The wood’s gone. It’s the purple glass of your Home Screen icon now.' },
  { id: 'sheet', pic: 'sheet', name: 'The sheet behind', go: 'Touch Bloob, on the sheet behind.', what: 'Two sheets of paper. The one at the back is the other side, and it comes to the front when you touch it.', but: 'While you’re drawing, nothing says “Pad”.' },
  { id: 'folder', pic: 'folder', name: 'A real folder', go: 'Touch Bloob.', what: 'Your folder tab, made more like a folder. It stands at the corner, one with the paper’s edge, and you can see the other half behind it.', but: 'It’s the closest to what you have.' },
  { id: 'fold', pic: 'fold', name: 'The turned corner', go: 'Touch the corner.', what: 'A corner of the paper is folded over, with Bloob on its back. Touch it, and the whole sheet peels away. Nothing stands above the paper, so the paper’s a little bigger.', but: 'It sits in a corner of your drawing, so it would lie flat while your pen’s down.' },
  { id: 'cord', pic: 'cord', name: 'The lamp cord', go: 'Touch the tag, or pull it down.', what: 'A light comes on behind the paper and your drawing goes faint, so you can write right over it. Pull again, and it’s off.' },
  { id: 'hold', pic: 'hold', name: 'Pick up the letters', go: 'Touch Aa, beside the pen, down in the tools.', what: 'Nothing at all above the paper. What you’re holding says where you are: the pen draws, the letters write. And the paper’s a little bigger.', but: 'Shape already has a Text tool, for words inside the drawing, so there’d be two kinds of letters.' },
  { id: 'word', pic: 'word', name: 'One word that changes', go: 'Touch the word above the paper.', what: 'It says where you are, in handwriting. Touch it, and its own lines become the other word, the way your name works on a drawing.', but: 'You don’t see “Bloob” until you’ve touched it.' },
  { id: 'tabs', pic: 'tabs', name: 'Today’s folder tabs', go: 'Touch Bloob.', what: 'What’s in the Pad now.' }
];
