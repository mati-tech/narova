import { useState } from 'react'
import { ArrowRight, Clapperboard, Film, Layers3, Menu, Play, Sparkles, WandSparkles, X } from 'lucide-react'

const examples = [
  { title: 'A story worth watching', type: 'Cinematic story', tone: 'sunset', icon: <Play /> },
  { title: 'Make your product stand out', type: 'Product film', tone: 'blue', icon: <Clapperboard /> },
  { title: 'Explain the impossible', type: 'Educational', tone: 'violet', icon: <Sparkles /> },
]

export default function App() {
  const [prompt, setPrompt] = useState('')
  const [menuOpen, setMenuOpen] = useState(false)
  const [notice, setNotice] = useState('')

  function startProject() {
    setNotice(prompt.trim()
      ? 'The creative workspace is coming in the next build. Your idea has not been sent or saved.'
      : 'Write a short idea first. Your storyboard will start from that.')
  }

  return <main>
    <header className="topbar">
      <a className="brand" href="#home"><span className="brand-mark"><Clapperboard size={19}/></span>NAROVA<span className="brand-dot">.</span></a>
      <nav className={menuOpen ? 'nav nav-open' : 'nav'} aria-label="Main navigation">
        <a href="#how">How it works</a><a href="#examples">Explore</a><a href="#studio">Studio</a>
      </nav>
      <div className="header-actions"><a className="text-link" href="#studio">Enter studio <ArrowRight size={15}/></a>
        <button className="menu-toggle" onClick={()=>setMenuOpen(!menuOpen)} aria-label={menuOpen?'Close menu':'Open menu'}>{menuOpen?<X size={20}/>:<Menu size={20}/>}</button>
      </div>
    </header>
    <section className="hero" id="home">
      <div className="hero-glow"/>
      <div className="eyebrow"><span className="pulse"/> YOUR IDEAS, DIRECTED BY AI</div>
      <h1>Every great video<br/>starts with <span>an idea.</span></h1>
      <p className="hero-copy">Turn a simple thought into a story, a scene, and a video. Your creative studio, from first words to final frame.</p>
      <div className="prompt-card" id="studio">
        <div className="prompt-label"><Sparkles size={15}/> Describe the video you imagine</div>
        <textarea value={prompt} onChange={e=>setPrompt(e.target.value)} placeholder="A cinematic product film for a new coffee brand, warm morning light, close-up details..." rows={3}/>
        <div className="prompt-footer"><span>Start with a story, product, or idea.</span><button className="primary-button" onClick={startProject}>Create a video <ArrowRight size={16}/></button></div>
      </div>
      {notice && <p className="notice" role="status">{notice}</p>}
      <div className="hero-footnote"><span><WandSparkles size={14}/> Script to storyboard to video</span><span>Creative control at every step</span></div>
    </section>
    <section className="section how-section" id="how">
      <div className="section-heading"><div><div className="eyebrow muted">A SIMPLE CREATIVE FLOW</div><h2>From blank page<br/>to <span>big screen.</span></h2></div><p>Narova is being built to handle the production steps while keeping you in control of the story.</p></div>
      <div className="steps">
        <article><span className="step-number">01</span><div className="step-icon"><Sparkles/></div><h3>Describe</h3><p>Share your idea, story, or product. Start with as little or as much detail as you like.</p></article>
        <article><span className="step-number">02</span><div className="step-icon"><Layers3/></div><h3>Shape the story</h3><p>Turn the idea into a script and scene-by-scene storyboard you can refine.</p></article>
        <article><span className="step-number">03</span><div className="step-icon"><Film/></div><h3>Bring it to life</h3><p>Combine visuals, voice, captions, and sound into a video ready to export.</p></article>
      </div>
    </section>
    <section className="section examples-section" id="examples">
      <div className="section-heading compact"><div><div className="eyebrow muted">WHAT YOU CAN CREATE</div><h2>One idea. <span>Many worlds.</span></h2></div><span className="coming-label">CREATIVE EXAMPLES</span></div>
      <div className="example-grid">{examples.map((item,i)=><article className="example-card" key={item.title}><div className={`example-art ${item.tone}`}><span className="art-index">0{i+1}</span><span className="art-symbol">{item.icon}</span></div><div className="example-meta"><div><span>{item.type}</span><h3>{item.title}</h3></div><ArrowRight size={18}/></div></article>)}</div>
    </section>
    <footer><a className="brand" href="#home"><span className="brand-mark"><Clapperboard size={17}/></span>NAROVA<span className="brand-dot">.</span></a><span>Make something worth watching.</span><span>© 2027 Narova AI</span></footer>
  </main>
}