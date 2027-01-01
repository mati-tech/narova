import { useEffect, useState } from 'react'
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clapperboard,
  Clock3,
  Download,
  Film,
  Layers3,
  LoaderCircle,
  Menu,
  Play,
  Sparkles,
  WandSparkles,
  X,
  XCircle,
} from 'lucide-react'

const API_BASE_URL = 'https://narova-api.onrender.com'

type AspectRatio = '16:9' | '9:16' | '1:1'
type JobState = 'queued' | 'processing' | 'completed' | 'failed' | 'cancelled'

interface Job {
  job_id: string
  status: JobState
  progress: number
  error_code?: string | null
  download_url?: string | null
}

const examples = [
  { title: 'A story worth watching', type: 'Cinematic story', tone: 'sunset', icon: <Play /> },
  { title: 'Make your product stand out', type: 'Product film', tone: 'blue', icon: <Clapperboard /> },
  { title: 'Explain the impossible', type: 'Educational', tone: 'violet', icon: <Sparkles /> },
]

function apiErrorMessage(status: number, payload: unknown): string {
  const detail = (payload as { detail?: { code?: string; message?: string } })?.detail
  if (detail?.code === 'generation_pipeline_unavailable') {
    return 'Free video generation is not enabled yet. Narova is protecting your $0 budget while the provider entitlement is verified. No job was created and no charge was made.'
  }
  if (detail?.code === 'generation_queue_full') {
    return 'Narova is processing its current jobs. Please wait a little and try again.'
  }
  if (status === 429) return 'Narova is busy right now. Please try again shortly.'
  if (status >= 500) return 'The video service is temporarily unavailable. Your prompt was not saved.'
  return detail?.message || 'We could not start this video. Please check your prompt and try again.'
}

function jobFailureMessage(code?: string | null): string {
  switch (code) {
    case 'provider_authentication_failed':
      return 'Agnes rejected the API key (HTTP 401). No video was generated. Replace AGNES_API_KEY in Render with an active key from your Agnes dashboard, then try again.'
    case 'provider_insufficient_quota':
      return 'Agnes reported insufficient balance or quota (HTTP 402). No paid fallback was used. Check the free API quota and account balance before trying again.'
    case 'provider_model_or_endpoint_not_found':
      return 'Agnes could not find this model or endpoint. The model integration needs correction before another attempt.'
    case 'provider_rate_limited':
      return 'Agnes rate-limited the request. Wait for the provider limit window to reset before trying again.'
    case 'provider_request_rejected':
      return 'Agnes rejected the request parameters. The integration needs a request-format correction.'
    case 'provider_temporarily_unavailable':
      return 'Agnes video service is temporarily unavailable. No paid fallback was attempted.'
    case 'provider_timeout':
      return 'Agnes did not respond within the allowed time. Check provider task status before submitting another request.'
    default:
      return 'No video was delivered. Narova cleared the temporary job data.'
  }
}

