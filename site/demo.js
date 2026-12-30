const examples = [
  ['/ping','Last Human online.','Core · Check that the server can reply.'],
  ['/files','0123456789abcdef image.webp (2674 B)','Drop · Use /get followed by the file ID to retrieve it.'],
  ['/find wifi','wifi: Keep the router and access point powered. Connect both devices to the same LAN.','Library · Search field notes stored on the server.'],
  ['/ask Why is the sky blue?','Air molecules scatter blue light more strongly than red light.','Intelligence · Requires a local model.'],
  ['/network','Interfaces up: 2. Known paths: 1.','Watch · Known paths are not a live device count.']
]
const controls = document.querySelectorAll('.choices button')
controls.forEach((button,i) => button.onclick = () => {
  controls.forEach(b => b.setAttribute('aria-pressed', b === button))
  ;['query','reply','info'].forEach((id,j) => document.getElementById(id).textContent = examples[i][j])
})
const copy = document.getElementById('copy')
copy.onclick = async () => {
  const code = document.querySelector('pre')
  try {
    await navigator.clipboard.writeText(code.textContent)
    copy.textContent = 'Copied'
  } catch {
    window.getSelection().selectAllChildren(code)
    copy.textContent = 'Selected'
  }
  setTimeout(() => copy.textContent = 'Copy', 2400)
}
