// stand-out 简历模板：内容来自 resume.<lang>.toml（sys.inputs.data），照片路径来自 sys.inputs.photo（为空则不放）。
// 单栏、职位加粗、日期右对齐；中英共用。数据目录放 resume/template.typ 可整份覆盖本模板。
#let d = toml(sys.inputs.data)
#let photo = sys.inputs.at("photo", default: "")
#let zh = d.at("lang", default: "zh") == "zh"
#let accent = rgb("#1f3a5f")
#let muted = rgb("#5b6470")

#set document(title: d.name + if zh { " · 简历" } else { " · Resume" })
#set page(paper: "a4", margin: (x: 1.6cm, top: 1.2cm, bottom: 1.1cm))
#set text(font: ("Helvetica Neue", "PingFang SC"), size: 9.5pt, lang: if zh { "zh" } else { "en" }, fill: rgb("#16191d"))
#set par(justify: false, leading: 0.58em, spacing: 0.65em)
#show link: it => it

#let section(title) = {
  v(0.55em)
  text(size: 11pt, weight: "bold", fill: accent, title)
  v(-0.55em)
  line(length: 100%, stroke: 0.7pt + accent)
  v(0.15em)
}

#let bullet-list(items) = {
  for b in items {
    let t = if type(b) == dictionary { b.text } else { b }
    grid(columns: (0.9em, 1fr), column-gutter: 0.2em,
      text(fill: accent, "•"), t)
    v(0.18em)
  }
}

// 头部：姓名、标签、联系方式、概述；右侧照片
#let head = {
  text(size: 21pt, weight: "bold", fill: accent, d.name)
  v(-0.3em)
  text(size: 10.5pt, weight: "semibold", d.at("tagline", default: ""))
  v(0.05em)
  let cs = d.at("contacts", default: ()).map(c => {
    let t = if type(c) == dictionary { c.text } else { c }
    box(if type(c) == dictionary and "link" in c { link(c.link, t) } else { t })  // 每项不在中间断行
  })
  text(size: 9pt, fill: muted, cs.join([ #h(0.3em)·#h(0.3em) ]))
  if "summary" in d {
    v(0.2em)
    d.summary
  }
}

#if photo != "" {
  grid(columns: (1fr, 2.5cm), column-gutter: 0.6cm, head,
    align(right + top, box(clip: true, radius: 2pt, image(photo, width: 2.5cm, height: 3.3cm, fit: "cover"))))
} else { head }

#for sec in d.at("sections", default: ()) {
  if sec.at("pagebreak", default: false) { pagebreak() }  // 节上写 pagebreak = true 从新的一页开始
  section(sec.title)
  for e in sec.at("entries", default: ()) {
    block(breakable: true, above: 0.55em, below: 0.3em, {
      grid(columns: (1fr, auto), column-gutter: 1em,
        text(weight: "bold", e.at("title", default: "")),
        text(size: 9pt, fill: muted, e.at("date", default: "")))
      if "sub" in e {
        v(-0.35em)
        text(size: 9pt, fill: muted, e.sub)
      }
      v(0.1em)
      bullet-list(e.at("bullets", default: ()))
    })
  }
  for l in sec.at("lines", default: ()) {
    [#text(weight: "bold", l.label)#if zh { "：" } else { ": " }#l.text]
    v(0.15em)
  }
}