export default function App() {
  const [prompt, setPrompt] = useState('')
  const [aspectRatio, setAspectRatio] = useState<AspectRatio>('16:9')
  const [menuOpen, setMenuOpen] = useState(false)
  const [job, setJob] = useState<Job | null>(null)
  const [requestError, setRequestError] = useState('')
  const [pollError, setPollError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isCancelling, setIsCancelling] = useState(false)
  const [downloadStarted, setDownloadStarted] = useState(false)
  const [generationAvailable, setGenerationAvailable] = useState<boolean | null>(null)
  const [availabilityMessage, setAvailabilityMessage] = useState('')

  const jobIsActive = job?.status === 'queued' || job?.status === 'processing'
  const canStart = prompt.trim().length > 0 && prompt.trim().length <= 4000 && !isSubmitting && !jobIsActive && generationAvailable === true

  useEffect(() => {
    let active = true
    async function checkAvailability() {
      try {
        const [readyResponse, providerResponse] = await Promise.all([
          fetch(`${API_BASE_URL}/ready`, { cache: 'no-store' }),
          fetch(`${API_BASE_URL}/providers/status`, { cache: 'no-store' }),
        ])
        if (!readyResponse.ok || !providerResponse.ok) throw new Error('Status unavailable')
        const ready = await readyResponse.json() as {
          generation: boolean
          media_tools: { ffmpeg: boolean; ffprobe: boolean }
        }
        const provider = await providerResponse.json() as { enabled: boolean; reason?: string }
        if (!active) return
        const mediaToolsReady = ready.media_tools?.ffmpeg && ready.media_tools?.ffprobe
        const available = Boolean(ready.generation && provider.enabled && mediaToolsReady)
        setGenerationAvailable(available)
        if (!provider.enabled) {
          setAvailabilityMessage('Free video access is not verified for this account yet. Your $0 budget is protected, so generation stays disabled.')
        } else if (!mediaToolsReady) {
          setAvailabilityMessage('The video processing tools are not ready on the server yet.')
        } else {
          setAvailabilityMessage('')
        }
      } catch {
        if (active) {
          setGenerationAvailable(null)
          setAvailabilityMessage('Narova could not verify provider readiness. Refresh the check before trying again.')
        }
      }
    }
    void checkAvailability()
    return () => { active = false }
  }, [])

  useEffect(() => {
    if (!job || (job.status !== 'queued' && job.status !== 'processing')) return

    let active = true
    let timer: ReturnType<typeof setTimeout>

    const poll = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/jobs/${encodeURIComponent(job.job_id)}`, { cache: 'no-store' })
        if (response.status === 404) {
          if (!active) return
          setJob({ ...job, status: 'failed', error_code: 'job_lost_after_restart' })
          setPollError('This temporary job is no longer available. It may have been interrupted by a server restart.')
          return
        }
        if (!response.ok) throw new Error(`Status request failed: ${response.status}`)
        const latest = (await response.json()) as Job
        if (!active) return
        setJob(latest)
        setPollError('')
        if (latest.status === 'queued' || latest.status === 'processing') {
          timer = setTimeout(poll, 2500)
        }
      } catch {
        if (!active) return
        setPollError('Connection interrupted. Narova will keep checking your job.')
        timer = setTimeout(poll, 5000)
      }
    }

    timer = setTimeout(poll, 1200)
    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [job?.job_id, job?.status])

  async function startProject() {
    if (!canStart) {
      if (generationAvailable === false) setRequestError(availabilityMessage || 'Free generation is not available yet.')
      else if (!prompt.trim()) setRequestError('Write a short idea first. Your video starts with that.')
      return
    }

    setIsSubmitting(true)
    setRequestError('')
    setPollError('')
    setDownloadStarted(false)
    try {
      const response = await fetch(`${API_BASE_URL}/jobs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: prompt.trim(), aspect_ratio: aspectRatio }),
      })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(apiErrorMessage(response.status, payload))
      setJob(payload as Job)
    } catch (error) {
      setRequestError(error instanceof Error ? error.message : 'Could not connect to Narova.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function cancelJob() {
    if (!job) return
    setIsCancelling(true)
    setRequestError('')
    try {
      const response = await fetch(`${API_BASE_URL}/jobs/${encodeURIComponent(job.job_id)}`, {
        method: 'DELETE',
      })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(apiErrorMessage(response.status, payload))
      setJob(payload as Job)
      setPollError('')
    } catch (error) {
      setRequestError(error instanceof Error ? error.message : 'Could not cancel this job.')
    } finally {
      setIsCancelling(false)
    }
  }

  function resetStudio() {
    setJob(null)
    setRequestError('')
    setPollError('')
    setDownloadStarted(false)
  }

  const statusLabel = job?.status === 'queued'
    ? 'Waiting for a free generation slot'
    : job?.status === 'processing'
      ? 'Creating your video'
      : job?.status === 'completed'
        ? 'Your video is ready'
        : job?.status === 'failed'
          ? 'Video generation stopped'
          : job?.status === 'cancelled'
            ? 'Generation cancelled'
            : ''

  return <main>
    <header className="topbar">
      <a className="brand" href="#home"><span className="brand-mark"><Clapperboard size={19}/></span>NAROVA<span className="brand-dot">.</span></a>
      <nav className={menuOpen ? 'nav nav-open' : 'nav'} aria-label="Main navigation">
        <a href="#how" onClick={() => setMenuOpen(false)}>How it works</a><a href="#examples" onClick={() => setMenuOpen(false)}>Explore</a><a href="#studio" onClick={() => setMenuOpen(false)}>Studio</a>
      </nav>
      <div className="header-actions"><a className="text-link" href="#studio">Enter studio <ArrowRight size={15}/></a>
        <button className="menu-toggle" onClick={()=>setMenuOpen(!menuOpen)} aria-label={menuOpen?'Close menu':'Open menu'}>{menuOpen?<X size={20}/>:<Menu size={20}/>}</button>
      </div>
    </header>
    <section className="hero" id="home">
      <div className="hero-glow"/>
      <div className="eyebrow"><span className="pulse"/> YOUR IDEAS, DIRECTED BY AI</div>
      <h1>Every great video<br/>starts with <span>an idea.</span></h1>
      <p className="hero-copy">Turn a simple thought into a story, a scene, and a 30-second video. Your creative studio, from first words to final frame.</p>
      <div className="prompt-card" id="studio">
        <div className="prompt-label"><Sparkles size={15}/> Describe the video you imagine</div>
        <textarea
          value={prompt}
          onChange={e=>setPrompt(e.target.value.slice(0, 4000))}
          placeholder="A cinematic product film for a new coffee brand, warm morning light, close-up details..."
          rows={3}
          maxLength={4000}
          disabled={Boolean(jobIsActive)}
          aria-label="Describe the video you imagine"
        />
        <div className="studio-options">
          <label htmlFor="aspect-ratio">Video format</label>
          <select
            id="aspect-ratio"
            value={aspectRatio}
            onChange={e=>setAspectRatio(e.target.value as AspectRatio)}
            disabled={Boolean(jobIsActive)}
          >
            <option value="16:9">Landscape · 16:9</option>
            <option value="9:16">Portrait · 9:16</option>
            <option value="1:1">Square · 1:1</option>
          </select>
          <span className="character-count">{prompt.trim().length}/4000</span>
        </div>
        <div className="prompt-footer">
          <span>30 seconds · No saved history · $0 AI budget</span>
          <button className="primary-button" onClick={startProject} disabled={!canStart}>
            {isSubmitting ? <><LoaderCircle className="spin" size={16}/> Starting…</> : generationAvailable === false ? <>Free generation unavailable</> : <>Create a video <ArrowRight size={16}/></>}
          </button>
        </div>
      </div>

      {availabilityMessage && <p className="notice availability-notice" role="status"><AlertCircle size={15}/>{availabilityMessage}</p>}
      {generationAvailable !== true && <button className="secondary-button" type="button" onClick={() => window.location.reload()}>Check availability again</button>}
      {requestError && <p className="notice error-notice" role="alert"><AlertCircle size={15}/>{requestError}</p>}

      {job && <section className="job-panel" aria-live="polite">
        <div className="job-panel-heading">
          <div className="job-status-icon">
            {job.status === 'completed' ? <CheckCircle2/> : job.status === 'failed' ? <XCircle/> : job.status === 'cancelled' ? <XCircle/> : <LoaderCircle className="spin"/>}
          </div>
          <div className="job-heading-copy">
            <strong>{statusLabel}</strong>
            <span>{job.status === 'queued' ? 'Your request is safely queued in temporary memory.' : job.status === 'processing' ? 'Scenes are being generated and assembled.' : job.status === 'completed' ? 'Download it now. Temporary files are deleted after delivery.' : job.status === 'cancelled' ? 'Temporary files have been cleared.' : 'No video was delivered. Temporary files have been cleared.'}</span>
          </div>
          <span className={`job-state state-${job.status}`}>{job.status}</span>
        </div>
        {(job.status === 'queued' || job.status === 'processing') && <>
          <div className="progress-track"><div className="progress-fill" style={{ width: `${job.progress}%` }}/></div>
          <div className="progress-meta"><span>{job.status === 'queued' ? 'Waiting' : 'Progress'}</span><strong>{job.progress}%</strong></div>
          {pollError && <p className="poll-notice"><Clock3 size={14}/>{pollError}</p>}
          <button className="secondary-button cancel-button" onClick={cancelJob} disabled={isCancelling}>
            {isCancelling ? <LoaderCircle className="spin" size={15}/> : <X size={15}/>}
            {isCancelling ? 'Cancelling…' : 'Cancel generation'}
          </button>
        </>}
        {job.status === 'completed' && job.download_url && !downloadStarted && <a className="primary-button download-button" href={`${API_BASE_URL}${job.download_url}`} onClick={() => setDownloadStarted(true)}>
          Download your MP4 <Download size={16}/>
        </a>}
        {job.status === 'completed' && downloadStarted && <p className="success-notice"><CheckCircle2 size={15}/> Download started. Your temporary video will be deleted after delivery.</p>}
        {job.status === 'completed' && !job.download_url && <p className="poll-notice">The temporary download window has expired. Start a new video to continue.</p>}
        {(job.status === 'failed' || job.status === 'cancelled') && <div className="job-finished-actions">
          <p className="job-failure-message">{jobFailureMessage(job.error_code)}</p>
          {job.error_code && <span className="error-code">Diagnostic: {job.error_code}</span>}
          <button className="secondary-button" onClick={resetStudio}>Try again <ArrowRight size={15}/></button>
        </div>}
      </section>}

      <div className="hero-footnote"><span><WandSparkles size={14}/> Script to storyboard to video</span><span>Temporary processing. No saved library.</span></div>
    </section>
    <section className="section how-section" id="how">
      <div className="section-heading"><div><div className="eyebrow muted">A SIMPLE CREATIVE FLOW</div><h2>From blank page<br/>to <span>big screen.</span></h2></div><p>Narova plans three connected scenes, creates the clips, and assembles one 30-second video. You stay in control of the idea and format.</p></div>
      <div className="steps">
        <article><span className="step-number">01</span><div className="step-icon"><Sparkles/></div><h3>Describe</h3><p>Share your idea, story, or product. Start with as little or as much detail as you like.</p></article>
        <article><span className="step-number">02</span><div className="step-icon"><Layers3/></div><h3>Shape the story</h3><p>Narova builds a three-scene storyboard with consistent visual direction.</p></article>
        <article><span className="step-number">03</span><div className="step-icon"><Film/></div><h3>Bring it to life</h3><p>Generate three clips, assemble them into an MP4, then download your finished video.</p></article>
      </div>
    </section>
    <section className="section examples-section" id="examples">
      <div className="section-heading compact"><div><div className="eyebrow muted">WHAT YOU CAN CREATE</div><h2>One idea. <span>Many worlds.</span></h2></div><span className="coming-label">CREATIVE EXAMPLES</span></div>
      <div className="example-grid">{examples.map((item,i)=><article className="example-card" key={item.title}><div className={`example-art ${item.tone}`}><span className="art-index">0{i+1}</span><span className="art-symbol">{item.icon}</span></div><div className="example-meta"><div><span>{item.type}</span><h3>{item.title}</h3></div><ArrowRight size={18}/></div></article>)}</div>
    </section>
    <footer><a className="brand" href="#home"><span className="brand-mark"><Clapperboard size={17}/></span>NAROVA<span className="brand-dot">.</span></a><span>Make something worth watching.</span><span>© 2027 Narova AI</span></footer>
  </main>
}
