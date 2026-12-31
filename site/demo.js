const examples = [
  ['/ping','Last Human online.','Core · Check that the server can reply.'],
  ['/files','0123456789abcdef image.webp (2674 B)','Drop · Use /get followed by the file ID to retrieve it.'],
  ['/find wifi','wifi: Keep the router and access point powered. Connect both devices to the same LAN.','Library · Search field notes stored on the server.'],
  ['/ask Why is the sky blue?','Air molecules scatter blue light more strongly than red light.','Intelligence · Requires a local model.'],
  ['/network','Interfaces up: 2. Known paths: 1.','Watch · Known paths are not a live device count.'],
  ['/radio','Meshtastic · ANZ SHORT_SLOW. Cached: 1. Heard (15 min): 0.', 'Bridge · Read USB radio status without forwarding messages.'],
  ['/lab recover 30','Simulation: 30s outage. 9/10 delivered, 1 expired.', 'Lab · Model a broken link without transmitting over radio.'],
  ['/rescue list','Self-reported (1h): You: SAFE, 3m ago', 'Rescue · Check-ins are visible to approved peers. No alerts are sent.'],
  ['/home power','AC: online. Battery: 97%.', 'Home · Read Linux sensors without controlling devices.'],
  ['/git list','Bundles: demo, update. Use /git get NAME', 'Git · Retrieve staged bundles and apply changes offline.'],
  ['/aprs wx','Example: 25.0 C, 65% RH, 1013 hPa','Radio Edition · Received station weather may differ from local conditions.']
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

// Optional local progress. All lessons remain readable without browser storage.
const lessons = document.querySelectorAll('.lessons details')
const tracker = document.getElementById('progress')
function countDays() {
  const done = document.querySelectorAll('.lessons input:checked').length
  document.getElementById('days').value = done
  document.getElementById('total').textContent = done
}
lessons.forEach((lesson,i) => {
  const label = document.createElement('label')
  const box = document.createElement('input')
  box.type = 'checkbox'
  const key = 'lh-guide-v1-' + i
  try { box.checked = localStorage.getItem(key) === 'yes' } catch {}
  box.onchange = () => {
    countDays()
    try {
      if (box.checked) localStorage.setItem(key,'yes')
      else localStorage.removeItem(key)
    } catch { tracker.querySelector('small').textContent = 'Progress for this visit only.' }
  }
  label.append(box, 'Practised day ' + (i+1))
  lesson.append(label)
})
tracker.hidden = false
countDays()
